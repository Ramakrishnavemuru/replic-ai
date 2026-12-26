"""Standalone pytest checks over JSON. No template compilation or execution."""

import json
import os


def test_preserved_design():
    before, after = json.loads(os.environ["REVIEW_CONTRACT"])
    for key in (
        "algorithm",
        "features",
        "target_column",
        "evaluation_metrics",
        "verification_tolerance",
        "split_hash",
        "dataset_version",
        "resources",
        "dependencies",
        "preprocessing",
    ):
        assert before[key] == after[key]


def test_only_supported_correction():
    before, after = json.loads(os.environ["REVIEW_CONTRACT"])
    changed = {
        key
        for key in before["hyperparameters"]
        if before["hyperparameters"][key] != after["hyperparameters"][key]
    }
    assert changed == {"n_neighbors"}
    assert before["algorithm"] == "knn" and after["hyperparameters"]["n_neighbors"] >= 1
    assert before["hyperparameters"]["n_neighbors"] > after["hyperparameters"]["n_neighbors"]
