"""Bersihkan docs/data/raw/raw_gelombang1.csv -> docs/data/processed/gelombang1/. File raw hanya dibaca.

Jalankan: python3 analysis/01_proses_gelombang1.py   (butuh pandas, scipy, scikit-learn)

Aturan pemilihan peserta hanya memakai prosedur (kelengkapan dan waktu), tidak pernah memakai
SEQ, SUS, atau hasil model. Aturan ini ditetapkan SETELAH data terkumpul (post hoc).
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
RAW, OUT = DATA / "raw" / "raw_gelombang1.csv", DATA / "processed" / "gelombang1"
OUT.mkdir(parents=True, exist_ok=True)

RESEARCHERS = {"L0124012", "L0124013", "L0124016"}  # anggota tim (proposal)
LOGIN_LIMIT = pd.Timestamp("2026-11-26 02:45:00Z")  # batas aktivitas pertama
WAR_WINDOW = (pd.Timestamp("2026-11-26 02:55:00Z"), pd.Timestamp("2026-11-26 02:57:00Z"))
LONG_MS = 60_000

# Satu interaksi = kombinasi ini. SEQ sengaja tidak ikut: klik SEQ berulang tetap interaksi yang sama.
EVENT = ["pid", "round", "widget_type", "course_code", "class_code", "dwell_hover_ms", "mouse_trace_len",
         "selections", "options_display_ms", "keystrokes", "misclicks", "total_ms"]

# ---------- 1. Deduplikasi ----------
raw = pd.read_csv(RAW).sort_values("id")
raw["created_at"] = pd.to_datetime(raw["created_at"])
g = raw.groupby(EVENT, dropna=False)
raw["n_submit"] = g["id"].transform("size")
raw["seq_last"] = g["seq"].transform("last")
raw["seq_conflict"] = (g["seq"].transform("nunique") > 1).astype(int)
raw["kept_id"] = g["id"].transform("first")
raw["seq_kept"] = g["seq"].transform("first")
ev = raw[raw["id"] == raw["kept_id"]].copy()

TASK = ["pid", "round", "widget_type", "course_code"]
ev["retake"] = ev.duplicated(TASK).astype(int)  # matkul sama dikerjakan lagi
ev["long_total"] = (ev["total_ms"] > LONG_MS).astype(int)

# ---------- 2. Status tiap peserta ----------
p = raw.groupby("pid").agg(n_raw=("id", "size"), first_activity=("created_at", "min"))
p["n_clean"] = ev.groupby("pid").size()
p["first_war"] = raw[raw["round"] == 2].groupby("pid")["created_at"].min()


def reasons(pid, r):
    out = []
    if pid in RESEARCHERS:
        out.append("researcher")
    if pd.isna(r.first_war):
        out.append("no_round2")
    elif not WAR_WINDOW[0] <= r.first_war <= WAR_WINDOW[1]:
        out.append("war_not_simultaneous")
    if r.first_activity >= LOGIN_LIMIT:
        out.append("late_login")
    return out


p["reasons"] = [reasons(i, r) for i, r in p.iterrows()]
p["in_29"] = p["reasons"].map(lambda x: not {"researcher", "no_round2"} & set(x))
p["in_main15"] = p["reasons"].map(len) == 0

# ---------- 3. Anonimkan ----------
order = p.reset_index().sort_values(["in_main15", "in_29", "pid"], ascending=[False, False, True])["pid"]
code = {pid: f"P{i:02d}" for i, pid in enumerate(order, 1)}
pd.DataFrame({"code": code.values(), "original_pid": code.keys()}).to_csv(RAW.parent / "pid_map_gelombang1.csv", index=False)


def anon(df):
    df = df.copy()
    df["pid"] = df["pid"].map(code)
    return df


# ---------- 4. Simpan data dan log ----------
drop = ["kept_id", "seq_kept", "widget", "widget_first"]  # dua terakhir: kolom warisan, tidak dipakai
clean = ev.drop(columns=drop).sort_values(["pid", "round", "id"])
sets = {
    "main15": clean[clean["pid"].isin(p.index[p["in_main15"]])],
    "complete29": clean[clean["pid"].isin(p.index[p["in_29"]])],
}
# Analisis juga memakai kode anonim: lipatan GroupKFold bergantung pada urutan pid, jadi hasilnya
# harus bisa diulang persis dari CSV di processed/.
sets = {n: anon(df).sort_values(["pid", "round", "id"]).reset_index(drop=True) for n, df in sets.items()}
for name, df in sets.items():
    a = df.copy()
    a["created_at"] = a["created_at"].dt.strftime("%Y-%m-%dT%H:%M:%S.%f").str[:-3] + "Z"
    a.to_csv(OUT / f"interactions_{name}.csv", index=False)

pl = p.reset_index().assign(
    reasons=lambda d: d["reasons"].str.join(";"),
    first_activity=lambda d: d["first_activity"].dt.strftime("%H:%M:%S"),
    first_war=lambda d: d["first_war"].dt.strftime("%H:%M:%S"),
)
pl = anon(pl).sort_values("pid")
pl.to_csv(OUT / "participants_log.csv", index=False)

dup = raw[raw["id"] != raw["kept_id"]].assign(reason="duplicate_submit")
dup = dup[["id", "pid", "reason", "kept_id", "seq", "seq_kept"]]
anon(dup).to_csv(OUT / "duplicates_log.csv", index=False)

# ---------- 5. Analisis ----------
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


model_rows, test_rows, imp_rows = [], [], []
for name, df in sets.items():
    variants = {
        "seq_first": df,
        "seq_last": df.assign(seq=df["seq_last"]),
        "no_conflict": df[df["seq_conflict"] == 0],
        "no_retake": df[df["retake"] == 0],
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
            model_rows.append(dict(dataset=name, variant=vn, n=len(v), model=mn, mae=mae, r2=r2))
        test_rows.append(dict(dataset=name, variant=vn, test="H3 SEQ: course_picker(a) vs class_picker(b)",
                              **paired(v, "widget_type", "course_picker", "class_picker", "seq")))
        for val in ["seq", "dwell_hover_ms", "selections"]:
            test_rows.append(dict(dataset=name, variant=vn, test=f"H4 {val}: santai(a) vs war(b)",
                                  **paired(v, "condition", "santai", "war", val)))
        b = v.groupby(["pid", "round"]).agg(seq=("seq", "mean"), sus=("sus_score", "first")).dropna().reset_index()
        for lab, bb in [("dua ronde", b), ("ronde 1", b[b["round"] == 1]), ("ronde 2", b[b["round"] == 2])]:
            rho, pv = spearmanr(bb["seq"], bb["sus"])
            test_rows.append(dict(dataset=name, variant=vn, test=f"H5 Spearman SEQ-SUS ({lab})", n=len(bb), rho=rho, p=pv))
    for wt, w in df.groupby("widget_type"):
        X = features(w).drop(columns=["is_class_picker"])
        for f, i in zip(X.columns, tree().fit(X, w["seq"]).feature_importances_):
            imp_rows.append(dict(dataset=name, widget_type=wt, feature=f, gini=i))

models, tests, imps = map(pd.DataFrame, (model_rows, test_rows, imp_rows))
models.round(4).to_csv(OUT / "results_models.csv", index=False)
tests.round(4).to_csv(OUT / "results_tests.csv", index=False)
imps.sort_values(["dataset", "widget_type", "gini"], ascending=[True, True, False]).round(4).to_csv(
    OUT / "results_gini.csv", index=False)

# ---------- 6. Pemeriksaan ----------
assert len(ev) + len(dup) == len(raw)
assert not ev.duplicated(EVENT).any()
for name, n in [("main15", 15), ("complete29", 29)]:
    assert sets[name]["pid"].nunique() == n, name
    assert not pd.read_csv(OUT / f"interactions_{name}.csv")["pid"].str.startswith("L0").any()
print(f"raw {len(raw)} -> interaksi {len(ev)} (duplikat {len(dup)}, SEQ konflik {ev['seq_conflict'].sum()})")
for name, df in sets.items():
    print(name, df["pid"].nunique(), "peserta", len(df), "interaksi | konflik", df["seq_conflict"].sum(),
          "retake", df["retake"].sum(), "long_total", df["long_total"].sum(), "| SUS kosong", df["sus_score"].isna().sum())
