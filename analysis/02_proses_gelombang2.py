"""Gelombang 2 (2 Des 2026): docs/data/raw/raw_gelombang2.csv -> docs/data/processed/gelombang2/. File raw hanya dibaca.

Jalankan: python3 analysis/02_proses_gelombang2.py   (butuh pandas, scipy, scikit-learn)

Gelombang 2 diikuti 10 responden tambahan (bukan anggota tim) dengan aplikasi yang bug kiriman ganda SEQ-nya sudah
diperbaiki, dan server tidak down (gelombang 1 sempat down). Katalog dan alur sama dengan gelombang 1.

Metode sengaja sama dengan analysis/01_proses_gelombang1.py (deduplikasi, fitur, model, uji H3-H5), supaya hasil kedua gelombang
bisa dibandingkan langsung. Tidak ada peserta yang dibuang: semua 10 orang lengkap dua ronde dan mulai serentak.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr, wilcoxon
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR
from sklearn.tree import DecisionTreeRegressor

DATA = Path(__file__).resolve().parent.parent / "docs" / "data"
RAW, OUT = DATA / "raw" / "raw_gelombang2.csv", DATA / "processed" / "gelombang2"
OUT.mkdir(parents=True, exist_ok=True)
LONG_MS = 60_000

# Sama dengan 01_proses_gelombang1.py: satu interaksi = kombinasi ini, SEQ tidak ikut.
EVENT = ["pid", "round", "widget_type", "course_code", "class_code", "dwell_hover_ms", "mouse_trace_len",
         "selections", "options_display_ms", "keystrokes", "misclicks", "total_ms"]

# ---------- 1. Deduplikasi ----------
raw = pd.read_csv(RAW).sort_values("id")
g = raw.groupby(EVENT, dropna=False)
raw["n_submit"] = g["id"].transform("size")
raw["seq_last"] = g["seq"].transform("last")
raw["seq_conflict"] = (g["seq"].transform("nunique") > 1).astype(int)
raw["kept_id"] = g["id"].transform("first")
ev = raw[raw["id"] == raw["kept_id"]].copy()
ev["retake"] = ev.duplicated(["pid", "round", "widget_type", "course_code"]).astype(int)
ev["long_total"] = (ev["total_ms"] > LONG_MS).astype(int)

clean = ev.drop(columns=["kept_id", "widget", "widget_first"]).sort_values(["pid", "round", "id"])
clean = clean.reset_index(drop=True)
clean.to_csv(OUT / "interactions_gelombang2.csv", index=False)

# ---------- 2. Analisis (identik dengan 01_proses_gelombang1.py bag. 5) ----------
BASE = ["dwell_hover_ms", "mouse_trace_len", "selections", "options_display_ms", "first_key_latency_ms",
        "keystrokes", "misclicks", "total_ms", "attempts", "fail_full", "fail_conflict", "wrong_pick"]
LOGGED = ["dwell_hover_ms", "mouse_trace_len", "total_ms"]


def tree():
    return DecisionTreeRegressor(max_depth=5, min_samples_leaf=10, random_state=0)


MODELS = {
    "baseline_mean": DummyRegressor(),
    "decision_tree": tree(),
    "linear_regression": make_pipeline(StandardScaler(), LinearRegression()),
    "random_forest": RandomForestRegressor(200, min_samples_leaf=5, random_state=0, n_jobs=-1),
    "svr": make_pipeline(StandardScaler(), SVR()),
}


def features(df):
    X = df[BASE].fillna(0).copy()
    X[LOGGED] = np.log1p(X[LOGGED])
    X["is_class_picker"] = (df["widget_type"] == "class_picker").astype(int)
    X["is_war"] = (df["condition"] == "war").astype(int)
    return X


def paired(df, col, a, b, value):
    """Wilcoxon atas rata-rata per peserta; diff = b - a, r = matched-pairs rank-biserial."""
    w = df.groupby(["pid", col])[value].mean().unstack().dropna()
    d = w[b] - w[a]
    nz = d[d != 0]
    rk = nz.abs().rank()
    return dict(n=len(w), mean_a=w[a].mean(), mean_b=w[b].mean(), diff=d.mean(),
                p=wilcoxon(w[b], w[a]).pvalue, rank_biserial=(rk[nz > 0].sum() - rk[nz < 0].sum()) / rk.sum())


def holm(p):
    p = np.asarray(p, float)
    order, m, run, adj = np.argsort(p), len(p), 0.0, np.empty(len(p))
    for i, j in enumerate(order):
        run = max(run, (m - i) * p[j])
        adj[j] = min(run, 1.0)
    return adj


model_rows, test_rows, imp_rows = [], [], []
variants = {
    "seq_first": clean,
    "seq_last": clean.assign(seq=clean["seq_last"]),
    "no_conflict": clean[clean["seq_conflict"] == 0],
    "no_retake": clean[clean["retake"] == 0],
}
for vn, v in variants.items():
    X = features(v)
    for mn, m in MODELS.items():
        s = []
        for sd in range(5):
            cv = GroupKFold(5, shuffle=True, random_state=sd)
            y = cross_val_predict(m, X, v["seq"], groups=v["pid"], cv=cv)
            s.append((mean_absolute_error(v["seq"], y), r2_score(v["seq"], y)))
        mae, r2 = np.mean(s, axis=0)
        model_rows.append(dict(dataset="gelombang2", variant=vn, n=len(v), model=mn, mae=mae, r2=r2))
    rows = [dict(test="H3 SEQ: course_picker(a) vs class_picker(b)",
                 **paired(v, "widget_type", "course_picker", "class_picker", "seq"))]
    for val in ["seq", "dwell_hover_ms", "selections"]:
        rows.append(dict(test=f"H4 {val}: santai(a) vs war(b)", **paired(v, "condition", "santai", "war", val)))
    for r, ph in zip(rows, holm([r["p"] for r in rows])):  # empat uji, sama dengan notebook
        r["p_holm"] = ph
    b = v.groupby(["pid", "round"]).agg(seq=("seq", "mean"), sus=("sus_score", "first")).dropna().reset_index()
    for lab, bb in [("dua ronde", b), ("ronde 1", b[b["round"] == 1]), ("ronde 2", b[b["round"] == 2])]:
        rho, pv = spearmanr(bb["seq"], bb["sus"])
        rows.append(dict(test=f"H5 Spearman SEQ-SUS ({lab})", n=len(bb), rho=rho, p=pv))
    a = b.groupby("pid")[["seq", "sus"]].mean()
    rho, pv = spearmanr(a["seq"], a["sus"])
    rows.append(dict(test="H5 Spearman SEQ-SUS (rata-rata per peserta)", n=len(a), rho=rho, p=pv))
    test_rows += [dict(dataset="gelombang2", variant=vn, **r) for r in rows]

for wt, w in clean.groupby("widget_type"):
    X = features(w).drop(columns=["is_class_picker"])
    for f, i in zip(X.columns, tree().fit(X, w["seq"]).feature_importances_):
        imp_rows.append(dict(dataset="gelombang2", widget_type=wt, feature=f, gini=i))

models, tests, imps = map(pd.DataFrame, (model_rows, test_rows, imp_rows))
models.round(4).to_csv(OUT / "results_gelombang2_models.csv", index=False)
tests.round(4).to_csv(OUT / "results_gelombang2_tests.csv", index=False)
imps.sort_values(["widget_type", "gini"], ascending=[True, False]).round(4).to_csv(
    OUT / "results_gelombang2_gini.csv", index=False)

# ---------- 3. Pemeriksaan ----------
assert len(ev) + (raw["id"] != raw["kept_id"]).sum() == len(raw)
assert not ev.duplicated(EVENT).any()
assert clean["pid"].nunique() == 10 and (clean.groupby("pid")["round"].nunique() == 2).all()
assert not clean["pid"].str.startswith("L0").any()
print(f"raw {len(raw)} -> interaksi {len(ev)} (duplikat {len(raw) - len(ev)}, SEQ konflik {ev['seq_conflict'].sum()})")
print("gelombang2", clean["pid"].nunique(), "peserta", len(clean), "interaksi | retake", clean["retake"].sum(),
      "long_total", clean["long_total"].sum(), "| SUS kosong", clean["sus_score"].isna().sum())
print(models[models.variant == "seq_first"][["model", "mae", "r2"]].round(3).to_string(index=False))
print(tests[tests.variant == "seq_first"].drop(columns=["dataset", "variant"]).round(3).to_string(index=False))
