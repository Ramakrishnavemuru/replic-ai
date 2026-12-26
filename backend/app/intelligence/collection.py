"""Strict result envelope. Only server-named artifacts enter storage."""

import csv
import io
import math
import statistics
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field
from .protocol import packed, sha, frame
from .lab_models import Artifact

Number = Annotated[float, Field(ge=0)]
Point = Annotated[float, Field(ge=0, le=1)]
Token = Annotated[str, Field(pattern=r"^[\w.+-]{1,64}$")]
Scalar = int | float


class Schema(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class Usage(Schema):
    training_seconds: Number
    inference_seconds: Number
    seconds: Number
    cpu_seconds: Number
    peak_kib: int = Field(ge=0)


class Environment(Schema):
    python: Token
    machine: Token
    versions: dict[Token, Token]


class Diagnostics(Schema):
    train_count: int
    encoded_width: int
    training_fill: list[float] | None = None


class Epoch(Schema):
    epoch: int
    train_loss: Number
    validation_loss: Number
    seconds: Number
    train_accuracy: Point | None = None
    validation_accuracy: Point | None = None


class Result(Schema):
    environment: Environment
    resources: Usage
    diagnostics: list[Diagnostics]
    folds: dict[str, list[float | None]]
    classes: list[str]
    predictions: list[tuple[int, int, Scalar | None, Scalar, Point | None]]
    history: list[Epoch]
    report: dict[str, dict[str, float] | float] | None = None
    confusion: list[list[int]] | None = None
    roc: list[tuple[Point, Point]] | None = None
    pr: list[tuple[Point, Point]] | None = None


def ensure(valid):
    if not valid:
        raise ValueError("Invalid sandbox result")


def artifact(r, name, content):
    if not isinstance(content, bytes):
        content = packed(content)
    ensure(len(content) <= 16000000)
    return Artifact(run_id=r.id, name=name, content=content, size=len(content), sha256=sha(content))


def collect(r, x, v, split, raw):
    cfg = x.config
    ensure(0 < len(raw) <= cfg["resources"]["output_bytes"])
    result = Result.model_validate_json(raw)
    env = result.environment
    ensure(
        env.python.startswith("3.11.")
        and {k: v.split("+")[0] for k, v in env.versions.items()} == cfg["dependencies"]
    )
    task = cfg["task_type"]
    target = cfg["target_column"]
    df = frame(v)
    y = df[target] if target else None
    classes = []
    if target and task != "regression":
        y = y.astype(str)
        classes = sorted(y.unique())
        if cfg["positive_label"]:
            classes.sort(key=lambda k: k == cfg["positive_label"])
        y = y.map({k: i for i, k in enumerate(classes)})
    ensure(result.classes == classes and set(result.folds) == set(cfg["evaluation_metrics"]))
    n = len(classes)
    count = len(split.indices)
    ensure(len(result.diagnostics) == count)
    expected = [
        (i, key)
        for i, f in enumerate(split.indices)
        for key in f[
            "test"
            if task != "clustering" or cfg.get("automation", {}).get("inductive")
            else "train"
        ]
    ]
    ensure([(i, key) for i, key, *_ in result.predictions] == expected)
    matrix = [[0] * n for _ in range(n)] if task == "classification" else []
    hits = [0] * count
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["fold", "row", "label", "prediction", "positive_probability"])
    for row in result.predictions:
        i, key, label, pred, prob = row
        ensure((label is None and not target) or (target and label == y.iloc[key]))
        if task == "classification":
            ensure(
                type(pred) is int
                and type(label) is int
                and 0 <= pred < n
                and (prob is not None) == (n == 2)
            )
            matrix[label][pred] += 1
            hits[i] += int(pred == label)
        elif task == "clustering":
            ensure(type(pred) is int and -1 <= pred < len(df))
        writer.writerow(row)
    details = dict(
        resources=result.resources.model_dump(), environment=env.model_dump(), classes=classes
    )
    files = {
        "predictions.csv": out.getvalue().encode(),
        "resource_usage.json": details["resources"],
        "fit_diagnostics.json": [d.model_dump() for d in result.diagnostics],
        "indices.json": split.indices,
    }
    for i, d in enumerate(result.diagnostics):
        ensure(d.train_count == len(split.indices[i]["train"]) and d.encoded_width > 0)
    if task == "classification":
        ensure(
            result.confusion == matrix
            and result.report
            and set(result.report)
            <= set(map(str, range(n))) | {"accuracy", "macro avg", "weighted avg", "micro avg"}
        )
        for row in result.report.values():
            if isinstance(row, dict):
                ensure(
                    set(row) == {"precision", "recall", "f1-score", "support"}
                    and all(
                        0 <= val <= (len(expected) if k == "support" else 1)
                        for k, val in row.items()
                    )
                )
            else:
                ensure(0 <= row <= 1)
        files.update({"confusion_matrix.json": matrix, "classification_report.json": result.report})
        details.update(confusion=matrix, classification_report=result.report)
        for name, curve in (("roc", result.roc), ("pr", result.pr)):
            if curve:
                ensure(n == 2 and len(curve) <= len(expected) + 2)
                files[name + ".json"] = curve
                details[name] = curve[:: max(1, len(curve) // 200)]
    if task == "regression":
        details["scatter"] = [
            row[2:4] for row in result.predictions[:: max(1, len(expected) // 250)]
        ]
    if cfg["algorithm"] == "ann":
        ensure(0 < len(result.history) <= cfg["hyperparameters"]["epochs"])
        details["history"] = files["training_history.json"] = [
            e.model_dump() for e in result.history
        ]
    metrics = {}
    for k, values in result.folds.items():
        ensure(len(values) == count)
        for i, val in enumerate(values):
            if val is None:
                continue
            if task == "classification" and k != "log_loss":
                ensure(0 <= val <= 1)
            elif k in ("silhouette", "adjusted_rand"):
                ensure(-1 <= val <= 1)
            elif k == "r2":
                ensure(val <= 1)
            else:
                ensure(val >= 0)
            if k == "accuracy":
                ensure(math.isclose(val, hits[i] / len(split.indices[i]["test"])))
        value = statistics.mean(values) if None not in values else None
        status = (
            "measured"
            if value is not None
            else "unavailable"
            if k == "adjusted_rand" and not target
            else "undefined"
        )
        metrics[k] = dict(
            value=value,
            status=status,
            folds=values,
            aggregation="unweighted fold mean",
            split=cfg.get("automation", {}).get(
                "partition", cfg["split_configuration"]["strategy"]
            ),
            definition={
                "pr_auc": "average precision",
                "roc_auc": "ROC AUC, multiclass macro OvR",
                "silhouette": "Euclidean, noise counts as a cluster",
            }.get(k, k.replace("_", " ")),
        )
    files["metrics.json"] = metrics
    return metrics, details, [artifact(r, name, content) for name, content in files.items()]
