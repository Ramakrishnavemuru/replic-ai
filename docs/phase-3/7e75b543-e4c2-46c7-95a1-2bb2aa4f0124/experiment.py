# Reviewed configuration SHA-256 5bf002e94bbd6ad2040cc65b6f362a3bbdc02e85d84a69b234ba0ce6f4f1b96f
"""ReplicAI trusted template v1. Inputs and split IDs are fixed before approval."""

import json
import platform
import resource
import sys
import time
from importlib.metadata import version
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn import metrics as m, cluster, ensemble, tree, svm, linear_model, neighbors, naive_bayes
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.feature_selection import VarianceThreshold
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import (
    StandardScaler,
    MinMaxScaler,
    RobustScaler,
    OneHotEncoder,
    OrdinalEncoder,
)
from sklearn.base import BaseEstimator, TransformerMixin

start = time.perf_counter()
config = json.loads(Path("/work/config.json").read_bytes())
data = pd.DataFrame(**json.loads(Path("/work/table.json").read_bytes()))
folds = json.loads(Path("/work/indices.json").read_bytes())
task = config["task_type"]
classification = task == "classification"
clustering = task == "clustering"
algorithm = config["algorithm"]
seed = config["split_configuration"]["random_seed"]
np.random.seed(seed)
prep = config["preprocessing"]
params = config["hyperparameters"].copy()
target = config["target_column"]
X = data[config["features"]].copy()
for key in prep["categorical"]:
    X[key] = X[key].map(lambda x: str(x) if pd.notna(x) else np.nan)
classes = []
if target:
    if classification or clustering:
        values = data[target].astype(str)
        classes = sorted(values.unique())
        positive = config.get("positive_label")
        if positive:
            classes = sorted(classes, key=lambda x: x == positive)
        y = pd.Categorical(values, categories=classes).codes.astype(int)
    else:
        y = data[target].to_numpy(float)
else:
    y = None


class Clip(TransformerMixin, BaseEstimator):
    def fit(self, x, y=None):
        lo, hi = np.percentile(x, [25, 75], axis=0)
        self.limits = (lo - 1.5 * (hi - lo), hi + 1.5 * (hi - lo))
        return self

    def transform(self, x):
        return np.clip(x, *self.limits)


def pipeline():
    scaler = dict(
        standard=StandardScaler(), minmax=MinMaxScaler(), robust=RobustScaler(), none="passthrough"
    )
    numeric = Pipeline(
        [
            ("fill", SimpleImputer(strategy=prep["missing_values"], keep_empty_features=True)),
            ("clip", Clip() if prep["outliers"] == "clip_iqr" else "passthrough"),
            ("scale", scaler[prep["scaling"]]),
        ]
    )
    enc = (
        OneHotEncoder(handle_unknown="ignore", sparse_output=False)
        if prep["encoding"] == "one_hot"
        else OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)
    )
    categorical = Pipeline(
        [
            (
                "fill",
                SimpleImputer(
                    strategy="most_frequent"
                    if prep["missing_values"] != "constant"
                    else "constant",
                    keep_empty_features=True,
                ),
            ),
            ("encode", enc),
        ]
    )
    steps = [
        (
            "columns",
            ColumnTransformer(
                [("num", numeric, prep["numeric"]), ("cat", categorical, prep["categorical"])]
            ),
        )
    ]
    if prep["remove_constants"]:
        steps.append(("variance", VarianceThreshold()))
    if prep["pca"]:
        steps.append(("pca", PCA(n_components=prep["pca"], random_state=seed)))
    return Pipeline(steps)


def estimator():
    models = dict(
        logistic_regression=linear_model.LogisticRegression,
        decision_tree=tree.DecisionTreeClassifier,
        random_forest=ensemble.RandomForestClassifier,
        svm=svm.SVC,
        knn=neighbors.KNeighborsClassifier,
        gaussian_nb=naive_bayes.GaussianNB,
        gradient_boosting=ensemble.GradientBoostingClassifier,
        linear_regression=linear_model.LinearRegression,
        ridge=linear_model.Ridge,
        lasso=linear_model.Lasso,
        decision_tree_regressor=tree.DecisionTreeRegressor,
        random_forest_regressor=ensemble.RandomForestRegressor,
        svr=svm.SVR,
        gradient_boosting_regressor=ensemble.GradientBoostingRegressor,
        kmeans=cluster.KMeans,
        dbscan=cluster.DBSCAN,
        agglomerative=cluster.AgglomerativeClustering,
    )
    if algorithm == "xgboost":
        from xgboost import XGBClassifier

        models[algorithm] = XGBClassifier
    settings = params.copy()
    if algorithm == "svm":
        settings["probability"] = True
    if prep["balance"] == "class_weight":
        settings["class_weight"] = "balanced"
    model = models[algorithm](**settings)
    if "random_state" in model.get_params():
        model.set_params(random_state=seed)
    return model


def sample(a, b):
    if prep["balance"] not in ("over", "under"):
        return a, b
    rng = np.random.default_rng(seed)
    bins = [np.flatnonzero(b == k) for k in np.unique(b)]
    count = (max if prep["balance"] == "over" else min)(map(len, bins))
    if count * len(bins) * a.shape[1] > 8000000:
        raise ValueError("Resampling exceeds design limit")
    indices = np.concatenate([rng.choice(i, count, replace=len(i) < count) for i in bins])
    rng.shuffle(indices)
    return a[indices], b[indices]


history = []


def neural(a, b, v, w):
    import torch
    from torch import nn

    torch.set_num_threads(1)
    torch.manual_seed(seed)
    layers = []
    size = a.shape[1]
    for _ in range(params["layers"]):
        layers.extend(
            [
                nn.Linear(size, params["hidden"]),
                nn.Tanh() if params["activation"] == "tanh" else nn.ReLU(),
            ]
        )
        size = params["hidden"]
    net = nn.Sequential(*layers, nn.Linear(size, len(classes) if classification else 1))
    opt = (torch.optim.Adam if params["optimizer"] == "adam" else torch.optim.SGD)(
        net.parameters(), lr=params["learning_rate"]
    )
    loss = nn.CrossEntropyLoss() if classification else nn.MSELoss()

    def labels(z):
        return torch.tensor(z, dtype=torch.long) if classification else torch.Tensor(z).view(-1, 1)

    a, b, v, w = torch.Tensor(a), labels(b), torch.Tensor(v), labels(w)
    best = float("inf")
    for epoch in range(params["epochs"]):
        since = time.perf_counter()
        for idx in torch.randperm(len(a)).split(params["batch_size"]):
            opt.zero_grad()
            error = loss(net(a[idx]), b[idx])
            error.backward()
            opt.step()
        with torch.no_grad():
            train, valid = net(a), net(v)
            score = loss(valid, w).item()
            info = dict(
                epoch=epoch + 1,
                train_loss=loss(train, b).item(),
                validation_loss=score,
                seconds=time.perf_counter() - since,
            )
            if classification:
                info.update(
                    train_accuracy=(train.argmax(1) == b).float().mean().item(),
                    validation_accuracy=(valid.argmax(1) == w).float().mean().item(),
                )
            history.append(info)
            if score < best:
                best = score
                saved = {k: x.clone() for k, x in net.state_dict().items()}
                at = epoch
            elif epoch - at >= params["patience"]:
                break
    net.load_state_dict(saved)
    net.train(False)
    return net


def score(name, b, p, probs, x):
    if classification:
        if name == "accuracy":
            return m.accuracy_score(b, p)
        if name == "balanced_accuracy":
            return m.balanced_accuracy_score(b, p)
        if name == "log_loss":
            return m.log_loss(b, probs, labels=np.arange(len(classes)))
        if name in ("roc_auc", "pr_auc"):
            if len(np.unique(b)) != len(classes):
                return None
            if len(classes) == 2:
                return (m.roc_auc_score if name == "roc_auc" else m.average_precision_score)(
                    b, probs[:, 1]
                )
            if name == "roc_auc":
                return m.roc_auc_score(b, probs, multi_class="ovr", average="macro")
            return m.average_precision_score(np.eye(len(classes))[b], probs, average="macro")
        method, _, avg = name.partition("_")
        if not avg and len(classes) != 2:
            return None
        return dict(f1=m.f1_score, precision=m.precision_score, recall=m.recall_score)[method](
            b, p, average=avg or "binary", zero_division=0
        )
    if clustering:
        if name == "adjusted_rand":
            return m.adjusted_rand_score(b, p) if b is not None else None
        if not 1 < len(set(p)) < len(p):
            return None
        return dict(
            silhouette=m.silhouette_score,
            davies_bouldin=m.davies_bouldin_score,
            calinski_harabasz=m.calinski_harabasz_score,
        )[name](x, p)
    if name == "r2":
        if len(b) < 2 or np.ptp(b) == 0:
            return None
        return m.r2_score(b, p, force_finite=False)
    return dict(
        mae=m.mean_absolute_error,
        mse=m.mean_squared_error,
        rmse=m.root_mean_squared_error,
        median_absolute_error=m.median_absolute_error,
    )[name](b, p)


scores = {name: [] for name in config["evaluation_metrics"]}
predictions = []
diagnostics = []
training = inference = 0.0
for i, fold in enumerate(folds):
    print("Fitting training partition", i + 1, file=sys.stderr, flush=True)
    train, val, test = [np.array(fold[k], dtype=int) for k in ["train", "validation", "test"]]
    tick = time.perf_counter()
    transform = pipeline()
    a = transform.fit_transform(X.iloc[train])
    diagnostic = dict(train_count=len(train), encoded_width=a.shape[1])
    if prep["numeric"]:
        transformer = transform.named_steps["columns"].named_transformers_["num"]
        diagnostic["training_fill"] = transformer.named_steps["fill"].statistics_.tolist()
    diagnostics.append(diagnostic)
    if clustering:
        test = train
        x = a
        p = estimator().fit_predict(a)
    else:
        a, labels = sample(a, y[train])
        if algorithm == "ann":
            model = neural(a, labels, transform.transform(X.iloc[val]), y[val])
        else:
            model = estimator().fit(a, labels)
    training += time.perf_counter() - tick
    tick = time.perf_counter()
    probs = None
    if not clustering:
        x = transform.transform(X.iloc[test])
        if algorithm == "ann":
            import torch

            with torch.no_grad():
                out = model(torch.Tensor(x))
                if classification:
                    probs = torch.softmax(out, 1).numpy()
                p = out.argmax(1).numpy() if classification else out.numpy().ravel()
        else:
            p = model.predict(x)
            if classification:
                probs = model.predict_proba(x)
    inference += time.perf_counter() - tick
    b = y[test] if target else None
    for name in scores:
        try:
            value = score(name, b, p, probs, x)
            scores[name].append(float(value) if value is not None and np.isfinite(value) else None)
        except (ValueError, ZeroDivisionError):
            scores[name].append(None)
    for j, key in enumerate(test):
        predictions.append(
            [
                i,
                int(key),
                b[j].item() if target else None,
                p[j].item(),
                float(probs[j, 1]) if classification and len(classes) == 2 else None,
            ]
        )
    print("Evaluated partition", i + 1, file=sys.stderr, flush=True)

result = {
    "predictions": predictions,
    "classes": classes,
    "folds": scores,
    "diagnostics": diagnostics,
    "history": history,
}
if classification:
    b, p = map(np.array, zip(*[(r[2], r[3]) for r in predictions]))
    labels = np.arange(len(classes))
    result["confusion"] = m.confusion_matrix(b, p, labels=labels).tolist()
    result["report"] = m.classification_report(
        b, p, labels=labels, output_dict=True, zero_division=0
    )
    if len(classes) == len(set(b)) == 2:
        probability = [r[-1] for r in predictions]
        fpr, tpr, _ = m.roc_curve(b, probability)
        precision, recall, _ = m.precision_recall_curve(b, probability)
        result["roc"] = list(zip(fpr, tpr))
        result["pr"] = list(zip(recall, precision))
usage = resource.getrusage(resource.RUSAGE_SELF)
result["resources"] = dict(
    training_seconds=training,
    inference_seconds=inference,
    seconds=time.perf_counter() - start,
    cpu_seconds=usage.ru_utime + usage.ru_stime,
    peak_kib=usage.ru_maxrss,
)
result["environment"] = dict(
    python=platform.python_version(),
    machine=platform.machine(),
    versions={dep: version(dep) for dep in config["dependencies"]},
)
output = Path("/output/result.json")
output.write_text(json.dumps(result, allow_nan=False, separators=(",", ":")))
sys.stdout.buffer.write(output.read_bytes())
