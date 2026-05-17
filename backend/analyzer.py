"""Statistical analysis: schema inference, cleaning, correlations, anomalies, forecasting."""
import io
import json
import numpy as np
import pandas as pd
from typing import Any, Dict, List, Tuple, Optional
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LinearRegression


def load_dataframe(path: str, file_type: str) -> pd.DataFrame:
    if file_type == "csv":
        return pd.read_csv(path)
    if file_type in ("xlsx", "xls"):
        return pd.read_excel(path)
    if file_type == "json":
        try:
            return pd.read_json(path)
        except ValueError:
            with open(path, "r") as f:
                data = json.load(f)
            if isinstance(data, dict):
                # try common shape {"data": [...]} or single record
                for k, v in data.items():
                    if isinstance(v, list):
                        return pd.DataFrame(v)
                return pd.DataFrame([data])
            return pd.DataFrame(data)
    raise ValueError(f"Unsupported file type: {file_type}")


def _infer_col_kind(series: pd.Series) -> str:
    if pd.api.types.is_datetime64_any_dtype(series):
        return "datetime"
    if pd.api.types.is_numeric_dtype(series):
        return "numeric"
    if pd.api.types.is_bool_dtype(series):
        return "boolean"
    # try datetime parse on object
    if series.dtype == object or pd.api.types.is_string_dtype(series):
        sample = series.dropna().astype(str).head(20)
        if len(sample) > 0:
            try:
                parsed = pd.to_datetime(sample, errors="coerce")
                if parsed.notna().sum() >= len(sample) * 0.8:
                    return "datetime"
            except Exception:
                pass
        nunique = series.nunique(dropna=True)
        if 0 < nunique <= max(20, int(len(series) * 0.1)):
            return "categorical"
    return "text"


def schema_summary(df: pd.DataFrame) -> Dict[str, Any]:
    cols = {}
    types = {}
    for c in df.columns:
        kind = _infer_col_kind(df[c])
        types[str(c)] = kind
        col_info = {
            "name": str(c),
            "kind": kind,
            "dtype": str(df[c].dtype),
            "missing": int(df[c].isna().sum()),
            "missing_pct": round(float(df[c].isna().mean() * 100), 2),
            "unique": int(df[c].nunique(dropna=True)),
        }
        if kind == "numeric":
            s = pd.to_numeric(df[c], errors="coerce")
            col_info["min"] = _safe(s.min())
            col_info["max"] = _safe(s.max())
            col_info["mean"] = _safe(s.mean())
            col_info["std"] = _safe(s.std())
        elif kind == "categorical":
            vc = df[c].value_counts().head(5)
            col_info["top_values"] = [
                {"value": str(k), "count": int(v)} for k, v in vc.items()
            ]
        cols[str(c)] = col_info
    return {"columns": cols, "types": types}


def _safe(x):
    if x is None:
        return None
    try:
        if pd.isna(x):
            return None
    except Exception:
        pass
    if isinstance(x, (np.floating, np.integer)):
        x = x.item()
    if isinstance(x, float) and (np.isnan(x) or np.isinf(x)):
        return None
    return x


def overview(df: pd.DataFrame) -> Dict[str, Any]:
    return {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "duplicates": int(df.duplicated().sum()),
        "total_missing": int(df.isna().sum().sum()),
        "memory_kb": round(df.memory_usage(deep=True).sum() / 1024, 2),
    }


def cleaning_suggestions(df: pd.DataFrame, schema: Dict[str, Any]) -> Dict[str, Any]:
    actions = []
    dup = int(df.duplicated().sum())
    if dup > 0:
        actions.append(
            {
                "action": "drop_duplicates",
                "target": "rows",
                "count": dup,
                "reason": f"Found {dup} duplicate rows that skew aggregates.",
            }
        )
    for name, info in schema["columns"].items():
        if info["missing_pct"] > 0:
            method = (
                "fill_median"
                if info["kind"] == "numeric"
                else "fill_mode" if info["kind"] == "categorical" else "fill_unknown"
            )
            actions.append(
                {
                    "action": method,
                    "target": name,
                    "count": info["missing"],
                    "reason": f"Column has {info['missing_pct']}% missing values.",
                }
            )
    return {"actions": actions}


def correlations(df: pd.DataFrame, top_k: int = 5) -> List[Dict[str, Any]]:
    num = df.select_dtypes(include=[np.number])
    if num.shape[1] < 2:
        return []
    corr = num.corr(numeric_only=True)
    pairs = []
    cols = list(corr.columns)
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            v = corr.iloc[i, j]
            if pd.notna(v):
                pairs.append({"a": cols[i], "b": cols[j], "corr": round(float(v), 3)})
    pairs.sort(key=lambda x: abs(x["corr"]), reverse=True)
    return pairs[:top_k]


def numeric_summaries(df: pd.DataFrame, max_cols: int = 6) -> List[Dict[str, Any]]:
    num = df.select_dtypes(include=[np.number])
    out = []
    for c in num.columns[:max_cols]:
        s = num[c].dropna()
        if len(s) == 0:
            continue
        out.append(
            {
                "column": str(c),
                "mean": _safe(s.mean()),
                "median": _safe(s.median()),
                "std": _safe(s.std()),
                "min": _safe(s.min()),
                "max": _safe(s.max()),
                "sum": _safe(s.sum()),
            }
        )
    return out


def build_kpis(df: pd.DataFrame, schema: Dict[str, Any]) -> List[Dict[str, Any]]:
    kpis = [
        {"label": "Rows", "value": int(len(df)), "kind": "count"},
        {"label": "Columns", "value": int(len(df.columns)), "kind": "count"},
        {
            "label": "Missing",
            "value": int(df.isna().sum().sum()),
            "kind": "count",
        },
        {"label": "Duplicates", "value": int(df.duplicated().sum()), "kind": "count"},
    ]
    num = df.select_dtypes(include=[np.number])
    if num.shape[1] > 0:
        first = num.columns[0]
        s = num[first].dropna()
        if len(s) > 0:
            kpis.append(
                {
                    "label": f"{first} (avg)",
                    "value": round(float(s.mean()), 2),
                    "kind": "metric",
                }
            )
            kpis.append(
                {
                    "label": f"{first} (sum)",
                    "value": round(float(s.sum()), 2),
                    "kind": "metric",
                }
            )
    return kpis


def pick_charts(df: pd.DataFrame, schema: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Choose meaningful charts. Returns specs with embedded data for Recharts."""
    charts: List[Dict[str, Any]] = []
    types = schema["types"]
    numeric_cols = [c for c, t in types.items() if t == "numeric"]
    cat_cols = [c for c, t in types.items() if t == "categorical"]
    dt_cols = [c for c, t in types.items() if t == "datetime"]

    # 1) Line/Area: datetime + numeric
    if dt_cols and numeric_cols:
        dcol = dt_cols[0]
        ncol = numeric_cols[0]
        sub = df[[dcol, ncol]].dropna().copy()
        try:
            sub[dcol] = pd.to_datetime(sub[dcol], errors="coerce")
            sub = sub.dropna()
            sub = sub.groupby(pd.Grouper(key=dcol, freq="D"))[ncol].sum().reset_index()
            sub = sub.tail(60)
            data = [
                {"x": r[dcol].strftime("%Y-%m-%d"), "y": _safe(r[ncol])}
                for _, r in sub.iterrows()
            ]
            charts.append(
                {
                    "type": "line",
                    "title": f"{ncol} over time",
                    "x_label": dcol,
                    "y_label": ncol,
                    "data": data,
                }
            )
        except Exception:
            pass

    # 2) Bar: categorical counts
    if cat_cols:
        c = cat_cols[0]
        vc = df[c].value_counts().head(10)
        data = [{"x": str(k), "y": int(v)} for k, v in vc.items()]
        charts.append(
            {
                "type": "bar",
                "title": f"Top {c}",
                "x_label": c,
                "y_label": "count",
                "data": data,
            }
        )

    # 3) Histogram: first numeric
    if numeric_cols:
        n = numeric_cols[0]
        s = pd.to_numeric(df[n], errors="coerce").dropna()
        if len(s) > 0:
            counts, edges = np.histogram(s, bins=min(20, max(5, int(len(s) ** 0.5))))
            data = [
                {
                    "x": f"{round(edges[i], 2)}–{round(edges[i+1], 2)}",
                    "y": int(counts[i]),
                }
                for i in range(len(counts))
            ]
            charts.append(
                {
                    "type": "bar",
                    "title": f"Distribution of {n}",
                    "x_label": n,
                    "y_label": "frequency",
                    "data": data,
                }
            )

    # 4) Scatter: two numeric columns
    if len(numeric_cols) >= 2:
        a, b = numeric_cols[0], numeric_cols[1]
        sub = df[[a, b]].dropna().head(500)
        data = [
            {"x": _safe(r[a]), "y": _safe(r[b])} for _, r in sub.iterrows()
        ]
        charts.append(
            {
                "type": "scatter",
                "title": f"{a} vs {b}",
                "x_label": a,
                "y_label": b,
                "data": data,
            }
        )

    # 5) Pie: small categorical
    if cat_cols:
        c = cat_cols[0]
        vc = df[c].value_counts().head(6)
        if len(vc) <= 6:
            data = [{"name": str(k), "value": int(v)} for k, v in vc.items()]
            charts.append(
                {
                    "type": "pie",
                    "title": f"{c} composition",
                    "data": data,
                }
            )

    return charts


def detect_anomalies(df: pd.DataFrame) -> Dict[str, Any]:
    num = df.select_dtypes(include=[np.number]).dropna()
    if num.shape[0] < 10 or num.shape[1] < 1:
        return {"available": False, "reason": "Not enough numeric data"}
    try:
        iso = IsolationForest(
            n_estimators=100,
            contamination="auto",
            random_state=42,
        )
        preds = iso.fit_predict(num.values)
        scores = -iso.score_samples(num.values)
        mask = preds == -1
        idx = np.where(mask)[0].tolist()
        # take up to 30 anomalies, sorted by severity
        sev_pairs = sorted(
            [(int(i), float(scores[i])) for i in idx], key=lambda x: -x[1]
        )[:30]
        sample = []
        for row_idx, sev in sev_pairs:
            row = num.iloc[row_idx]
            sample.append(
                {
                    "row": int(row_idx),
                    "severity": round(sev, 3),
                    "values": {str(k): _safe(v) for k, v in row.items()},
                }
            )
        return {
            "available": True,
            "total": int(mask.sum()),
            "pct": round(float(mask.mean() * 100), 2),
            "sample": sample,
            "columns_used": [str(c) for c in num.columns],
        }
    except Exception as e:
        return {"available": False, "reason": str(e)}


def forecast_series(df: pd.DataFrame, schema: Dict[str, Any], horizon: int = 14) -> Optional[Dict[str, Any]]:
    types = schema["types"]
    dt_cols = [c for c, t in types.items() if t == "datetime"]
    num_cols = [c for c, t in types.items() if t == "numeric"]
    if not dt_cols or not num_cols:
        return None
    dcol, ncol = dt_cols[0], num_cols[0]
    sub = df[[dcol, ncol]].dropna().copy()
    try:
        sub[dcol] = pd.to_datetime(sub[dcol], errors="coerce")
        sub = sub.dropna()
        if len(sub) < 10:
            return None
        sub = sub.groupby(pd.Grouper(key=dcol, freq="D"))[ncol].sum().reset_index()
        sub = sub.dropna()
        if len(sub) < 5:
            return None
        # Linear regression on time index
        X = np.arange(len(sub)).reshape(-1, 1)
        y = sub[ncol].values.astype(float)
        model = LinearRegression().fit(X, y)
        # residual std for confidence band
        resid = y - model.predict(X)
        std = float(np.std(resid))
        future_X = np.arange(len(sub), len(sub) + horizon).reshape(-1, 1)
        future_y = model.predict(future_X)
        last_date = sub[dcol].iloc[-1]
        history = [
            {"x": r[dcol].strftime("%Y-%m-%d"), "y": _safe(r[ncol]), "kind": "history"}
            for _, r in sub.iterrows()
        ]
        forecast = []
        for i, yh in enumerate(future_y):
            d = (last_date + pd.Timedelta(days=i + 1)).strftime("%Y-%m-%d")
            forecast.append(
                {
                    "x": d,
                    "y": _safe(float(yh)),
                    "lower": _safe(float(yh - 1.96 * std)),
                    "upper": _safe(float(yh + 1.96 * std)),
                    "kind": "forecast",
                }
            )
        trend = "increasing" if model.coef_[0] > 0 else "decreasing"
        return {
            "available": True,
            "target": ncol,
            "time_column": dcol,
            "horizon_days": horizon,
            "trend": trend,
            "slope": round(float(model.coef_[0]), 4),
            "history": history,
            "forecast": forecast,
        }
    except Exception as e:
        return {"available": False, "reason": str(e)}


def dataset_preview(df: pd.DataFrame, n: int = 10) -> List[Dict[str, Any]]:
    head = df.head(n).fillna("").astype(str)
    return head.to_dict(orient="records")


def compact_context(df: pd.DataFrame, schema: Dict[str, Any]) -> str:
    """Compact textual summary of the dataset for the LLM."""
    lines = [
        f"Rows: {len(df)} | Columns: {len(df.columns)}",
        f"Duplicates: {int(df.duplicated().sum())}",
    ]
    for name, info in schema["columns"].items():
        seg = f"- {name} ({info['kind']}, dtype={info['dtype']}, missing={info['missing_pct']}%)"
        if info["kind"] == "numeric":
            seg += f" min={info.get('min')} max={info.get('max')} mean={info.get('mean')}"
        elif info["kind"] == "categorical":
            tv = info.get("top_values", [])[:3]
            seg += " top=" + ",".join(f"{t['value']}({t['count']})" for t in tv)
        lines.append(seg)
    # add a small sample
    sample = dataset_preview(df, 5)
    lines.append("Sample rows:")
    for r in sample:
        lines.append(json.dumps(r)[:300])
    return "\n".join(lines)
