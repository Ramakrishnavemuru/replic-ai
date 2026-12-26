"""Literal field extraction shared by comparison, discovery and graph projection."""

import re
from .chunking import normalized
from .clustering import RESULT


ALIASES = {
    "rf": "Random Forest",
    "random forest": "Random Forest",
    "svm": "Support Vector Machine",
    "support vector machine": "Support Vector Machine",
    "cnn": "Convolutional Neural Network",
    "convolutional neural network": "Convolutional Neural Network",
}
LABELS = {
    "dataset name": "dataset",
    "dataset": "dataset",
    "data set": "dataset",
    "dataset version": "dataset_version",
    "version of dataset": "dataset_version",
    "dataset source": "dataset_source",
    "samples": "samples",
    "number of samples": "samples",
    "features": "features",
    "class distribution": "class_distribution",
    "split": "split",
    "data split": "split",
    "test split": "split",
    "augmentation": "augmentation",
    "missing data": "missing_data",
    "objective": "objective",
    "problem": "research_problem",
    "contribution": "contribution",
    "topic": "domain",
    "algorithm": "algorithm",
    "model": "model",
    "architecture": "architecture",
    "baseline": "baseline",
    "method": "methodology",
    "methodology": "methodology",
    "feature selection": "feature_selection",
    "feature extraction": "feature_extraction",
    "training": "training",
    "validation": "validation",
    "preprocessing": "preprocessing",
    "task": "task",
    "protocol": "protocol",
    "evaluation protocol": "protocol",
    "metric definition": "metric_definition",
    "statistics": "statistics",
    "learning rate": "learning_rate",
    "batch size": "batch_size",
    "epochs": "epochs",
    "random seed": "random_seed",
    "optimizer": "optimizer",
    "loss": "loss",
    "cross validation": "cross_validation",
    "framework": "framework",
    "hardware": "hardware",
    "target": "target_column",
    "hyperparameters": "hyperparameters",
    "software dependencies": "software_dependencies",
    "settings": "hyperparameters",
    "code": "implementation",
    "limitations": "limitation",
    "limitation": "limitation",
    "generalizability": "generalizability",
    "metric": "metric",
    "authors": "authors",
    "year": "year",
}
LABEL = re.compile(r"(?i)(?<!\w)(" + "|".join(sorted(LABELS, key=len, reverse=True)) + r")\s*:\s*")
METRIC = r"(?:macro[- ]|micro[- ]|weighted[- ])?(?:accuracy|precision|recall|f1(?:[- ]score)?|auc(?:-roc)?|roc-auc|mse|rmse|mae|inference time|training time)"
VALUE = r"(?P<val>(?<![\w.-])(?:\d+(?:\.\d+)?|\.\d+))\s*(?P<unit>%|percent(?:age)?\b|ms\b|seconds?\b|s\b)?"
RESULTS = [
    re.compile(p, re.I)
    for p in (
        r"\b(?P<metric>" + METRIC + r")\b\s*(?:(?:of|was|is|=|:|at)\s*)?" + VALUE,
        VALUE + r"\s+(?P<metric>" + METRIC + r")\b",
    )
]


def canonical(v):
    name = normalized(str(v)).casefold()
    return ALIASES.get(name, name).casefold()


def fields(row):
    text = row.content
    found = []

    def put(field, value, method="label", basis="reported", **extra):
        value = normalized(value).strip(" .;")
        if (
            not value
            or len(value) > 500
            or any(f["field"] == field and f["value"].casefold() == value.casefold() for f in found)
        ):
            return
        found.append(dict(field=field, value=value, method=method, basis=basis, **extra))

    if row.content_type == "figure_description" or row.section == "References":
        return []
    for k, v in row.attributes.get("fields", {}).items():
        put(k, v, "claim", row.attributes.get("basis", "reported"))
    for f in row.attributes.get("facts", []):
        put(f["field"], f["value"], "structured", f["basis"])
    labels = list(LABEL.finditer(text))
    for i, m in enumerate(labels[:50]):
        value = text[m.end() : labels[i + 1].start() if i + 1 < len(labels) else None]
        put(LABELS[m[1].lower()], re.split(r";|\.\s+|\s+\d+\.\s", value)[0])
    for match in re.finditer(
        r"(?i)\b(?:we (?:used?|evaluated|tested|propose)|evaluated|using|compared)\s+(?:an? )?(Random Forest|Support Vector Machine|Convolutional Neural Network|SVM|CNN|RF|XGBoost|ResNet-?\d+)\b",
        text,
    ):
        put("algorithm", match[1], "pattern")
    if row.content_type == "research_limitation" or re.search(
        r"(?i)\b(?:we (?:did not|could not)|our (?:main )?limitation|limited to)\b", text
    ):
        for line in re.split(r"(?<=[.!?])\s+", text):
            if len(line) > 20 and (
                row.content_type == "research_limitation"
                or re.search(r"(?i)limited to|limitation|we (?:did not|could not)", line)
            ):
                put("limitation", line, "pattern")
    if row.content_type == "table":
        for k, v in zip(row.attributes["columns"], row.attributes["row"]):
            if k and v and k.lower() in ("method", "model", "algorithm", "dataset"):
                put("dataset" if k.lower() == "dataset" else "algorithm", v, "row")
    for m in RESULT.finditer(text):
        score = float(m["score"])
        if -1 <= score <= 1:
            put("dataset", m["dataset"], "pattern")
            put("metric", "silhouette", "pattern")
            put("hyperparameters", "k=" + m["k"], "pattern")
            put(
                "measurement",
                m[0],
                "pattern",
                metric="silhouette",
                number=score,
                unit="unitless",
                context=[m["dataset"].lower(), m["k"]],
            )
    for pattern in RESULTS:
        for m in pattern.finditer(text):
            number = float(m["val"])
            if number > 1e100:
                continue
            metric = m["metric"].lower().replace("f1 score", "f1-score")
            put("metric", m["metric"], "pattern")
            put("measurement", m[0], "pattern", metric=metric, number=number, unit=m["unit"] or "")
    return found[:100]


def enrich(row):
    row.attributes = {
        **row.attributes,
        "features": [] if row.content_type == "experiment_run" else fields(row),
    }
