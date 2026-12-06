"""Gabungkan dua gelombang pengambilan data menjadi satu dataset analisis (-> docs/data/processed/gabungan/).

Jalankan (urutan): python3 analysis/01_proses_gelombang1.py ; python3 analysis/02_proses_gelombang2.py ; python3 analysis/03_gabung_gelombang.py

Gelombang 1 (26 Nov 2026) dan gelombang 2 (2 Des 2026) memakai aplikasi, katalog, dan alur yang sama.
Kolom `wave` mencatat asal tiap baris. Kode peserta dan `id` dinomori ulang supaya tidak bertabrakan.

- interactions_gabungan25.csv : main15 (gelombang 1) + 10 peserta gelombang 2  -> analisis utama
- interactions_gabungan39.csv : complete29 (gelombang 1) + 10 peserta gelombang 2 -> pembanding

Peserta set utama diberi kode P01-P25 dan sisanya P26-P39, jadi kode yang sama berarti orang yang sama di kedua file.
Gelombang 2 tidak diseleksi lagi: kesepuluh peserta lengkap dua ronde dan mulai serentak.
"""
from pathlib import Path

import pandas as pd

PROC = Path(__file__).resolve().parent.parent / "docs" / "data" / "processed"
W1, W2, DATA = PROC / "gelombang1", PROC / "gelombang2", PROC / "gabungan"
DATA.mkdir(parents=True, exist_ok=True)

w1_main = pd.read_csv(W1 / "interactions_main15.csv")
w1_all = pd.read_csv(W1 / "interactions_complete29.csv")
w2 = pd.read_csv(W2 / "interactions_gelombang2.csv")
assert set(w1_main.pid) <= set(w1_all.pid)

w1_all = w1_all.assign(wave=1, src_pid="W1-" + w1_all["pid"])
w2 = w2.assign(wave=2, src_pid="W2-" + w2["pid"])
cols = [c for c in w1_all.columns if c in w2.columns]
both = pd.concat([w1_all[cols], w2[cols]], ignore_index=True)

# Kode baru: set utama dulu (gelombang 1 lalu 2), baru sisanya.
main_src = ["W1-" + p for p in sorted(w1_main.pid.unique())] + sorted(w2.src_pid.unique())
rest_src = sorted(set(both.src_pid) - set(main_src))
code = {s: f"P{i:02d}" for i, s in enumerate(main_src + rest_src, 1)}
both["pid"] = both["src_pid"].map(code)

both = both.sort_values(["wave", "pid", "round", "id"]).reset_index(drop=True)
both["source_id"] = both["id"]  # id asli di file gelombangnya, untuk penelusuran
both["id"] = range(1, len(both) + 1)
first = ["id", "pid", "wave"]
both = both[first + [c for c in both.columns if c not in first]]

sets = {
    "gabungan25": both[both["src_pid"].isin(main_src)],
    "gabungan39": both,
}
for name, df in sets.items():
    df.drop(columns="src_pid", errors="ignore").sort_values(["pid", "round", "id"]).to_csv(
        DATA / f"interactions_{name}.csv", index=False)

pd.DataFrame({"pid": list(code.values()), "asal": list(code.keys())}).assign(
    wave=lambda d: d["asal"].str[1].astype(int),
    in_gabungan25=lambda d: d["asal"].isin(main_src),
).to_csv(DATA / "participants_gabungan.csv", index=False)

# ---------- Pemeriksaan ----------
g25, g39 = (pd.read_csv(DATA / f"interactions_{n}.csv") for n in sets)
assert g25.pid.nunique() == 25 and g39.pid.nunique() == 39
assert len(g25) == len(w1_main) + len(w2) and len(g39) == len(w1_all) + len(w2)
assert g39.id.is_unique and set(g25.pid) <= set(g39.pid)
assert (g39.groupby("pid")["round"].nunique() == 2).all()
assert (g39.groupby("pid")["wave"].nunique() == 1).all()
for name, d in [("gabungan25", g25), ("gabungan39", g39)]:
    print(f"{name}: {d.pid.nunique()} peserta ({d.groupby('wave').pid.nunique().to_dict()} per gelombang), "
          f"{len(d)} interaksi")
