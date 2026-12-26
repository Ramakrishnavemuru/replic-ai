"""Persist Optuna trials in application SQL. Rehydrate only scalar, validated distributions."""

from copy import deepcopy
from time import monotonic
import optuna
from sqlalchemy import select
from pydantic import Field
from ... import db
from ..lab_models import Version
from ..datasets import get
from ..protocol import Input, require, Strategy, validate, packed, sha
from . import approval
from .core import Search, measurement, put, charge, event, Exhausted
from .records import Trial, Job, Study

MINIMUM = {"rmse", "mse", "mae", "median_absolute_error", "log_loss", "davies_bouldin"}


class Candidate(Input):
    algorithm: str | None = Field(None, max_length=70)
    hyperparameters: dict[str, int | float | str] = Field({}, max_length=20)
    scaling: str | None = None
    balance: str | None = None
    features: list[str] | None = Field(None, max_length=100)


def variants(c):
    options = {
        "random_forest": ("n_estimators", [10, 30, 50, 100, 150, 200]),
        "logistic_regression": ("C", [0.001, 0.01, 0.1, 1.0, 10.0, 100.0]),
        "svm": ("C", [0.01, 0.1, 1.0, 10.0, 100.0]),
        "svr": ("C", [0.01, 0.1, 1.0, 10.0, 100.0]),
        "knn": ("n_neighbors", [1, 3, 5, 7, 9]),
        "kmeans": ("n_clusters", [2, 3, 4, 5, 6]),
        "ridge": ("alpha", [0.01, 0.1, 1.0, 10.0, 100.0]),
        "lasso": ("alpha", [0.01, 0.1, 1.0, 10.0, 100.0]),
        "linear_regression": (None, [None]),
        "gaussian_nb": (None, [None]),
    }
    key, values = options.get(c["algorithm"], ("max_depth", [1, 2, 3, 5, 10, 15]))
    return [
        dict(hyperparameters={key: i} if key else {}, scaling=sc)
        for sc in ["none", "standard", "robust", "minmax"]
        for i in values
    ]


def adapt(c, item):
    item = Candidate.model_validate(item)
    b = approval.settings(c)
    if item.algorithm and item.algorithm != b.algorithm:
        b.algorithm = item.algorithm
        b.hyperparameters = {}
    require(
        b.algorithm not in ("dbscan", "agglomerative", "ann"),
        "This model requires another validation protocol",
    )
    b.hyperparameters.update(item.hyperparameters)
    if item.features is not None:
        require(
            item.features and set(item.features) <= set(c["features"]),
            "Select a nonempty subset of original inputs",
        )
        b.features = item.features
        for name in ["categorical", "numeric"]:
            setattr(
                b.preprocessing,
                name,
                [x for x in getattr(b.preprocessing, name) if x in item.features],
            )
    for k in ["scaling", "balance"]:
        if getattr(item, k) is not None:
            setattr(b.preprocessing, k, getattr(item, k))
    return type(b).model_validate(b.model_dump())


def prepare(app, s, w):
    search = Search.model_validate(w.inputs["search"])
    r, x = measurement(s, w.workspace_id, w.state["baseline_id"])
    c = x.config
    metric = search.metric or c["evaluation_metrics"][0]
    require(
        metric in c["evaluation_metrics"] and metric != "adjusted_rand",
        "Select a registered objective independent of cluster labels",
    )
    v = get(s, Version, w.inputs["dataset_version_id"])
    projection = approval.project(s, w, r.id, v)
    inductive = c["task_type"] == "clustering"
    configs = []
    seen = set()
    choices = search.candidates or variants(c)
    for i, raw in enumerate([{}] + choices):
        b = adapt(c, raw)
        b.split_configuration = Strategy(
            strategy="stratified" if c["task_type"] == "classification" else "random",
            random_seed=search.seed,
        )
        validate(projection, b, app.state.config.lab_extended, inductive=inductive)
        key = sha(packed(b.model_dump()))
        if key not in seen:
            configs.append(b)
            seen.add(key)
    n = min(search.trials, len(configs) - 1)
    require(n > 0, "No distinct valid candidate")
    if n > w.limits["trials"] - w.used.get("trials", 0) or n + 1 > w.limits["runs"] - w.used.get(
        "runs", 0
    ):
        raise Exhausted("Trial or run budget would be exceeded")
    require(
        search.seconds >= app.state.config.lab_timeout * 2, "Reserve at least two worker timeouts"
    )
    snapshots = []
    started = monotonic()
    for i, b in enumerate(configs):
        require(monotonic() - started < 55, "Reduce the search space")
        snapshots.append(
            approval.freeze(
                app,
                s,
                w,
                "validation",
                "validation control" if not i else f"candidate {i}",
                b,
                c,
                projection,
            )
        )
    spec = dict(
        baseline_id=r.id,
        version_id=v.id,
        metric=metric,
        direction="minimize" if metric in MINIMUM else "maximize",
        sampler=search.sampler,
        seed=search.seed,
        trials=n,
        seconds=search.seconds,
        maximum_worker_seconds=min((n + 1) * app.state.config.lab_timeout, search.seconds),
        tie_break="Lowest measured CPU seconds among tied candidates",
        protocol="One validation control plus sampled candidates. Inner 80/20 split on baseline training rows only. Preprocessing fit on inner training rows.",
        limitation="The original benchmark was already used. Final evaluation is exploratory and requires separate approval.",
        development_sha256=sha(projection.table),
        candidates=[
            dict(
                algorithm=b.algorithm,
                hyperparameters=b.hyperparameters,
                scaling=b.preprocessing.scaling,
                balance=b.preprocessing.balance,
                features=b.features,
            )
            for b in configs
        ],
        ids=[x.id for x in snapshots],
    )
    return spec, snapshots


def register(s, w, spec, snapshots):
    gate, _ = approval.request(
        s,
        w,
        "optimization_study",
        "optimization",
        snapshots,
        "Measure the frozen control and search only the approved validation candidates.",
        spec,
        "trials",
    )
    study = Study(
        flow_id=w.id,
        gate_id=gate.id,
        baseline_id=spec["baseline_id"],
        spec=spec,
        status="awaiting_approval",
    )
    s.add(study)
    s.flush()
    put(w, study_id=study.id)
    return dict(study_id=study.id, request_id=gate.id)


def trials(s, study):
    return list(s.scalars(select(Trial).where(Trial.study_id == study.id).order_by(Trial.number)))


class TrialJournal(optuna.storages.journal.BaseJournalBackend):
    """One transactional SQL journal segment per trial. The workflow revision and
    unique trial number serialize commits. No pickle snapshots or sidecar DB."""

    def __init__(self, rows, active=None):
        self.active = active
        self.logs = [entry for t in rows for entry in t.params.get("journal", [])]

    def read_logs(self, log_number_from):
        return deepcopy(self.logs[log_number_from:])

    def append_logs(self, logs):
        require(self.active is not None, "Read-only Optuna history", 409)
        old = self.active.params
        self.active.params = {**old, "journal": old.get("journal", []) + deepcopy(logs)}
        self.logs.extend(deepcopy(logs))


class BoundedGrid(optuna.samplers.GridSampler):
    def after_trial(self, study, trial, state, values):
        # This is an ask/tell caller. Our registered budget terminates the study.
        return None


class UniqueChoice:
    def sample_independent(self, study, trial, param_name, param_distribution):
        proposed = super().sample_independent(study, trial, param_name, param_distribution)
        sampled = {t.params.get(param_name) for t in study.trials}
        if proposed not in sampled:
            return proposed
        return next(k for k in param_distribution.choices if k not in sampled)


class Random(UniqueChoice, optuna.samplers.RandomSampler):
    pass


class TPE(UniqueChoice, optuna.samplers.TPESampler):
    pass


def restore(study, rows, active=None):
    spec = study.spec
    ids = list(range(1, len(spec["ids"])))
    seed = (spec["seed"] + len(rows)) % (2**32)
    sampler = {
        "random": lambda: Random(seed=seed),
        "grid": lambda: BoundedGrid({"candidate": ids}, seed=spec["seed"]),
        "tpe": lambda: TPE(seed=seed, n_startup_trials=3),
    }[spec["sampler"]]()
    journal = TrialJournal(rows, active)
    storage = optuna.storages.JournalStorage(journal)
    if journal.logs:
        opt = optuna.load_study(study_name=study.id, storage=storage, sampler=sampler)
    else:
        opt = optuna.create_study(
            study_name=study.id, storage=storage, sampler=sampler, direction=spec["direction"]
        )
    return opt, ids


def next_trial(app, s, w):
    study = get(s, Study, w.state["study_id"])
    spec = study.spec
    from .records import Gate, Vote

    gate = get(s, Gate, study.gate_id)
    require(
        gate.payload["details"] == spec
        and gate.flow_id == w.id
        and gate.digest == approval.digest(gate)
        and s.scalar(
            select(Vote.id).where(
                Vote.gate_id == gate.id, Vote.action == "approve", Vote.digest == gate.digest
            )
        ),
        "Study approval missing or changed",
        409,
    )
    rows = trials(s, study)
    used = sum(t.cost.get("seconds", 0) for t in rows)
    if (
        len(rows) > spec["trials"]
        or used + app.state.config.lab_timeout > spec["seconds"]
        or (rows and rows[0].value is None)
    ):
        w.stage = "selection"
        study.status = "selecting"
        return dict(status=study.status, worker_seconds=used)
    candidate = 0
    t = Trial(study_id=study.id, number=len(rows) - 1, status="queued", params={})
    if rows:
        charge(w, trials=1)
        opt, ids = restore(study, rows, t)
        trial = opt.ask()
        candidate = trial.suggest_categorical("candidate", ids)
        require(
            trial.number == t.number and candidate not in {v.params["candidate"] for v in rows},
            "Duplicate candidate or journal mismatch",
            409,
        )
    job = s.scalar(
        select(Job).where(Job.snapshot_id == spec["ids"][candidate], Job.gate_id == study.gate_id)
    )
    require(job, "Missing approved candidate", 409)
    t.job_id = job.id
    t.params = {**t.params, "candidate": candidate, "configuration": spec["candidates"][candidate]}
    s.add(t)
    s.flush()
    study.status = "running"
    return approval.enqueue(app, s, w, job)


def observe(s, w, j, r, usage):
    study = get(s, Study, w.state["study_id"])
    t = s.scalar(select(Trial).where(Trial.job_id == j.id))
    t.cost = {
        **usage,
        **{k: v for k, v in r.manifest.get("resources", {}).items() if k != "seconds"},
        "duration": (db.utc(r.ended_at) - db.utc(r.started_at)).total_seconds()
        if r.started_at
        else None,
    }
    t.value = (
        r.metrics.get(study.spec["metric"], {}).get("value") if r.status == "completed" else None
    )
    t.status = "completed" if t.value is not None else "failed"
    if t.number >= 0:
        opt, _ = restore(study, trials(s, study), t)
        opt.tell(
            t.number,
            t.value,
            state=optuna.trial.TrialState.COMPLETE
            if t.value is not None
            else optuna.trial.TrialState.FAIL,
        )
    event(
        s,
        w,
        "optimization_trial_" + t.status,
        "Validation control" if t.number < 0 else f"Trial {t.number + 1}",
        "optimization",
        artifacts=[r.id, t.id],
    )
    w.stage = "trials"


def analysis(study, rows):
    spec = study.spec
    done = [t for t in rows if t.number >= 0 and t.status in ("completed", "failed")]
    good = [t for t in done if t.value is not None]
    base = rows[0].value if rows else None
    best = None
    if good:
        opt, _ = restore(study, done)
        top = opt.best_value
        best = min((t for t in good if t.value == top), key=lambda t: t.cost["cpu_seconds"])
    diff = best.value - base if best and base is not None else None
    delta = diff if diff is None or spec["direction"] == "maximize" else -diff
    return dict(
        completed=len(done),
        successful=len(good),
        failed=len(done) - len(good),
        pruned=0,
        baseline_validation=base,
        best_validation=best.value if best else None,
        difference=diff,
        absolute_difference=abs(diff) if diff is not None else None,
        relative_improvement=delta / abs(base) if base and delta is not None else None,
        improved=delta > 0 if delta is not None else None,
        best_configuration=best.params["configuration"] if best else None,
        best_trial_id=best.id if best else None,
        total_cpu_seconds=sum(t.cost.get("cpu_seconds", 0) for t in rows),
        peak_kib=max([t.cost.get("peak_kib", 0) for t in rows] + [0]),
        total_duration=sum(t.cost.get("duration") or 0 for t in rows),
        limitation=spec["limitation"],
    )


def select_final(app, s, w):
    study = get(s, Study, w.state["study_id"])
    rows = trials(s, study)
    results = study.results = analysis(study, rows)
    if not results["best_trial_id"]:
        study.status = "failed"
        w.stage = "hypothesis" if w.kind == "complete" else "report"
        return results
    _, x = measurement(s, w.workspace_id, study.baseline_id)
    b = adapt(x.config, results["best_configuration"])
    if x.config["task_type"] == "clustering":
        b.split_configuration = Strategy(
            strategy="random", random_seed=x.config["split_configuration"]["random_seed"]
        )
    final = approval.freeze(app, s, w, "final", "final evaluation", b, x.config)
    if x.config["task_type"] != "clustering":
        require(
            final.config["split_hash"] == x.config["split_hash"], "Final partition changed", 409
        )
    approval.request(
        s,
        w,
        "final_evaluation",
        "optimization",
        [final],
        "Test the selected validation configuration once on the reserved benchmark partition.",
        results,
    )
    study.status = "awaiting_final"
    return results
