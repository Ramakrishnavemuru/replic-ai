"""Conservative comparison of reported evidence. No inference from absent fields."""

from itertools import combinations
from collections import defaultdict
from difflib import SequenceMatcher
import re
from sqlalchemy import select
from fastapi import HTTPException
from .chunking import citation
from .entities import canonical
from .models import Metadata, Author
from .research_search import corpus


CATEGORIES = {
    "general": "title year authors objective research_problem contribution domain",
    "methodology": "algorithm architecture model baseline methodology feature_extraction preprocessing feature_selection training validation task",
    "datasets": "dataset dataset_version dataset_source samples features class_distribution split augmentation missing_data",
    "settings": "learning_rate batch_size epochs random_seed optimizer loss hyperparameters cross_validation framework hardware implementation protocol metric_definition statistics",
    "results": "metric measurement result",
    "limitations": "limitation dataset_limitation methodology_limitation computational_constraint evaluation_weakness generalizability future_work",
}
CONDITIONS = "dataset dataset_version split protocol metric_definition preprocessing task hyperparameters statistics".split()


def normalize(metric, number, unit):
    metric = metric.lower()
    unit = unit.lower()
    if re.fullmatch(
        r"(?:(?:macro|micro|weighted)[- ])?(?:accuracy|precision|recall|f1(?:[- ]score)?|auc(?:-roc)?|roc-auc)",
        metric,
    ):
        if unit in ("%", "percent", "percentage") and 0 <= number <= 100:
            return number, "%"
        if not unit and 0 <= number <= 1:
            return round(number * 100, 10), "%"
        return None, None
    if metric.endswith("time"):
        if unit == "ms":
            return number / 1000, "s"
        if unit in ("seconds", "second", "s"):
            return number, "s"
        return None, None
    return number, unit or "unspecified"


def assess(a, b, metric_a=None, metric_b=None):
    different = []
    missing = []
    for k in CONDITIONS:
        if not a.get(k) or not b.get(k) or len(a[k]) != 1 or len(b[k]) != 1:
            missing.append(k)
        elif a[k] != b[k]:
            different.append(k)
    for k in (
        "random_seed",
        "learning_rate",
        "optimizer",
        "batch_size",
        "epochs",
        "cross_validation",
        "validation",
    ):
        if a.get(k) != b.get(k) and (a.get(k) or b.get(k)):
            (different if a.get(k) and b.get(k) else missing).append(k)
    if metric_a is None or metric_b is None:
        missing.append("paired measurements")
    elif metric_a["metric"] != metric_b["metric"]:
        different.append("metric")
    elif metric_a["normalized_unit"] != metric_b["normalized_unit"]:
        different.append("unit")
    elif metric_a["normalized_unit"] in (None, "unspecified"):
        missing.append("metric units")
    representation = (
        metric_a and metric_a["metric"] == "silhouette" and "preprocessing" in different
    )
    if representation or set(different) & {
        "dataset",
        "dataset_version",
        "task",
        "protocol",
        "metric_definition",
        "metric",
        "unit",
        "split",
    }:
        status = "not_directly_comparable"
    elif set(missing) & {
        "dataset",
        "task",
        "protocol",
        "split",
        "metric_definition",
        "metric units",
        "paired measurements",
    }:
        status = "insufficient_experimental_information"
    elif missing or different:
        status = "comparable_with_qualifications"
    else:
        status = "directly_comparable"
    return dict(
        status=status,
        different=different,
        missing=missing,
        reasons=(
            [
                "Silhouette depends on distances in the fitted feature space. Scores across preprocessing choices cannot establish model superiority."
            ]
            if representation
            else []
        )
        + ["Different " + k for k in different]
        + ["Missing or ambiguous " + k for k in missing]
        or ["All checked fields agree. Verify the original protocols."],
    )


def compare(s, uid, wid, ids, categories):
    papers, rows = corpus(s, uid, wid, ids)
    if len(papers) != len(set(ids)) or len(papers) < 2:
        raise HTTPException(422, "Choose at least two different papers")
    refs = {}
    bypaper = defaultdict(list)
    for r in rows:
        bypaper[r.paper_id].append(r)
    cells = {}
    measurements = {}
    for p in papers:
        chunks = bypaper[p.id]
        if not chunks:
            raise HTTPException(409, "Wait for indexing or retry the selected papers")
        values = defaultdict(list)

        def put(field, value, r, method, **other):
            if len(values[field]) >= 16 or any(
                x["value"].casefold() == value.casefold()
                or (
                    field == "measurement"
                    and x["metric"] == other["metric"]
                    and x["original"] == other["original"]
                    and x["unit"] == other["unit"]
                    and x.get("context") == other.get("context")
                )
                for x in values[field]
            ):
                return
            if r:
                refs[r.id] = citation(r)
            values[field].append(
                dict(value=value, chunk_id=r.id if r else None, method=method, **other)
            )

        m = s.get(Metadata, p.id)
        authors = ", ".join(
            s.scalars(select(Author.name).where(Author.paper_id == p.id).order_by(Author.position))
        )
        for field, val in [("title", p.title), ("year", m and m.year), ("authors", authors)]:
            if val:
                source = next(
                    (r for r in chunks if str(val).casefold() in r.content.casefold()), None
                )
                put(field, str(val), source, "literal" if source else "library metadata")
        for row in chunks:
            if row.section == "Introduction":
                question = re.search(
                    r"(?i)\bresearch question\s*[:.]?\s*([^?]{5,450}\?)", row.content
                )
                if question:
                    put("objective", question[1], row, "literal")
            if row.section == "Implementation Details":
                code = re.search(
                    r"(?i)\breproduction code\b(?=\s+(?:from|import|def)\b)", row.content
                )
                if code:
                    put("implementation", code[0], row, "literal")
            for f in row.attributes["features"]:
                if f["basis"] != "reported":
                    continue
                field = {"proposed_algorithm": "algorithm", "algorithm_family": "algorithm"}.get(
                    f["field"], f["field"]
                )
                if field == "measurement":
                    n, unit = normalize(f["metric"], f["number"], f["unit"])
                    put(
                        field,
                        f["value"],
                        row,
                        f["method"],
                        metric=f["metric"],
                        original=f["number"],
                        unit=f["unit"],
                        normalized=n,
                        normalized_unit=unit,
                        context=f.get("context"),
                    )
                elif not re.search(
                    r"(?i)^(unknown|missing|not (?:specified|reported|provided)|n/a)\b", f["value"]
                ):
                    put(field, f["value"], row, f["method"])
        cells[p.id] = values
        measurements[p.id] = values["measurement"]
    matrix = []
    for cat, keys in CATEGORIES.items():
        if categories and cat not in categories:
            continue
        for k in keys.split():
            series = [cells[p.id][k] for p in papers]
            matrix.append(
                dict(
                    category=cat,
                    field=k,
                    cells=series,
                    different=len({tuple(v["value"] for v in c) for c in series}) > 1,
                )
            )
    pairs = []
    conflicts = []
    for a, b in combinations(papers, 2):

        def settings(p):
            return {
                k: sorted({v["value"].casefold() for v in vs})
                for k, vs in cells[p.id].items()
                if vs
            }

        left, right = settings(a), settings(b)

        def conflict(x, y, assessment, issue):
            diff = assessment["different"]
            if "dataset" in diff or "dataset_version" in diff:
                category = "dataset_dependent_difference"
            elif set(diff) & {"protocol", "metric", "unit", "metric_definition", "task"}:
                category = "incompatible_evaluation"
            elif diff:
                category = "methodological_difference"
            elif assessment["status"] != "directly_comparable":
                category = "insufficient_evidence_for_comparison"
            else:
                category = "potential_direct_contradiction"
            if len(conflicts) < 100:
                conflicts.append(
                    dict(
                        category=category,
                        issue=issue,
                        claims=[x["value"], y["value"]],
                        paper_ids=[a.id, b.id],
                        settings=[{k: d.get(k) for k in CONDITIONS} for d in (left, right)],
                        assessment=assessment,
                        possible_explanations=assessment["reasons"]
                        + ["Check sampling variation, rounding and implementation choices."],
                        evidence=[refs[x["chunk_id"]], refs[y["chunk_id"]]],
                    )
                )

        same_model = len(left.get("algorithm", [])) == len(right.get("algorithm", [])) == 1 and {
            canonical(x) for x in left["algorithm"]
        } == {canonical(x) for x in right.get("algorithm", [])}
        combinations_found = [
            (x, y)
            for x in measurements[a.id]
            for y in measurements[b.id]
            if x["metric"] == y["metric"] and x.get("context") == y.get("context")
        ]
        if not combinations_found:
            # No matched metric and setting. Keep separate rows in the matrix.
            combinations_found = [(None, None)]
        for x, y in combinations_found[:16]:
            assessment = assess(left, right, x, y)
            if (
                x
                and y
                and (len(left.get("algorithm", [])) != 1 or len(right.get("algorithm", [])) != 1)
            ):
                assessment["missing"].append("unique algorithm identity")
                assessment["reasons"].append("No unique algorithm for this measurement.")
                if assessment["status"] != "not_directly_comparable":
                    assessment["status"] = "insufficient_experimental_information"
            if (
                x
                and y
                and any(
                    sum(
                        v["metric"] == obj["metric"] and v.get("context") == obj.get("context")
                        for v in measurements[pid]
                    )
                    > 1
                    for pid, obj in [(a.id, x), (b.id, y)]
                )
            ):
                assessment["missing"].append("unique metric context")
                assessment["reasons"].append("Multiple reported values need manual alignment.")
                if assessment["status"] != "not_directly_comparable":
                    assessment["status"] = "insufficient_experimental_information"
            pairs.append(dict(paper_ids=[a.id, b.id], measurements=[x, y], **assessment))
            if (
                x
                and y
                and (
                    x["normalized"] != y["normalized"]
                    or x["metric"] != y["metric"]
                    or x["normalized"] is None
                    and x["original"] != y["original"]
                )
            ):
                if (
                    same_model
                    or len(left.get("algorithm", [])) != 1
                    or len(right.get("algorithm", [])) != 1
                ):
                    if not same_model and assessment["status"] == "directly_comparable":
                        assessment = {
                            **assessment,
                            "status": "insufficient_experimental_information",
                            "reasons": ["Algorithm identity unresolved"],
                        }
                    conflict(x, y, assessment, "Reported measurements require reconciliation")

        # Opposing rankings or opposite polarity on closely matched statements.
        def observations(p):
            out = []
            for r in bypaper[p.id]:
                if r.content_type in ("figure_description", "table"):
                    continue
                for line in re.split(r"(?<=[.!?])\s+", r.content):
                    winner = re.search(
                        r"(?i)\b([\w-]+(?: Forest)?) (?:outperforms?|beats?|is better than) ([\w-]+(?: Forest)?)",
                        line,
                    )
                    if winner:
                        out.append((tuple(map(canonical, winner.groups())), False, line, r))
                    elif re.search(
                        r"(?i)\b(?:dataset|method|limitation|robust|generalizes?|effective)\b", line
                    ):
                        out.append(
                            (
                                None,
                                bool(re.search(r"\b(?:no|not|never|cannot)\b", line.lower())),
                                line,
                                r,
                            )
                        )
            return out[:25]

        for x in observations(a):
            for y in observations(b):
                if (x[0] and y[0] and x[0] == y[0][::-1]) or (
                    not x[0]
                    and not y[0]
                    and x[1] != y[1]
                    and SequenceMatcher(None, x[2][:300], y[2][:300]).ratio() > 0.8
                ):
                    for item in (x, y):
                        refs[item[3].id] = citation(item[3])
                    conflict(
                        *[dict(value=i[2], chunk_id=i[3].id) for i in (x, y)],
                        assess(left, right, *combinations_found[0]),
                        "Opposing ranking or conclusion",
                    )
                    break
    return (
        dict(
            papers=[
                dict(id=p.id, title=p.title, version=bypaper[p.id][0].source_version)
                for p in papers
            ],
            matrix=matrix,
            evidence=refs,
            assessments=pairs,
        ),
        conflicts,
        cells,
    )


def opportunities(result, conflicts, cells):
    refs = result["evidence"]
    seen = set()

    def make(title, category, description, kind, direction, ev, resources):
        unique = {e["chunk_id"]: e for e in ev}
        affected = sorted({e["paper_id"] for e in unique.values()})
        if not affected:
            return
        signature = (category, canonical(title), tuple(affected))
        if signature in seen:
            return
        seen.add(signature)
        yield dict(
            title=title,
            category=category,
            description=description,
            basis=kind,
            research_scope="Selected paper collection",
            affected_papers=affected,
            evidence_strength="moderate"
            if len(affected) > 1 or kind == "author_reported"
            else "limited",
            novelty_status="not_independently_verified",
            suggested_investigation=direction,
            required_resources=resources,
            estimated_feasibility="medium" if len(resources) > 1 else "high",
            limitations=[
                "Extraction may omit details. Check full papers and broader literature before drawing conclusions."
            ],
            evidence=list(unique.values())[:40],
        )

    limits = {}
    for pid, fields in cells.items():
        for name in CATEGORIES["limitations"].split()[:-1]:
            for v in fields[name]:
                text = v["value"]
                key = next(
                    (
                        k
                        for k in limits
                        if SequenceMatcher(None, k.lower(), text.lower()).ratio() > 0.82
                    ),
                    text,
                )
                limits.setdefault(key, []).append(refs[v["chunk_id"]])
    for label, ev in limits.items():
        yield from make(
            "Reported limitation · " + label[:110],
            "generalizability",
            label,
            "author_reported",
            "Check whether independent work addresses this reported limitation.",
            ev,
            ["Related literature"],
        )
    checks = [
        (
            "dataset",
            "dataset_version",
            "Dataset version coverage",
            "Confirm versions and investigate compatible datasets.",
            ["Dataset documentation"],
        ),
        (
            "methodology",
            "baseline",
            "Baseline coverage",
            "Check baseline choices and locate matched comparisons.",
            ["Baseline specifications", "Study protocols"],
        ),
        (
            "evaluation",
            "statistics",
            "Statistical reporting",
            "Look for repeated trials, variance and statistical tests.",
            ["Reported trial data"],
        ),
        (
            "reproducibility",
            "random_seed",
            "Random seed reporting",
            "Check appendices and implementation records for seeds.",
            ["Implementation records"],
        ),
        (
            "reproducibility",
            "implementation",
            "Implementation availability",
            "Locate code and detailed settings for the reported methods.",
            ["Code repositories"],
        ),
        (
            "generalizability",
            "validation",
            "External validation",
            "Check whether independent evaluations cover other settings.",
            ["Validation reports", "Compatible datasets"],
        ),
    ]
    for category, key, title, direction, resources in checks:
        evidence = []
        for pid, fields in cells.items():
            if fields[key]:
                continue
            reference = next(
                (
                    v["chunk_id"]
                    for name in (
                        "dataset",
                        "measurement",
                        "methodology",
                        "algorithm",
                        "objective",
                        "result",
                        "limitation",
                    )
                    for v in fields[name]
                    if v["chunk_id"]
                ),
                None,
            )
            if reference:
                evidence.append(refs[reference])
        yield from make(
            title,
            category,
            f"The indexed fields did not identify {key.replace('_', ' ')} for the listed papers. Citations show the study context. Absence needs a full-text check.",
            "literature_check",
            direction,
            evidence,
            resources,
        )
    datasets = {v["value"].casefold() for fields in cells.values() for v in fields["dataset"]}
    if len(datasets) == 1 and all(fields["dataset"] for fields in cells.values()):
        yield from make(
            "Cross-dataset evaluation",
            "dataset",
            "Only one dataset name was identified across the selected papers.",
            "comparison",
            "Look for external validation on other compatible datasets.",
            [refs[f["dataset"][0]["chunk_id"]] for f in cells.values()],
            ["Independent datasets", "Comparable protocols"],
        )
    for c in conflicts:
        yield from make(
            "Unresolved findings · " + c["category"].replace("_", " "),
            "contradictory_evidence"
            if c["category"] == "potential_direct_contradiction"
            else "methodology"
            if c["category"] == "methodological_difference"
            else "evaluation",
            c["issue"] + ". The reports may use different conditions.",
            "comparison",
            "Check experimental comparability and seek independent evidence.",
            c["evidence"],
            ["Study protocols", "Original results"],
        )
