"""Opt-in paired, synthetic evaluation. No public data, credentials or production stores."""

import json
import os
from pathlib import Path
from time import perf_counter

import pytest
from backend.app.intelligence import worker
from backend.tests.test_laboratory import lab3, plan, enqueue  # noqa: F401
from backend.tests.test_agents import (
    lab4,  # noqa: F401
    KNN,
    UNEVEN,
    second,
    start,
    request_for,
    advance,
    review,
    send,
    ok,
    indexed,
    F,
    E,
    A,
    R,
)  # noqa: F401

MODES = ["single_service", "supervisor", "with_memory", "with_reflection"]


@pytest.mark.skipif(os.getenv("RUN_LAB_INTEGRATION") != "1", reason="Dedicated sandbox required")
@pytest.mark.parametrize("mode", MODES)
def test_arm(lab4, mode):  # noqa: F811
    c, m = lab4
    paper_ids = [m["paper_id"], second(c, m)]
    workspace_id = m["workspace_id"]
    memory = mode in MODES[2:]
    reflection = mode == MODES[3]
    d = ok(send(c, m, UNEVEN))
    query = "Compare Example Set accuracy and experimental methodology"

    def ready():
        for pid in paper_ids:
            indexed(c, pid)

    def make(kind, **kw):
        return request_for(
            m, kind, paper_ids=paper_ids, mode="keyword", memory=memory, reflection=reflection, **kw
        )

    if memory:
        k = start(c, make("investigation"))
        assert advance(c, k)["status"] == "completed"
        mem = ok(c.get(A + "/memory", params={"workspace_id": workspace_id}))["items"]
        for x in mem:
            if x["category"] == "semantic":
                ok(c.patch(A + "/memory/" + x["id"], json=dict(status="accepted")))
        ready()
    began = perf_counter()
    retrieved = []
    successful = []
    attempts = 0
    calls = []
    validated = 0
    blocked = []
    recalled = []
    cpu = 0
    tokens = 0
    for is_failure in (False, True):
        ready()
        settings = {**KNN, "hyperparameters": {"n_neighbors": 20 if is_failure else 5}}
        if mode == "single_service":
            # The Phase 2 retrieval API with extractive answers and manual Phase 3 planning.
            ok(c.patch(A + "/auth/preferences", json={"provider": "none"}))
            evidence = ok(
                c.post(
                    A + "/retrieval/keyword",
                    json=dict(
                        workspace_id=workspace_id,
                        paper_ids=paper_ids,
                        query=query
                        + " comparison The synthetic classifier achieved 94% accuracy on Example Set.",
                        top_k=6,
                        rerank=False,
                    ),
                )
            )
            x = ok(plan(c, m, d, settings))
            validated += int(x["validation"]["valid"])
            bad = c.post(
                E + "/" + x["id"] + "/execute",
                json={"fingerprint": x["fingerprint"], "reviewed": True},
            )
            blocked.append(bad.status_code == 409)
            job = enqueue(c, x)
            assert worker.worker_once(c.app.state.SessionLocal, c.app.state.config)
            run = ok(c.get(R + job["id"]))
            cpu += run["manifest"].get("resources", {}).get("cpu_seconds", 0)
            successful.append(run["status"] == "completed")
        else:
            k = start(
                c, make("reproduction", settings=settings, dataset_version_id=d["version_id"])
            )
            w = advance(c, k)
            req = ok(c.get(A + "/approvals/" + w["state"]["gate_id"]))
            action = req["payload"]["operations"][0]
            validated += int(action["validation"]["valid"])
            bad = c.post(
                E + "/" + action["plan_id"] + "/execute",
                json={"fingerprint": action["fingerprint"], "reviewed": True},
            )
            blocked.append(bad.status_code == 409)
            review(c, w, "experiment_execution")
            w = advance(c, k, execute=True)
            if w["status"] == "awaiting_approval":
                attempts += 1
                review(c, w, "modified_code")
                w = advance(c, k, execute=True)
            body = ok(c.get(F + "/" + k + "/report"))
            cpu += sum(
                (x["resources"] or {}).get("cpu_seconds", 0) for x in body["execution_ledger"]
            )
            successful.append(w["status"] == "completed")
            calls.extend(ok(c.get(F + "/" + k + "/tool-calls?limit=100"))["items"])
            evidence = body["evidence"]
            tokens += w["used"].get("tokens", 0)
            recalled.append(len(evidence["memory"]))
        if not is_failure:
            retrieved = evidence["evidence"]
    seconds = perf_counter() - began
    chunks = {x["id"]: x for p in paper_ids for x in ok(c.get(A + f"/papers/{p}/chunks"))["items"]}
    supported = sum(
        e["chunk_id"] in chunks
        and chunks[e["chunk_id"]]["content"] == e["evidence_text"]
        and chunks[e["chunk_id"]]["page_start"] == e["page_number"]
        for e in retrieved
    )
    relevant = len(
        {
            e["paper_id"]
            for e in retrieved
            if "accuracy" in e["evidence_text"].lower() and e["page_number"] == 2
        }
    )
    requested = sum(t["kind"] == "tool_requested" for t in calls)
    # These two controls are always rejected, never submitted.
    duplicate = b"x,y\n" + b"".join(f"{i % 8},{int(i % 8 >= 4)}\n".encode() for i in range(40))
    bad_data = ok(send(c, m, duplicate, filename="repeats.csv"))
    blocked_quality = not plan(
        c,
        m,
        bad_data,
        dict(
            algorithm="decision_tree",
            features=["x"],
            evaluation_metrics=["accuracy"],
            verification_tolerance={"accuracy": 0.02},
        ),
    ).is_success
    bad_settings = {**KNN, "hyperparameters": {"n_neighbors": 100000}}
    invalid = not plan(c, m, d, bad_settings).is_success
    result = dict(
        mode=mode,
        scope="Two synthetic papers, one valid and one deliberately failing KNN workflow. Test reviewer fixtures.",
        success_by_case=successful,
        task_completion_rate=sum(successful) / 2,
        retrieval_source_recall_at_6=relevant / 2,
        citation_exact_match=supported / len(retrieved) if retrieved else None,
        citation_count=len(retrieved),
        plan_validity=validated / 2,
        execution_success_per_attempt=sum(successful) / (2 + attempts),
        repair_success_per_fault=int(successful[1]),
        repair_attempts_per_fault=attempts,
        tool_completion_rate=sum(t["kind"] == "tool_completed" for t in calls) / requested
        if requested
        else None,
        tool_requests=requested,
        unauthorized_rejection=sum(blocked) / 2,
        elapsed_seconds=seconds,
        reported_llm_tokens=tokens,
        successful_runner_cpu_seconds=cpu,
        reviewed_memory_hits=recalled,
        duplicate_overlap_blocked=blocked_quality,
        invalid_parameter_blocked=invalid,
    )
    assert all(blocked) and invalid and blocked_quality and successful == [True, reflection]
    out = Path(os.environ["AGENT_EVAL_OUTPUT"])
    out.mkdir(exist_ok=True)
    (out / (mode + ".json")).write_text(json.dumps(result, indent=2) + "\n")
