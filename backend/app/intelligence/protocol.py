"""Typed plan inputs and reproducible partitioning. No model training in this process."""

import hashlib
import json
from typing import Literal
import numpy as np
import pandas as pd
from fastapi import HTTPException
from pydantic import Field
from sklearn.model_selection import GroupShuffleSplit, KFold, StratifiedKFold, train_test_split
from .workspaces import Input
from .tabular import finding, ID
from .lab_models import Split
import re

Task = Literal["classification", "regression", "clustering"]
METRICS = dict(
    classification="accuracy balanced_accuracy precision recall f1 precision_macro recall_macro f1_macro precision_weighted recall_weighted f1_weighted roc_auc pr_auc log_loss".split(),
    regression="mae mse rmse r2 median_absolute_error".split(),
    clustering="silhouette davies_bouldin calinski_harabasz adjusted_rand".split(),
)
PARAMS = dict(
    min_samples_split=[2, 2, 50],
    min_samples_leaf=[1, 1, 50],
    max_features=["sqrt", "log2"],
    criterion=["gini", "entropy", "log_loss"],
    gamma=["scale", "auto"],
    degree=[3, 1, 6],
    penalty=["l2", "l1"],
    solver=["lbfgs", "liblinear", "saga"],
    metric=["euclidean", "manhattan"],
    weights=["uniform", "distance"],
    colsample_bytree=[1.0, 0.1, 1.0],
    subsample=[1.0, 0.1, 1.0],
    reg_alpha=[0.0, 0.0, 100.0],
    reg_lambda=[1.0, 0.0, 100.0],
    init=["k-means++", "random"],
    n_init=[10, 1, 40],
    C=[1.0, 0.0001, 1000],
    max_iter=[500, 10, 3000],
    max_depth=[12, 1, 40],
    n_estimators=[100, 1, 300],
    n_neighbors=[5, 1, 100],
    alpha=[1.0, 0.0001, 1000],
    kernel=["rbf", "linear", "poly"],
    learning_rate=[0.1, 0.00001, 1],
    n_clusters=[3, 2, 50],
    tol=[0.0001, 0.00000001, 1.0],
    algorithm=["lloyd", "elkan"],
    eps=[0.5, 0.0001, 1000],
    min_samples=[5, 1, 200],
    hidden=[32, 2, 256],
    layers=[1, 1, 4],
    activation=["relu", "tanh"],
    epochs=[20, 1, 100],
    batch_size=[32, 2, 512],
    optimizer=["adam", "sgd"],
    patience=[4, 1, 15],
)
ANN = "hidden layers activation learning_rate epochs batch_size optimizer patience"
MODELS = {
    "classification": dict(
        logistic_regression="C max_iter penalty solver",
        decision_tree="max_depth",
        random_forest="max_depth n_estimators min_samples_split min_samples_leaf max_features criterion",
        svm="C kernel gamma degree",
        knn="n_neighbors weights metric",
        gaussian_nb="",
        gradient_boosting="max_depth n_estimators learning_rate",
        xgboost="max_depth n_estimators learning_rate subsample colsample_bytree reg_alpha reg_lambda",
        ann=ANN,
    ),
    "regression": dict(
        linear_regression="",
        ridge="alpha",
        lasso="alpha max_iter",
        decision_tree_regressor="max_depth",
        random_forest_regressor="max_depth n_estimators",
        svr="C kernel gamma degree",
        gradient_boosting_regressor="max_depth n_estimators learning_rate",
        ann=ANN,
    ),
    "clustering": dict(
        kmeans="n_clusters init n_init max_iter tol algorithm",
        dbscan="eps min_samples",
        agglomerative="n_clusters",
    ),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def packed(obj):
    return json.dumps(obj, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()


def require(ok, message, code=422):
    if not ok:
        raise HTTPException(code, message)


def registry(extended):
    return {
        t: {
            k: dict(
                parameters={p: PARAMS[p] for p in ps.split()},
                metrics=METRICS[t],
                available=extended or k not in ("ann", "xgboost"),
                input="dense tabular",
                resources="quadratic memory or time"
                if k in ("agglomerative", "dbscan", "svm", "svr")
                else "single CPU",
            )
            for k, ps in models.items()
        }
        for t, models in MODELS.items()
    }


class Preprocess(Input):
    missing_values: Literal["mean", "median", "most_frequent", "constant"] = "median"
    scaling: Literal["none", "standard", "minmax", "robust"] = "standard"
    encoding: Literal["one_hot", "ordinal"] = "one_hot"
    categorical: list[str] = Field([], max_length=300)
    numeric: list[str] = Field([], max_length=300)
    balance: Literal["none", "over", "under", "class_weight"] = "none"
    outliers: Literal["none", "clip_iqr"] = "none"
    remove_constants: bool = False
    pca: int | None = Field(None, ge=1, le=100)


class Strategy(Input):
    strategy: Literal[
        "random",
        "stratified",
        "train_validation_test",
        "kfold",
        "stratified_kfold",
        "group",
        "time_series",
        "full",
    ] = "random"
    test_size: float = Field(0.2, gt=0, lt=1)
    validation_size: float = Field(0.15, gt=0, lt=1)
    folds: int = Field(5, ge=2, le=10)
    random_seed: int = Field(42, ge=0, le=2147483647)
    group_column: str | None = None
    time_column: str | None = None


class Partition(Input):
    features: list[str] = Field([], max_length=300)
    split_configuration: Strategy = Strategy()


class Settings(Partition):
    algorithm: str = Field(min_length=1, max_length=80)
    hyperparameters: dict[str, int | float | str] = Field({}, max_length=20)
    preprocessing: Preprocess = Preprocess()
    evaluation_metrics: list[str] = Field(min_length=1, max_length=20)
    verification_tolerance: dict[str, float] = Field(max_length=20)
    assumptions: list[str] = Field([], max_length=40)
    methodology_deviations: list[str] = Field([], max_length=40)
    positive_label: str | None = None


def frame(version):
    return pd.DataFrame(**json.loads(version.table))


def partition(v, request, *, inductive=False):
    df = frame(v)
    cfg = request.split_configuration
    kind = cfg.strategy
    target = v.info["target_column"]
    task = v.info["task_type"]
    group, time = cfg.group_column, cfg.time_column
    require(
        (kind == "group") == bool(group) and (kind == "time_series") == bool(time),
        "Specify only the group or time column required by the strategy",
    )
    cols = request.features or [k for k in df if k not in (target, group, time)]
    require(
        cols and len(set(cols)) == len(cols) and set(cols) <= set(df), "Select unique input columns"
    )
    checks = []

    def critical(title, columns, count, evidence, action):
        checks.append(finding(title, columns, count, evidence, action, "confirmed", "critical"))

    if target in cols:
        critical(
            "Target in features", [target], len(df), "The label is an input", "Remove the target"
        )
    checks.extend(
        f for f in v.profile["leakage"] if not f["columns"] or set(cols) & set(f["columns"])
    )
    y = df[target] if target else None
    require(y is None or not y.isna().any(), "Create a derived version without missing targets")
    require(
        (kind == "full") == (task == "clustering" and not inductive),
        "Clustering requires full-data descriptive evaluation. Supervised tasks require a holdout",
    )
    require(
        task == "classification" or not kind.startswith("stratified"),
        "Stratification requires classification",
    )
    ids = np.arange(len(df))
    seed = cfg.random_seed
    folds = []
    try:
        if kind == "full":
            pairs = [(ids, [])]
        elif kind.endswith("kfold"):
            obj = StratifiedKFold if kind.startswith("stratified") else KFold
            pairs = obj(cfg.folds, shuffle=True, random_state=seed).split(ids, y)
        elif kind == "group":
            require(
                group in df and group != target and not df[group].isna().any(),
                "Select a complete group column",
            )
            pairs = GroupShuffleSplit(1, test_size=cfg.test_size, random_state=seed).split(
                ids, y, df[group]
            )
        elif kind == "time_series":
            require(
                time in df and time != target and not df[time].isna().any(),
                "Select a complete time column",
            )
            order = (
                df[time]
                if pd.api.types.is_numeric_dtype(df[time])
                else pd.to_datetime(df[time], utc=True, format="mixed", errors="raise")
            )
            ordered = order.sort_values(kind="stable").index.to_numpy()
            cut = int(len(df) * (1 - cfg.test_size))
            require(
                0 < cut < len(df) and order[ordered[cut - 1]] < order[ordered[cut]],
                "Time boundary ties. Adjust test size",
            )
            pairs = [(ordered[:cut], ordered[cut:])]
        else:
            pairs = [
                train_test_split(
                    ids,
                    test_size=cfg.test_size,
                    random_state=seed,
                    stratify=y if kind == "stratified" else None,
                )
            ]
        keys = {
            "exact row": pd.util.hash_pandas_object(df, index=False),
            "inputs": pd.util.hash_pandas_object(df[cols], index=False),
        }
        keys.update({k: df[k] for k in df if k != target and re.search(ID, k)})
        for number, (train, test) in enumerate(pairs):
            val = []
            if kind == "train_validation_test":
                train, val = train_test_split(
                    train, test_size=cfg.validation_size / (1 - cfg.test_size), random_state=seed
                )
            parts = [list(map(int, a)) for a in (train, val, test)]
            folds.append(dict(zip(("train", "validation", "test"), parts)))
            if task == "classification":
                require(
                    2 <= y.nunique() <= 100 and y.iloc[train].nunique() == y.nunique(),
                    "Each training fold needs every class and at most 100 classes",
                )
            if kind == "full":
                continue
            for key, series in keys.items():
                seen = set()
                count = 0
                for part in parts:
                    vals = series.iloc[part].dropna()
                    count += int(vals.isin(seen).sum())
                    seen.update(vals)
                if count:
                    why = (
                        f"{count} records overlap earlier partitions of fold {number + 1} by {key}"
                    )
                    if key == "inputs":
                        checks.append(
                            finding(
                                "Matching inputs",
                                cols,
                                count,
                                why,
                                "Investigate dependence before approving",
                            )
                        )
                    else:
                        critical(
                            "Cross-split overlap",
                            [] if key == "exact row" else [key],
                            count,
                            why,
                            "Deduplicate exact repeats or partition by entity",
                        )
        if task == "regression":
            require(
                v.profile["columns"][target]["type"] == "numeric",
                "Regression requires a numeric target",
            )
    except (ValueError, TypeError, IndexError, OverflowError) as exc:
        raise HTTPException(
            422, "Cannot form this split. Check group, date, sample and class sizes"
        ) from exc
    return Split(
        version_id=v.id,
        indices=folds,
        settings=dict(features=cols, split_configuration=cfg.model_dump(), target_column=target),
        findings=checks,
        sha256=sha(packed(folds)),
    )


def validate(v, body, extended, *, inductive=False):
    task = v.info["task_type"]
    model = body.algorithm
    definitions = registry(extended)[task]
    require(
        model in definitions and definitions[model]["available"],
        "Unsupported algorithm for this task or image",
    )
    spec = definitions[model]["parameters"]
    require(set(body.hyperparameters) <= spec.keys(), "Unsupported model parameter")
    params = {}
    for key, values in spec.items():
        val = body.hyperparameters.get(key, values[0])
        if isinstance(values[0], str):
            valid = val in values
        else:
            valid = (
                type(val) in (int, float)
                and (type(values[0]) is float or type(val) is int)
                and values[1] <= val <= values[2]
            )
        require(valid, "Invalid value for " + key)
        # Keep the original estimator defaults when optional controls are absent.
        if (
            key
            in "min_samples_split min_samples_leaf max_features criterion gamma degree penalty solver metric weights colsample_bytree subsample reg_alpha reg_lambda init n_init".split()
            or (model == "kmeans" and key in ("max_iter", "tol", "algorithm"))
        ):
            if key not in body.hyperparameters:
                continue
        params[key] = val
    require(
        params.get("penalty") != "l1" or params.get("solver") in ("liblinear", "saga"),
        "L1 requires a compatible solver",
    )
    require(
        "degree" not in params or params.get("kernel") == "poly",
        "Degree requires a polynomial kernel",
    )
    require(
        not inductive or model == "kmeans", "Only K-means supports inductive cluster evaluation"
    )
    body.hyperparameters = params
    require(
        all(len(text) <= 1000 for text in body.assumptions + body.methodology_deviations),
        "Use shorter review notes",
    )
    metrics = set(body.evaluation_metrics)
    require(
        metrics <= set(METRICS[task]) and len(metrics) == len(body.evaluation_metrics),
        "Invalid metric for this task",
    )
    require(
        set(body.verification_tolerance) == metrics
        and all(0 <= v <= 1e9 for v in body.verification_tolerance.values()),
        "Predefine nonnegative tolerances for every metric",
    )
    if task == "classification":
        require(
            all(t <= 1 for k, t in body.verification_tolerance.items() if k != "log_loss"),
            "Use fractions for classification tolerances",
        )
    prep = body.preprocessing
    if prep.balance != "none":
        require(task == "classification", "Balancing requires classification")
    if prep.balance == "class_weight":
        require(
            model in ("decision_tree", "random_forest", "logistic_regression", "svm"),
            "This estimator cannot use class weights",
        )
    split = partition(v, body, inductive=inductive)
    body.features = split.settings["features"]
    require(
        not any(f["severity"] == "critical" for f in split.findings),
        "Critical leakage. Review the split findings and remove affected features or overlap",
    )
    columns = v.profile["columns"]
    require(
        not set(prep.numeric) & set(prep.categorical)
        and set(prep.numeric + prep.categorical) <= set(body.features),
        "Column groups must be disjoint subsets of inputs",
    )
    require(
        all(columns[k]["type"] == "numeric" for k in prep.numeric),
        "Numeric override contains non-numeric inputs",
    )
    prep.categorical = [
        k for k in body.features if k in prep.categorical or columns[k]["type"] != "numeric"
    ]
    prep.numeric = [k for k in body.features if k not in prep.categorical]
    width = len(prep.numeric) + sum(
        (columns[k]["unique"] + 1 if prep.encoding == "one_hot" else 1) for k in prep.categorical
    )
    require(
        width * v.info["rows"] <= 4000000,
        "Dense design too large. Exclude identifiers or use ordinal encoding",
    )
    require(
        params.get("n_neighbors", 1) <= min(len(f["train"]) for f in split.indices),
        "Too many neighbors",
    )
    require(params.get("n_clusters", 1) < v.info["rows"], "Too many clusters")
    if model == "ann":
        require(
            split.indices[0]["validation"], "ANN needs train_validation_test for early stopping"
        )
    if prep.pca:
        require(
            prep.pca <= min(width, min(len(f["train"]) for f in split.indices)),
            "Too many components",
        )
    if body.positive_label:
        require(
            task == "classification"
            and v.profile["distribution"].get("classes") == 2
            and body.positive_label in [x["label"] for x in v.profile["distribution"]["counts"]],
            "Invalid positive label",
        )
    return split
