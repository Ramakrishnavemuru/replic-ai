"""Literal, page-cited K-means results. Never run code found in a source."""

import re

from .claims import Candidate, Fact, Reference, Extraction

RESULT = re.compile(
    r"\b(?P<dataset>[A-Z][\w-]{1,60})\s+(?:at|with)\s+k\s*=\s*(?P<k>\d{1,4})\s+"
    r"(?:achieves?|reports?|yields?)\s+(?:a\s+)?silhouette(?:\s+score)?\s*(?:of\s+|[:=]\s*)?"
    r"(?P<score>[+-]?(?:\d+\.\d+|\.\d+))(?![\d\w]|\s*%|\s*percent)",
    re.I,
)
MODEL = re.compile(r"\bK-?Means\s*:\s*([^\n]{1,350})", re.I)
PARAM = re.compile(
    r"\b(init|n_init|random_state|max_iter|tol|algorithm)\s*=\s*([a-z0-9+_.-]+)", re.I
)


def extract(pages):
    facts = []
    claims = []

    def matches(pattern):
        return [(n, m) for n, text in pages.items() for m in pattern.finditer(text)]

    configs = matches(MODEL)
    if len(configs) != 1:
        return None
    page, match = configs[0]

    def reference(n, m):
        return Reference(page_number=n, evidence_text=m[0])

    model = reference(page, match)

    def add(field, value, ref):
        facts.append(Fact(field=field, value=value, basis="reported", reference=ref))

    params = {k.lower(): v.rstrip(".") for k, v in PARAM.findall(match[1])}
    required = {"init", "n_init", "max_iter", "tol", "algorithm", "random_state"}
    if params.keys() != required or len(PARAM.findall(match[1])) != len(required):
        return None
    if any(not value or len(value) > 300 for value in params.values()):
        return None
    add("proposed_algorithm", "KMeans", model)
    add("hyperparameters", match[1], model)
    add("random_seed", params["random_state"], model)
    references = [model]
    if matches(re.compile(r"\b(?:not|never)\s+apply StandardScaler\b", re.I)):
        return None
    for field, pattern in [
        ("preprocessing", r"(?:Do not apply scaling|Apply StandardScaler)[^.]{0,250}\."),
        ("metric_definition", r"silhouette_score\([^)]{1,150}metric\s*=\s*euclidean\)"),
        ("split", r"Use all rows and all feature columns[^.]{0,180}\."),
        ("training", r"Target labels are excluded[^.]{0,120}\."),
        ("software_dependencies", r"Runtime:[^\n]{10,240}"),
    ]:
        found = matches(re.compile(pattern, re.I))
        if len(found) != 1:
            return None
        ref = reference(*found[0])
        references.append(ref)
        add(field, ref.evidence_text, ref)
        if field == "preprocessing":
            params["scaling"] = (
                "standard" if "standardscaler" in ref.evidence_text.lower() else "none"
            )
    params["metric"] = "euclidean"
    params["split"] = "full"
    results = matches(RESULT)
    if not results or len(results) > 40:
        return None
    for n, m in results:
        value = float(m["score"])
        if not -1 <= value <= 1 or int(m["k"]) < 2:
            continue
        ref = reference(n, m)
        add("dataset", m["dataset"], ref)
        claims.append(
            Candidate(
                claim_text=m[0],
                claim_type="performance",
                testable=True,
                dataset=m["dataset"],
                algorithm="KMeans",
                metric="silhouette",
                reported_value=value,
                experimental_settings={**params, "n_clusters": m["k"]},
                source_references=[ref, *references],
            )
        )
    return Extraction(facts=facts, claims=claims) if claims else None
