"""Small-model extraction. The model selects numbered passages, the server joins exact text."""

import re
from pydantic import Field
from . import claims
from .workspaces import Input


class Finding(Input):
    passage: int
    field: claims.FieldName


class Result(Input):
    passage: int
    claim_type: claims.Kind
    testable: bool
    algorithm: str | None = None
    dataset: str | None = None


class Selection(Input):
    claims: list[Result] = Field(max_length=4)
    facts: list[Finding] = Field(max_length=8)


TASK = """Select the passage IDs that explicitly report scientific results. Use their integer IDs.
For claims select at most four results, such as a measured accuracy, and classify each. Only include
algorithm and dataset names literally present in the selected passage. For facts select up to eight
passage IDs and classify by field. Use empty lists for missing information."""


def extract(llm, pages, deadline, all_pages=None):
    refs = []
    for number, text in pages.items():
        for part in re.split(r"\n\n+|(?<=[.!?])\s+(?=[A-Z])", text):
            for start in range(0, len(part), 1600):
                source = part[start : start + 1600].strip()
                if len(source) >= 5:
                    refs.append(claims.Reference(page_number=number, evidence_text=source))
    if not refs:
        return claims.Extraction(facts=[], claims=[]), {}
    # Keep salient quantitative results near the front of short local context windows.
    refs.sort(key=lambda r: not re.search(r"\d+(?:\.\d+)?\s*%", r.evidence_text))
    data = {"passages": [{"id": i, "text": r.evidence_text} for i, r in enumerate(refs)]}
    selected, usage = llm.generate(Selection, TASK, data, deadline=deadline)
    facts = []
    results = []
    for item in selected.facts:
        if 0 <= item.passage < len(refs):
            ref = refs[item.passage]
            facts.append(
                claims.Fact(
                    field=item.field, value=ref.evidence_text, reference=ref, basis="inferred"
                )
            )
    missing = [
        item["label"]
        for item in claims.readiness(all_pages or pages, [])["checklist"]
        if not item["available"]
    ]
    for item in selected.claims:
        if not 0 <= item.passage < len(refs):
            continue
        ref = refs[item.passage]
        text = ref.evidence_text
        metrics = re.findall(
            r"\b(?:accuracy|precision|recall|F1(?:[- ]score)?|AUC(?:-ROC)?|RMSE|MSE|MAE|training time|inference time)\b",
            text,
            re.I,
        )
        # A selected heading, caption or isolated table cell is not itself a claim.
        predicate = re.search(
            r"\b(achiev\w*|report\w*|improv\w*|outperform\w*|reduc\w*|propos\w*|show\w*|demonstrat\w*|exceed\w*|obtain\w*|reach\w*|yield\w*)\b",
            text,
            re.I,
        )
        if len(text.split()) < 4 or not (predicate or (metrics and re.search(r"\d", text))):
            continue
        values = re.findall(r"(?<![\w.-])(\d+(?:\.\d+)?)\s*(?:%|percent\b)", text, re.I)
        value = float(values[0]) if len(values) == 1 and float(values[0]) <= 100 else None
        details = {
            k: v
            for k, v in (("algorithm", item.algorithm), ("dataset", item.dataset))
            if v and len(v) <= 300 and v.casefold() in text.casefold()
        }
        results.append(
            claims.Candidate(
                claim_text=text,
                claim_type=item.claim_type,
                testable=item.testable,
                source_references=[ref],
                metric=metrics[0] if len(metrics) == 1 else None,
                reported_value=value,
                unit="percent" if value is not None else None,
                missing_information=missing,
                **details,
            )
        )
    return claims.Extraction(facts=facts, claims=results), usage
