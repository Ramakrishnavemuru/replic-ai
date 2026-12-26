from __future__ import annotations

import hashlib
import math
import re
from collections import Counter
from pathlib import Path

from pypdf import PdfReader


def parse_pdf(path: Path) -> list[str]:
    with path.open("rb") as stream:
        reader = PdfReader(stream, strict=False)
        if reader.is_encrypted:
            raise ValueError("Encrypted PDFs are unsupported")
        if len(reader.pages) == 0 or len(reader.pages) > 100:
            raise ValueError("PDF must contain 1 to 100 pages")
        pages = [(page.extract_text() or "").strip() for page in reader.pages]
    if not any(pages):
        raise ValueError("No extractable text; scanned PDFs require OCR, which is unavailable")
    return pages


def claim_candidates(pages: list[str]) -> list[dict]:
    candidates = []
    for number, content in enumerate(pages, 1):
        for match in re.finditer(r"[^.!?]+[.!?]?", content):
            # Preserve literal PDF whitespace so the candidate remains locatable
            # in a page chunk even when a sentence wraps across lines.
            snippet = match.group(0).strip()
            percent = re.search(r"\b(\d{1,3}(?:\.\d+)?)\s*(?:%|percent\b)", snippet, re.I)
            if not percent or not re.search(r"\b(?:accuracy|f1(?:[- ]score)?)\b", snippet, re.I):
                continue
            value = float(percent.group(1))
            if value > 100:
                continue
            low = snippet.lower()
            candidates.append({
                "page_number": number,
                "text": snippet,
                "metric": "f1" if "f1" in low else "accuracy",
                "reported_value": value / 100,
                "dataset": "iris" if "iris" in low else None,
                "model": "logistic_regression" if "logistic regression" in low else None,
                "missing_information": "Human review required; extraction does not establish the exact split, training data, or provenance.",
            })
    return candidates[:50]


def search_pages(pages: list[dict], query: str, limit: int = 5) -> list[dict]:
    """Local BM25 with citations derived only from stored page text."""
    terms = re.findall(r"[a-z0-9]+", query.lower())
    if not terms:
        return []
    docs = [re.findall(r"[a-z0-9]+", p["text"].lower()) for p in pages]
    if not docs:
        return []
    average = sum(map(len, docs)) / len(docs)
    df = Counter(term for doc in docs for term in set(doc))
    hits = []
    for page, doc in zip(pages, docs):
        counts = Counter(doc)
        score = 0.0
        for term in set(terms):
            if counts[term]:
                idf = math.log(1 + (len(docs) - df[term] + 0.5) / (df[term] + 0.5))
                score += idf * counts[term] * 2.2 / (counts[term] + 1.2 * (0.25 + 0.75 * len(doc) / (average or 1)))
        if score > 0:
            text = page["text"]
            # Quoted evidence is a literal substring of the ingested page.
            candidates = [m.group(0).strip() for m in re.finditer(r"[^.!?\n]+[.!?]?", text)]
            best = max(candidates, key=lambda sentence: (sum(t in sentence.lower() for t in set(terms)), int("%" in sentence)), default=text)
            quote = best[:500].strip()
            hits.append({"paper_id": page["paper_id"], "page": page["number"], "quote": quote, "score": round(score, 5), "page_sha256": hashlib.sha256(text.encode()).hexdigest()})
    return sorted(hits, key=lambda x: x["score"], reverse=True)[:limit]


def verify(reported: float, observed: float | None, run_status: str, same_dataset: bool, tolerance_pp: float = 5.0) -> dict:
    """Classify measured evidence without assigning an invented confidence score.

    A single baseline run can establish agreement within a stated tolerance, but
    cannot by itself establish that an external paper's full method was reproduced.
    """
    basis = {"reported_metric": reported, "observed_metric": observed,
             "run_status": run_status, "same_dataset": same_dataset if observed is not None and run_status == "completed" else None,
             "tolerance_percentage_points": tolerance_pp}
    if observed is None or run_status != "completed":
        return {"classification": "Inconclusive", "reproduction_status": "inconclusive",
                "difference_percentage_points": None, "reason": "No completed experiment with a measured metric",
                "missing_information": ["A completed sandbox run with a validated measured metric"],
                "next_action": "Inspect execution logs and run the approved experiment when the failure is resolved",
                "evidence_basis": basis}
    difference = (observed - reported) * 100
    if not same_dataset:
        classification = "Inconclusive"
        reason = "Dataset does not match the claim"
        status = "inconclusive"
        missing = ["Evidence that the run used the dataset named in the claim"]
        next_action = "Validate the dataset identity and run an approved experiment on the claimed dataset"
    elif abs(difference) <= tolerance_pp:
        classification = "Verified within defined tolerance"
        reason = f"Observed metric is within {tolerance_pp:g} percentage points; one run does not establish general reproducibility"
        status = "verified_within_tolerance"
        missing = ["Independent runs and confirmation that the baseline matches the paper methodology"]
        next_action = "Compare the recorded split and model settings with the paper, then repeat the approved run"
    else:
        classification = "Partially reproduced"
        reason = "Metric differs beyond tolerance; one run does not establish a contradiction"
        status = "partially_reproduced"
        missing = ["Comparable paper methodology and repeated measurements before assessing contradiction"]
        next_action = "Retrieve or clarify the paper methodology and experimental settings before planning another approved run"
    return {"classification": classification, "reproduction_status": status,
            "difference_percentage_points": round(difference, 4), "reason": reason,
            "tolerance_percentage_points": tolerance_pp, "missing_information": missing,
            "next_action": next_action, "evidence_basis": basis}


IRIS_CODE = '''import json
import os
import random
import numpy as np
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

SEED = 42
random.seed(SEED)
np.random.seed(SEED)
data = load_iris()
X_train, X_test, y_train, y_test = train_test_split(
    data.data, data.target, test_size=0.2, random_state=SEED, stratify=data.target
)
model = LogisticRegression(max_iter=500, random_state=SEED)
model.fit(X_train, y_train)
accuracy = float(accuracy_score(y_test, model.predict(X_test)))
metrics = {"accuracy": accuracy, "dataset": "iris", "model": "logistic_regression", "test_size": len(y_test), "seed": SEED}
with open("/output/metrics.json", "w", encoding="utf-8") as stream:
    json.dump(metrics, stream)
print(json.dumps(metrics))
'''


def iris_plan() -> dict:
    return {
        "objective": "Reproduce an Iris classification accuracy claim using a deterministic baseline",
        "dataset": "scikit-learn bundled Iris dataset",
        "preprocessing": "No feature scaling; use original four numeric features",
        "model": "scikit-learn LogisticRegression(max_iter=500)",
        "split": "Stratified 80/20 train/test split",
        "metric": "accuracy",
        "seed": 42,
        "resources": {"cpus": 1, "memory_mb": 512, "timeout_seconds": 70},
        "limitations": "Synthetic claim fixture; this baseline may differ from a paper's actual method.",
    }
