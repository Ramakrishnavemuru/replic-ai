"""Bounded input parser. Launched as a static isolated script, never loads Python objects."""

import csv
import io
import json
import math
import re
import sys
from collections import Counter
import numpy as np
import pandas as pd

NA = {"", "?", "null", "na", "n/a", "nan", "none", "missing", "--"}
ID = r"(?i)(^id$|[_ ]id$|identifier|^index$|subject|patient|account|customer|user_id)"


def distinct(pairs):
    row = dict(pairs)
    if len(row) != len(pairs):
        raise ValueError
    return row


def parse(raw, fmt, n, m, cells):
    if fmt == "parquet":
        import pyarrow.parquet as pq

        pf = pq.ParquetFile(
            io.BytesIO(raw),
            thrift_string_size_limit=1000000,
            thrift_container_size_limit=10000,
            arrow_extensions_enabled=False,
        )
        meta = pf.metadata
        if (
            meta.num_rows > n
            or meta.num_columns > m
            or meta.num_row_groups > 1000
            or meta.num_rows * meta.num_columns > cells
            or sum(meta.row_group(i).total_byte_size for i in range(meta.num_row_groups)) > 40000000
            or any(
                x.max_repetition_level
                or x.max_definition_level > 1
                or x.path != x.name
                or x.physical_type
                not in {"INT32", "INT64", "FLOAT", "DOUBLE", "BOOLEAN", "BYTE_ARRAY"}
                for x in pf.schema
            )
        ):
            raise ValueError
        cols = pf.schema.names
        rows = [
            list(row.values())
            for batch in pf.iter_batches(use_threads=False)
            for row in batch.to_pylist()
        ]
    else:
        text = raw.decode("utf-8-sig")
        if fmt in ("csv", "tsv"):
            it = csv.reader(
                io.StringIO(text, newline=""), delimiter="\t" if fmt == "tsv" else ",", strict=True
            )
            cols = next(it)
            rows = []
            for r in it:
                if not r:
                    continue
                if (
                    len(r) != len(cols)
                    or len(rows) >= n
                    or len(cols) > m
                    or (len(rows) + 1) * len(cols) > cells
                ):
                    raise ValueError
                rows.append(r)
        elif fmt in ("json", "jsonl"):
            records = (
                json.loads(text, object_pairs_hook=distinct)
                if fmt == "json"
                else [
                    json.loads(line, object_pairs_hook=distinct)
                    for line in text.splitlines()
                    if line.strip()
                ]
            )
            if not isinstance(records, list) or not 0 < len(records) <= n:
                raise ValueError
            cols = list(records[0].keys())
            if (
                len(cols) > m
                or len(cols) * len(records) > cells
                or any(not isinstance(r, dict) or r.keys() != records[0].keys() for r in records)
            ):
                raise ValueError
            rows = [[r[k] for k in cols] for r in records]
        else:
            raise ValueError
    if (
        not rows
        or not 1 <= len(cols) <= m
        or len(set(cols)) != len(cols)
        or any(not k.strip() or k != k.strip() or len(k) > 120 or not k.isprintable() for k in cols)
    ):
        raise ValueError
    for r in rows:
        for x in r:
            if x is not None and (
                type(x) not in (int, float, str, bool)
                or len(str(x)) > 2048
                or "\x00" in str(x)
                or (type(x) in (float, int) and not math.isfinite(x))
            ):
                raise ValueError
    return pd.DataFrame(rows, columns=cols)


def finding(title, cols, count, why, action, basis="potential", severity="warning"):
    return dict(
        title=title,
        columns=cols,
        records=int(count),
        evidence=why,
        recommendation=action,
        basis=basis,
        severity=severity,
        review_status="pending",
    )


def describe(df, target, task):
    columns = {}
    issues = []
    leak = []
    n = len(df)
    for k, col in df.items():
        raw = col.map(lambda x: str(x).strip() if pd.notna(x) else "")
        missing = raw.str.casefold().isin(NA)
        tokens = raw[missing].value_counts().to_dict()
        values = raw.mask(missing)
        valid = values.dropna()
        nums = pd.to_numeric(values, errors="coerce")
        kind = "categorical"
        if len(valid) and valid.str.lower().isin(["true", "false"]).all():
            kind = "boolean"
            values = values.str.lower()
        elif len(valid) and nums.count() == len(valid) and not valid.str.match(r"^0[0-9]").any():
            if not np.isfinite(nums.dropna()).all() or nums.abs().max() > 1e30:
                raise ValueError
            kind = "numeric"
            values = nums
        elif valid.str.match(r"^\d{1,4}[-/]\d{1,2}[-/]\d").any():
            dates = pd.to_datetime(valid, errors="coerce", format="mixed", utc=True)
            if dates.notna().all():
                kind = "date"
            if dates.isna().any() or valid.str.replace(r"\d+", "N", regex=True).nunique() > 1:
                issues.append(f"{k} has inconsistent date formats")
        elif nums.count() and nums.count() != len(valid):
            issues.append(f"{k} mixes text and numeric values")
        df[k] = values
        unique = int(values.nunique())
        stats = columns[k] = dict(
            type=kind,
            unique=unique,
            missing=int(missing.sum()),
            missing_pct=round(missing.mean() * 100, 3),
            placeholders=tokens,
        )
        if unique <= 1:
            issues.append(f"{k} is constant or empty")
        elif values.value_counts().iloc[0] / n >= 0.98:
            issues.append(f"{k} is nearly constant")
        if kind == "categorical":
            if unique > max(20, n * 0.7):
                issues.append(f"{k} has high cardinality")
            if valid.str.casefold().nunique() < unique:
                issues.append(f"{k} has inconsistent category case")
        if kind == "numeric":
            x = values.dropna().astype(float)
            q1, q3 = x.quantile([0.25, 0.75])
            iqr = q3 - q1
            bins, edges = np.histogram(x, bins=min(12, unique))
            stats.update(
                min=x.min(),
                max=x.max(),
                mean=x.mean(),
                median=x.median(),
                std=x.std(),
                variance=x.var(),
                q1=q1,
                q3=q3,
                iqr=iqr,
                skewness=x.skew(),
                histogram=bins.tolist(),
                edges=edges.tolist(),
                iqr_outliers=int(((x < q1 - 1.5 * iqr) | (x > q3 + 1.5 * iqr)).sum()),
                z_outliers=int(((x - x.mean()).abs() > 3 * x.std()).sum()),
            )
            if re.search(r"(?i)^(age|count|duration|height|weight)$", k) and x.min() < 0:
                issues.append(f"{k} contains negative values. Check units and range")
        if k == target:
            continue
        if re.search(ID, k):
            stats["duplicate_ids"] = int(values.dropna().duplicated().sum())
            leak.append(
                finding(
                    "Identifier or group",
                    [k],
                    n,
                    "Name suggests an identifier. Repeats " + str(stats["duplicate_ids"]),
                    "Exclude identifiers and split dependent observations by group",
                    "requires_review",
                )
            )
        if kind == "date" or re.search("(?i)future|post_|after|outcome|timestamp|date", k):
            leak.append(
                finding(
                    "Temporal availability",
                    [k],
                    n,
                    "Potential event or post-outcome field",
                    "Check prediction cutoff and use a chronological holdout",
                    "requires_review",
                )
            )
    if target and target not in df:
        raise ValueError
    features = df.drop(columns=[target] if target else [])
    if target:
        for k, v in features.items():
            if (
                df[target].nunique() > 1
                and (v.eq(df[target]) | (v.isna() & df[target].isna())).all()
            ):
                leak.append(
                    finding(
                        "Identical to target",
                        [k],
                        n,
                        "Every value matches the target",
                        "Exclude before modeling",
                        "confirmed",
                        "critical",
                    )
                )
            elif (
                v.nunique() > 1
                and v.nunique() <= min(100, n / 3)
                and df.groupby(k)[target].nunique().max() == 1
            ):
                leak.append(
                    finding(
                        "Possible proxy",
                        [k],
                        n,
                        "One target value per observed category",
                        "Verify availability at prediction",
                    )
                )
    corr = df.select_dtypes(include="number").corr(min_periods=3)
    for i, k in enumerate(corr):
        for other in corr.columns[:i]:
            if abs(corr.loc[k, other]) >= 0.95:
                if target in (k, other):
                    leak.append(
                        finding(
                            "Strong target association",
                            [k, other],
                            df[[k, other]].dropna().shape[0],
                            f"Pearson r = {corr.loc[k, other]:.4f}",
                            "Check for proxies. Correlation alone does not prove leakage",
                        )
                    )
                else:
                    issues.append(f"Redundant features may include {k} and {other}")
    missing = df.isna()
    patterns = Counter(tuple(df.columns[row]) for row in missing.to_numpy() if row.any())
    dup = int(df.duplicated().sum())
    repeated = int(features.duplicated().sum()) if len(features.columns) else 0
    if repeated:
        leak.append(
            finding(
                "Repeated features",
                [],
                repeated,
                "Multiple records have identical inputs",
                "Check source independence before splitting",
            )
        )
    dist = {}
    if target and task == "classification":
        counts = df[target].value_counts()
        if len(counts):
            dist = dict(
                counts=[
                    dict(
                        label=str(label),
                        count=int(count),
                        percent=round(count * 100 / counts.sum(), 2),
                    )
                    for label, count in counts.head(100).items()
                ],
                majority=str(counts.index[0]),
                minority=str(counts.index[-1]),
                imbalance_ratio=counts.max() / counts.min(),
                classes=len(counts),
            )
    rec = ["Verify the unit of observation and any preprocessing done before upload."]
    if missing.any().any():
        rec.append("Fit imputation on training rows only. Resolve missing labels before splitting.")
    if dup:
        rec.append("Investigate duplicate records before removal.")
    if dist.get("imbalance_ratio", 0) > 2:
        rec.append("Consider balanced accuracy, macro F1 and stratified splitting.")
    if any(c.get("iqr_outliers") for c in columns.values()):
        rec.append("Inspect outliers before choosing robust scaling or training-only clipping.")
    report = dict(
        rows=n,
        features=len(features.columns),
        memory_bytes=int(df.memory_usage(deep=True).sum()),
        types=dict(Counter(c["type"] for c in columns.values())),
        columns=columns,
        missing_rows=int(missing.any(axis=1).sum()),
        patterns=patterns.most_common(20),
        duplicates=dup,
        repeated_features=repeated,
        distribution=dist,
        correlations=corr.to_dict(),
        quality=issues[:200],
        leakage=leak,
        recommendations=rec,
        limitations=[
            "Top 20 missing patterns and 100 classes shown. Blank and common placeholder tokens interpreted as missing.",
            "Pearson and IQR diagnostics are exploratory. Independence and upstream fitting need review.",
        ],
    )

    def clean(o):
        if isinstance(o, dict):
            return {k: clean(v) for k, v in o.items()}
        if isinstance(o, (tuple, list)):
            return [clean(v) for v in o]
        if isinstance(o, np.generic):
            o = o.item()
        return None if isinstance(o, float) and not math.isfinite(o) else o

    return clean(report)


if __name__ == "__main__":
    fmt, target, task, *limits = sys.argv[1:]
    frame = parse(sys.stdin.buffer.read(), fmt, *map(int, limits))
    profile = describe(frame, target, task)
    table = dict(
        columns=list(frame.columns),
        data=frame.astype(object).where(frame.notna(), None).values.tolist(),
    )
    print(json.dumps([profile, table], allow_nan=False, separators=(",", ":")))
