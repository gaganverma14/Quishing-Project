"""
build_dataset.py  (v2)

Builds one dataset per random seed:
  - n_per_template UNIQUE payload strings for each of the 32 templates
    (duplicates are rejected, also across templates of the same category)
  - each payload rendered to a padded 97x97 binary module matrix
  - length matching: inside every (category, group) cell the two classes are
    subsampled so their payload-length histograms are identical
    (bin width 8 characters). 'matched' marks the kept rows.

Usage: python3 build_dataset.py --seed 0 --n 200
"""
import argparse, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
import payload_generators as pg
from qr_generator import payload_to_pixel_matrix, MAX_CANVAS

BIN = 8


def match_mask(lengths, labels, rs):
    keep = np.zeros(len(lengths), dtype=bool)
    bins = lengths // BIN
    for b in np.unique(bins):
        i0 = np.where((bins == b) & (labels == 0))[0]; i1 = np.where((bins == b) & (labels == 1))[0]
        k = min(len(i0), len(i1))
        if k:
            keep[rs.choice(i0, k, replace=False)] = True; keep[rs.choice(i1, k, replace=False)] = True
    return keep


def build(seed, n, out_dir):
    pg.seed(seed); rs = np.random.default_rng(seed)
    rows, X = [], []
    for cat, tl in pg.TEMPLATES.items():
        seen = set()
        for name, lab, grp, fn in tl:
            k, tries = 0, 0
            while k < n:
                tries += 1
                if tries > n * 60:
                    raise RuntimeError(f"template {cat}/{name} cannot produce {n} unique payloads")
                p = fn()
                if p in seen:
                    continue
                try:
                    m = payload_to_pixel_matrix(p)
                except ValueError:
                    continue
                seen.add(p); k += 1
                X.append(m.astype(np.uint8).ravel())
                grid = int(np.max(np.nonzero(m.any(axis=1))[0]) + 1)
                rows.append(dict(category=cat, template=name, label=lab, group=grp, payload=p, length=len(p), grid=grid))
    df = pd.DataFrame(rows); X = np.array(X, dtype=np.uint8)
    df["matched"] = False
    for (cat, grp), idx in df.groupby(["category", "group"]).groups.items():
        idx = np.array(list(idx))
        m = match_mask(df.loc[idx, "length"].values, df.loc[idx, "label"].values, rs)
        df.loc[idx[m], "matched"] = True
    os.makedirs(out_dir, exist_ok=True)
    np.savez_compressed(f"{out_dir}/ds_seed{seed}.npz", X=X)
    df.to_csv(f"{out_dir}/ds_seed{seed}_meta.csv", index=False)
    return df


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--n", type=int, default=200); ap.add_argument("--out", default="../outputs/data")
    a = ap.parse_args(); df = build(a.seed, a.n, a.out)
    print(f"seed {a.seed}: {len(df)} rows, unique payloads={df.payload.nunique()}, kept after length matching={df.matched.sum()}")
    print(df.groupby(["category", "group", "label"]).agg(rows=("matched", "size"), kept=("matched", "sum"),
          mean_len=("length", "mean")).round(1).to_string())
