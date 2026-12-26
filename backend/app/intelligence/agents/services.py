"""Operations behind the scoped MCP server. No operation accepts SQL, code or paths."""

from concurrent.futures import ThreadPoolExecutor
from typing import Literal
import re
import time
from sqlalchemy import select
from ... import db
from ...rag.llm import ProviderError
from .. import (
    comparison,
    claims,
    datasets,
    discovery,
    network,
    planning,
    research_search,
    verification,
    indexing,
    lab_api,
)
from ..datasets import get
from ..models import ScientificClaim, Preference
from ..protocol import Input, Settings, packed, require, validate
from ..lab_models import Version, Dataset, Verification, Snapshot
from . import approval, hypotheses, optimization, repair
from .core import charge, history, put, remember, event, recall, measurement, owned_run, block
from .records import Repair, Job, Study, Hypothesis


class Focus(Input):
    topic: Literal["methodology", "datasets", "limitations", "comparison", "measurement"]
    paper_id: int


def research_focus(app, s, w):
    if not w.inputs["use_ai"]:
        return None
    llm = app.state.rag["llm"]
    pref = s.get(Preference, w.owner_id)
    require(
        llm.status()["configured"]
        and (not pref or pref.provider in ("server", llm.settings.llm_provider)),
        "AI provider disabled",
        409,
    )
    data = dict(objective=w.objective, papers=w.inputs["paper_ids"])
    reserve = 4096 + len(packed(data)) + llm.settings.llm_max_tokens
    charge(w, llm_calls=1, external=1, tokens=reserve)
    try:
        from ...rag.llm import LLM

        bounded = LLM(llm.settings.model_copy(update={"llm_retries": 0}), llm.transport)
        result, usage = bounded.generate(
            Focus,
            "Prioritize one listed source and one research topic. Do not execute any action.",
            data,
            deadline=time.monotonic() + 20,
        )
    except ProviderError:
        return {"warning": "Provider unavailable or malformed output. Using the selected scope."}
    tokens = usage.get("total_tokens") or usage.get("prompt_eval_count", 0) + usage.get(
        "eval_count", 0
    )
    if type(tokens) is int and tokens > 0:
        charge(w, tokens=tokens - reserve)
    if result.paper_id not in data["papers"]:
        return {"warning": "Out-of-scope advice discarded"}
    put(w, focus=result.topic)
    return dict(advice=result.model_dump(), reported_tokens=tokens or None)


class Actions:
    def __init__(self, app, s, w):
        self.app, self.s, self.w = app, s, w
        self.uid, self.wid = w.owner_id, w.workspace_id
        self.b = w.inputs
        self.ids = self.b["paper_ids"]
        self.output = {}

    def search_research_papers(self):
        selected = research_search.papers(self.s, self.wid, self.ids)
        result = dict(
            papers=[dict(id=p.id, title=p.title, sha256=p.sha256) for p in selected],
            external=[],
            focus=research_focus(self.app, self.s, self.w),
        )
        service = self.app.state.discovery
        provider = self.b["discovery_provider"]
        if provider:
            require(provider in service.providers, "Provider unavailable")
            charge(self.w, external=service.cfg.discovery_retries + 1)
            try:
                result["external"] = service.fetch(
                    provider,
                    discovery.parameters(
                        provider, self.w.objective[:300], "keyword", 1, 5, None, False
                    ),
                )[:5]
            except Exception:
                result["warning"] = "External metadata unavailable. Review local sources."
        return result

    def get_paper_claims(self):
        stmt = select(ScientificClaim).where(
            ScientificClaim.paper_id.in_(self.ids), ScientificClaim.review_status != "rejected"
        )
        if self.b["claim_id"]:
            stmt = stmt.where(ScientificClaim.id == self.b["claim_id"])
        return dict(published=[claims.view(self.s, c) for c in self.s.scalars(stmt.limit(30))])

    def retrieve_research_evidence(self):
        w = self.w
        charge(w, retrievals=1)
        query = w.objective + " " + w.state["focus"]
        if self.b["claim_id"]:
            query += " " + get(self.s, ScientificClaim, self.b["claim_id"]).current["claim_text"]

        def search(pid):
            with self.app.state.SessionLocal() as reader:
                q = research_search.Question(
                    query=query[:1400], paper_ids=[pid], top_k=2, rerank=False
                )
                return research_search.retrieve(self.app, reader, self.uid, self.wid, q, "keyword")[
                    "evidence"
                ]

        # Per-paper coverage uses independent read-only sessions and a bounded pool.
        q = research_search.Question(query=query[:1400], paper_ids=self.ids, top_k=self.b["depth"])
        result = research_search.retrieve(
            self.app,
            self.s,
            self.uid,
            self.wid,
            q,
            self.b["mode"],
            max_depth=w.limits["graph_depth"],
        )
        rows = result["evidence"]
        missing = [i for i in self.ids if i not in {e["paper_id"] for e in rows}]
        if missing and self.b["reflection"]:
            charge(w, retrievals=len(missing))
            with ThreadPoolExecutor(max_workers=2) as pool:
                for extra in pool.map(search, missing):
                    rows.extend(extra)
            result["supplemental_searches"] = missing
        result["missing_papers"] = [i for i in self.ids if i not in {e["paper_id"] for e in rows}]
        result["question"] = w.objective
        result["memory"] = recall(self.s, w, rows)
        result["adequacy"] = "incomplete" if result["missing_papers"] else result["evidence_status"]
        result["recommended_action"] = (
            "Review missing sources"
            if result["missing_papers"]
            else "Inspect cited methods and reported conditions"
        )
        result["repository_references"] = sorted(
            {
                url
                for e in rows
                for url in re.findall(
                    r"https://(?:github|gitlab)\.com/[\w./-]+", e["evidence_text"]
                )
            }
        )[:10]
        ids = [e["chunk_id"] for e in rows]
        put(w, evidence=ids)
        event(
            self.s,
            w,
            "evidence_retrieved",
            f"{len(rows)} scoped passages",
            "research",
            artifacts=ids,
        )
        if rows:
            remember(
                self.s,
                w,
                "semantic",
                dict(
                    versions={e["chunk_id"]: e["source_version"] for e in rows},
                    source_types=sorted({e["content_type"] for e in rows}),
                    focus=w.state["focus"],
                    claims=[
                        c["claim_id"] for c in history(self.s, w, "discovery").get("published", [])
                    ],
                ),
                ids,
            )
        else:
            block(w, "No indexed evidence. Check paper processing or refine the question.")
        return result

    def search_knowledge_graph(self):
        _, rows = research_search.corpus(self.s, self.uid, self.wid, self.ids)
        graph = network.view(rows, limit=30)
        return dict(
            entities=graph["nodes"],
            relationships=graph["edges"],
            graph_source="Local scoped projection",
        )

    def compare_research_papers(self):
        self.compared = comparison.compare(self.s, self.uid, self.wid, self.ids, [])
        result, conflicts, _ = self.compared
        return dict(comparison=result, conflicts=conflicts)

    def identify_research_gaps(self):
        from itertools import islice

        return dict(gaps=list(islice(comparison.opportunities(*self.compared), 8)))

    def search_datasets(self):
        self.v = get(self.s, Version, self.b["dataset_version_id"])
        self.d = get(self.s, Dataset, self.v.dataset_id)
        return dict(public_catalog=datasets.catalog(), selected_id=self.v.id)

    def get_dataset_metadata(self):
        return dict(dataset=datasets.summary(self.d, self.v, self.uid))

    def analyze_dataset_quality(self):
        return dict(profile={k: v for k, v in self.v.profile.items() if k != "correlations"})

    def detect_data_leakage(self):
        return dict(leakage=self.v.profile["leakage"])

    def recommend_preprocessing(self):
        return dict(recommendations=self.v.profile["recommendations"])

    def validate_dataset_compatibility(self):
        c = get(self.s, ScientificClaim, self.b["claim_id"])
        critical = [
            f
            for f in self.v.profile["quality"] + self.v.profile["leakage"]
            if isinstance(f, dict) and f.get("severity") == "critical"
        ]
        if critical and self.w.kind != "discrepancy":
            block(self.w, "Critical quality or leakage finding. Resolve before execution.")
        match = planning.metric(c.current.get("dataset")) == planning.metric(self.d.name)
        return dict(
            blocking=critical,
            name_match=match,
            source_references=claims.refs(self.s, c.id),
            identity="Version equivalence requires review",
        )

    def generate_experiment_plan(self):
        b = Settings.model_validate(self.b["settings"]) if self.b["settings"] else None
        self.x = approval.freeze(self.app, self.s, self.w, "baseline", "reproduction", b)
        put(self.w, snapshot_id=self.x.id)
        return dict(plan_id=self.x.plan_id, configuration=self.x.config)

    def validate_experiment_plan(self):
        x = self.x
        split = validate(
            get(self.s, Version, self.b["dataset_version_id"]),
            approval.settings(x.config),
            self.app.state.config.lab_extended,
        )
        require(split.sha256 == x.config["split_hash"], "Split changed", 409)
        return dict(split_hash=split.sha256, findings=split.findings)

    def generate_experiment_code(self):
        self.x = get(self.s, Snapshot, self.w.state["snapshot_id"])
        require(self.x.code == planning.template(self.x.config), "Template mismatch", 409)
        return dict(snapshot_id=self.x.id, code_hash=self.x.validation["code_hash"])

    def validate_experiment_code(self):
        check = planning.check(self.x.code, self.x.config)
        require(check["valid"] and check == self.x.validation, "Unsafe template", 409)
        return dict(validation=check)

    def request_experiment_approval(self):
        gate, _ = approval.request(
            self.s,
            self.w,
            "experiment_execution",
            "coding",
            [self.x],
            "Review original evidence, assumptions, validation and fixed limits.",
        )
        return dict(request_id=gate.id)

    def submit_approved_experiment(self):
        for key in self.w.state["job_ids"]:
            j = get(self.s, Job, key)
            if not j.run_id:
                if j.role == "hypothesis":
                    get(
                        self.s, Hypothesis, self.w.state["hypothesis_id"]
                    ).review_status = "experiment_running"
                return approval.enqueue(self.app, self.s, self.w, j)
        require(False, "All registered operations already submitted", 409)

    def cancel_authorized_experiment(self):
        approval.cancel(self.s, self.w)
        return dict(status=self.w.status)

    def get_experiment_status(self):
        self.r, self.x = owned_run(self.s, self.wid, self.w.state["active_id"])
        return dict(status=self.r.status, exit_code=self.r.exit_code)

    def get_execution_logs(self):
        return dict(logs=self.r.logs, error=self.r.error)

    def get_experiment_results(self):
        s, w, r = self.s, self.w, self.r
        j = s.scalar(select(Job).where(Job.run_id == r.id, Job.flow_id == w.id))
        require(j and not r.active_plan, "Execution still active", 409)
        usage = approval.reconcile(s, w, r)
        ok = r.status == "completed"
        if ok:
            measurement(s, self.wid, r.id)
        event(s, w, "experiment_" + r.status, j.operation, "execution", artifacts=[r.id])
        if j.role in ("baseline", "repair"):
            if j.role == "repair":
                s.scalar(select(Repair).where(Repair.job_id == j.id)).outcome = r.status
            put(w, baseline_id=r.id)
            if ok:
                w.stage = "verification"
                remember(
                    s,
                    w,
                    "procedural",
                    dict(
                        role=j.role,
                        template_version=self.x.validation["template_version"],
                        algorithm=self.x.config["algorithm"],
                        dataset_version=self.x.config["dataset"]["version_id"],
                        protocol=self.x.config["split_configuration"]["strategy"],
                        configuration_id=self.x.id,
                        validation="execution completed",
                    ),
                    [r.id, self.x.id],
                )
            elif (
                r.status != "cancelled"
                and self.b["reflection"]
                and w.used.get("repairs", 0) < w.limits["repairs"]
            ):
                w.stage = "repair"
            else:
                block(w, "Execution failed or was cancelled. No further automatic repair.")
        elif j.role == "validation":
            optimization.observe(s, w, j, r, usage)
        elif j.role == "final":
            study = get(s, Study, w.state["study_id"])
            study.status = "completed" if ok else "final_failed"
            study.results = {**study.results, "final_run": r.id, "final_metrics": r.metrics}
            w.stage = "hypothesis" if w.kind == "complete" else "report"
        elif j.role == "hypothesis":
            w.stage = (
                "submission"
                if any(not get(s, Job, k).run_id for k in w.state["job_ids"])
                else "evaluation"
            )
        return dict(observation=lab_api.run_view(s, r), usage=usage, role=j.role)

    def analyze_failure(self):
        return repair.propose(self.app, self.s, self.w)

    def compare_published_and_observed_metrics(self):
        self.r, self.x = measurement(self.s, self.wid, self.w.state["baseline_id"])
        return dict(observed=self.r.metrics, published=self.x.config["published_results"])

    def verify_scientific_claim(self):
        self.z = self.s.scalar(select(Verification).where(Verification.run_id == self.r.id))
        if not self.z:
            self.z = verification.verify(self.s, self.r, self.x)
            self.s.flush()
            indexing.queue(self.s, get(self.s, db.Paper, self.x.config["paper_id"]))
        put(self.w, verification_id=self.z.id)
        remember(
            self.s,
            self.w,
            "semantic",
            dict(
                verification_status=self.z.status,
                algorithm=self.x.config["algorithm"],
                configuration_id=self.x.id,
                claim_id=self.z.claim_id,
                source_version=self.z.claim_version,
            ),
            [self.z.id, self.r.id],
        )
        return dict(
            status=self.z.status, comparison=self.z.report["comparison"], verification_id=self.z.id
        )

    def generate_discrepancy_report(self):
        c = self.x.config
        return dict(
            discrepancies=self.z.report["discrepancies"],
            limitations=self.z.report["limitations"],
            critique=[
                dict(severity="review", finding=v)
                for v in c["assumptions"] + c["methodology_deviations"]
            ],
        )

    def create_optimization_plan(self):
        self.spec, self.snapshots = optimization.prepare(self.app, self.s, self.w)
        return dict(protocol=self.spec)

    def validate_search_space(self):
        require(
            all(
                x.validation["valid"]
                and x.config["automation"]["development_sha256"] == self.spec["development_sha256"]
                for x in self.snapshots
            ),
            "Search space validation failed",
            409,
        )
        return dict(validated=len(self.snapshots))

    def request_optimization_approval(self):
        return optimization.register(self.s, self.w, self.spec, self.snapshots)

    def run_approved_optimization_study(self):
        return optimization.next_trial(self.app, self.s, self.w)

    def get_optimization_results(self):
        return optimization.select_final(self.app, self.s, self.w)

    def retrieve_hypothesis_evidence(self):
        return dict(sources=history(self.s, self.w, "retrieval").get("evidence", []))

    def generate_hypothesis_candidates(self):
        return hypotheses.generate(self.s, self.w)

    def design_hypothesis_experiment(self):
        h = get(self.s, Hypothesis, self.w.state["hypothesis_id"])
        return dict(proposed_design=h.proposal["proposed_experiment"])

    def evaluate_registered_hypothesis(self):
        result = hypotheses.evaluate(self.s, self.w)
        self.w.stage = "report"
        return result
