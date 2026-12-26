"""Synthetic, non-executing checks for the scientific evidence pipeline."""

from collections import defaultdict
from types import SimpleNamespace as NS

import fitz
import pytest

from backend.app.intelligence import (
    claims,
    clustering,
    comparison,
    parser,
    planning,
    research_search,
)
from backend.app.intelligence.agents import hypotheses


STANDARD = "Apply StandardScaler (with_mean=True, with_std=True) to all features."
RAW = "Do not apply scaling, normalization or any other transformation."
RESULT = "Example at k=4 achieves silhouette 0.431247."


def pages(preprocessing, result=RESULT):
    return {
        1: "\n".join(
            [
                "KMeans: init=k-means++, n_init=10, random_state=9, max_iter=200, tol=0.001, algorithm=lloyd.",
                preprocessing,
                "Target labels are excluded from the model.",
                "Use all rows and all feature columns without splitting.",
                "silhouette_score(X, predicted_labels, metric=euclidean)",
                "Runtime: Python 3.11 and sklearn.",
            ]
        ),
        2: result,
    }


@pytest.mark.parametrize("sentence, scaling", [(RAW, "none"), (STANDARD, "standard")])
def test_declared_protocol_follows_selected_claim(sentence, scaling):
    data = pages(sentence)
    (claim,) = clustering.extract(data).claims
    assert claim.dataset == "Example" and claim.reported_value == 0.431247
    assert claim.metric == "silhouette" and not claim.unit
    assert claim.source_references[0].page_number == 2
    quotes = [r.evidence_text for r in claim.source_references]
    assert all(r.evidence_text in data[r.page_number] for r in claim.source_references)
    assert claims.numeric_support(claim, quotes)
    version = NS(
        info={"task_type": "clustering", "target_column": "class"},
        profile={"leakage": [], "columns": {"x": {"unique": 5}, "class": {"unique": 2}}},
    )
    settings = planning.propose(
        NS(current=claim.model_dump()), version, {"facts": {}, "graph": [], "ai": None}, False
    )
    assert settings.features == ["x"]
    assert settings.algorithm == "kmeans" and settings.preprocessing.scaling == scaling
    assert (
        settings.hyperparameters["n_clusters"] == 4 and settings.hyperparameters["max_iter"] == 200
    )
    assert settings.split_configuration.strategy == "full"
    assert settings.split_configuration.random_seed == 9
    assert settings.verification_tolerance["silhouette"] == 0.02


@pytest.mark.parametrize(
    "prep, result",
    [
        (RAW + " " + STANDARD, RESULT),
        ("Do not apply StandardScaler.", RESULT),
        (RAW, RESULT[:-1] + "%."),
        (RAW, RESULT.replace("0.431247", "1.01")),
        (RAW, RESULT.replace("silhouette", "accuracy")),
    ],
)
def test_abstains_from_ambiguous_or_invalid_reports(prep, result):
    assert clustering.extract(pages(prep, result)) is None


def test_styled_title_and_borderless_results():
    with fitz.open() as doc:
        page = doc.new_page()
        page.insert_text((45, 30), "Internal running header", fontsize=9)
        page.insert_text((45, 65), "Clustering in", fontsize=19)
        page.insert_text((45, 95), "Small Samples", fontsize=19)
        assert parser.inspect_pdf(doc)["title"] == "Clustering in Small Samples"
    blocks = []
    for y, values in enumerate(
        [["Dataset", "Count", "Score"], ["Example", "3", "0.41"], ["Example", "4", "0.42"]]
    ):
        lines = [
            {"bbox": (x, y * 20, x + 40, y * 20 + 12), "spans": [{"text": v}]}
            for x, v in zip([10, 120, 215], values)
        ]
        blocks.append({"lines": lines, "bbox": (10, y * 20, 255, y * 20 + 12)})
    (table,) = parser.aligned_tables(NS(get_text=lambda *a, **k: {"blocks": blocks}), 2, [])
    assert table["page_number"] == 2 and table["rows"][1] == ["Example", "4", "0.42"]
    assert parser.heading("7. Reproduction code") == "Implementation Details"


def test_scale_difference_is_a_methodological_gap():
    a = {k: ["same"] for k in comparison.CONDITIONS}
    metric = dict(metric="silhouette", normalized_unit="score")
    assessment = comparison.assess(a, dict(a, preprocessing=["standard"]), metric, metric)
    assert assessment["status"] == "not_directly_comparable"
    refs = {n: dict(paper_id=n, chunk_id=n) for n in [1, 2]}
    conflict = dict(
        category="methodological_difference",
        issue="Different scaling",
        evidence=list(refs.values()),
    )
    gaps = list(
        comparison.opportunities(
            {"evidence": refs}, [conflict], {n: defaultdict(list) for n in refs}
        )
    )
    assert gaps[-1]["category"] == "methodology"


@pytest.mark.parametrize(
    "question, supported",
    [
        ("Which silhouette score does Example report with four clusters?", True),
        ("Which silhouette score does Example report at k=8?", False),
        ("What classification accuracy is reported?", False),
    ],
)
def test_select_quoted_result_or_abstain(question, supported):
    source = dict(
        chunk_id="one",
        paper_id=1,
        page_number=2,
        section="Results",
        content_type="text",
        evidence_text=RESULT + " This is not classification accuracy.",
    )
    result = dict(
        trace={"route": {"parts": [question]}},
        evidence=[source],
        evidence_status="sufficient",
        warnings=[],
        unresolved_questions=[],
    )
    app = NS(state=NS(rag={"llm": NS(status=lambda: {"configured": False})}))
    research_search.answer(app, NS(get=lambda *args: None), 1, question, result)
    if supported:
        assert result["answer"] == RESULT[:-1] and result["citations"] == [source]
    else:
        assert result["evidence_status"] == "insufficient" and not result["citations"]
        assert result["trace"]["answer_method"] == "no_evidence"


def test_scaling_hypothesis_uses_reported_evidence(monkeypatch):
    rows = [NS(attributes={"claim_id": n}, content=RESULT, paper_id=n) for n in [1, 2]]
    items = [
        NS(id=n, current=clustering.extract(pages(p)).claims[0].model_dump())
        for n, p in enumerate([RAW, STANDARD], 1)
    ]

    def cite(row):
        return dict(
            paper_id=row.paper_id,
            paper_title="Synthetic test",
            page_number=2,
            evidence_text=row.content,
        )

    monkeypatch.setattr(hypotheses, "history", lambda *a: {"evidence": [cite(rows[0])]})
    monkeypatch.setattr(hypotheses, "corpus", lambda *a: ([], rows))
    monkeypatch.setattr(hypotheses, "citation", cite)
    monkeypatch.setattr(hypotheses, "event", lambda *a, **k: None)
    w = NS(
        id="flow",
        state={"plan": ["hypothesis"], "baseline_id": None, "study_id": None},
        inputs={"gap_id": None, "paper_ids": [1, 2]},
        owner_id=1,
        workspace_id=1,
        objective="Study scaling",
    )
    proposal = hypotheses.generate(NS(scalars=lambda *a: items, add=lambda h: None), w)["proposal"]
    assert proposal["supporting_paper_ids"] == [1, 2]
    assert proposal["proposed_experiment"]["direction"] == "rank reversal"
    assert proposal["feasibility"] == "low" and "accuracy" not in proposal["research_question"]


def test_report_does_not_assume_publication():
    from itertools import islice
    from backend.app.intelligence.agents.reports import sections

    data = dict(
        summary={"verification": "not_verified"},
        objective="Inspect a synthetic fixture",
        status="completed",
        reason=None,
    )
    assert list(islice(sections(data), 4))[-1] == ("heading", "Reported evidence")


@pytest.mark.parametrize("declared,executed", [(RAW, "standard"), (STANDARD, "standard")])
def test_verification_distinguishes_prose_from_real_scaling_changes(declared, executed):
    from backend.app.intelligence.verification import conditions

    facts = {
        k: [{"value": v}]
        for k, v in {
            "split": "Use all rows and all feature columns without splitting.",
            "preprocessing": declared,
            "metric_definition": "silhouette_score(X, predicted_labels, metric=euclidean)",
        }.items()
    }
    cfg = dict(
        algorithm="kmeans",
        task_type="clustering",
        sources={"facts": facts},
        dataset=dict(name="Example", source=dict(provider="upload"), rows=20, target_column=None),
        features=["x"],
        split_configuration=dict(strategy="full", random_seed=9),
        hyperparameters={"n_clusters": 4},
        preprocessing={"scaling": executed},
        methodology_deviations=[],
        leakage=[],
    )
    manifest = dict(environment=dict(machine="local", versions={}))
    claim = dict(reported={"metric": "silhouette", "basis": "reported"}, evidence=[])
    assessment = conditions(cfg, claim, manifest)
    assert assessment["grade"] == "insufficient_information"
    assert "preprocessing" in assessment["missing"]
    assert assessment["different"] == (["scaling"] if declared == RAW else [])
