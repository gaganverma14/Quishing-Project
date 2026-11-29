"""
run_experiments.py  (v2)

All experiments for ONE seed. Positive class = malicious.

  E1  Detection: train/test on the base templates (unique payload strings,
      75/25 stratified split). Models: LightGBM, logistic regression, and a
      length-only baseline that sees only payload length and QR grid size.
      Run on length-matched data (main) and on unmatched data (shortcut check).
  E2  Cross-category: LightGBM trained on one category, tested on the base
      templates of every other category.
  E3  Generalization: models from E1 (trained on base templates only) tested
      on the held-out 'test' templates, which are cue-inverted and unseen.
  E4  Mitigation: add the 'aug' templates (disjoint from the 'test'
      templates) to training, then test on the held-out 'test' templates and
      on the base test split (so degradation is measured on unseen rows).
  E6  Feature importance (seed 0 only).
  E7  Template-pair generalization: for every (benign template, malicious template) pair of a category,
      train on the other six templates and test on the held-out pair (16 folds per category). Training and
      test rows are length-matched. A length-only model is run on the same folds as a control.

Usage: python3 run_experiments.py --seed 0
"""
import argparse, os, sys, time, warnings
import numpy as np, pandas as pd
import lightgbm as lgb
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix, roc_auc_score

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data_generation"))
from build_dataset import match_mask
CATS = ["wifi", "upi", "vcard", "calendar"]
DATA = "../outputs/data"; OUT = "../outputs/results"


def metrics(y, p, proba):
    tn, fp, fn, tp = confusion_matrix(y, p, labels=[0, 1]).ravel()
    d = dict(n=len(y), acc=(tp + tn) / len(y), tpr=tp / (tp + fn) if tp + fn else np.nan,
             tnr=tn / (tn + fp) if tn + fp else np.nan)
    d["precision"] = tp / (tp + fp) if tp + fp else 0.0
    d["f1"] = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0
    d["auc"] = roc_auc_score(y, proba) if len(set(y)) > 1 else np.nan
    return d


def make(name, seed):
    if name == "lightgbm":
        return lgb.LGBMClassifier(n_estimators=150, max_depth=6, learning_rate=0.1, random_state=seed, n_jobs=4, verbosity=-1)
    if name == "logreg":
        return LogisticRegression(max_iter=300, random_state=seed)
    return lgb.LGBMClassifier(n_estimators=100, max_depth=4, learning_rate=0.1, random_state=seed, n_jobs=2, verbosity=-1)  # length_only


class Feat:
    def __init__(self, X, df): self.X, self.M = X, df[["length", "grid"]].values.astype(np.float32)
    def get(self, name, idx): return self.M[idx] if name == "length_only" else self.X[idx].astype(np.float32)


def fit_eval(name, feat, y, tr, tests, seed, rows, base):
    m = make(name, seed); m.fit(feat.get(name, tr), y[tr])
    for tname, te in tests.items():
        if len(te) == 0: continue
        p = m.predict(feat.get(name, te)); pr = m.predict_proba(feat.get(name, te))[:, 1]
        rows.append(dict(base, model=name, test=tname, n_train=len(tr), **metrics(y[te], p, pr)))
    return m


def run(seed):
    t0 = time.time()
    df = pd.read_csv(f"{DATA}/ds_seed{seed}_meta.csv"); X = np.load(f"{DATA}/ds_seed{seed}.npz")["X"]
    y = df.label.values; feat = Feat(X, df); rows = []; models = {}; splits = {}
    for matched in [True, False]:
        sel = (lambda d: d & df.matched.values) if matched else (lambda d: d)
        pool_tr, pool_te, pool_hard = [], [], []
        for c in CATS:
            ic = (df.category == c).values
            base = np.where(sel(ic & (df.group == "base").values))[0]
            aug = np.where(sel(ic & (df.group == "aug").values))[0]
            hard = np.where(sel(ic & (df.group == "test").values))[0]
            tr, te = train_test_split(base, test_size=0.25, stratify=y[base], random_state=seed)
            pool_tr.append(tr); pool_te.append(te); pool_hard.append(hard)
            b = dict(seed=seed, category=c, matched=matched)
            for name in (["lightgbm", "logreg", "length_only"] if matched else ["lightgbm", "length_only"]):
                m = fit_eval(name, feat, y, tr, {"id_test": te, "heldout_templates": hard}, seed, rows, dict(b, exp="E1E3"))
                if matched and name == "lightgbm": models[c] = m
            if matched:
                splits[c] = (tr, te, base)
                tr2 = np.concatenate([tr, aug])
                for name in ["lightgbm", "logreg"]:
                    fit_eval(name, feat, y, tr2, {"id_test": te, "heldout_templates": hard}, seed, rows, dict(b, exp="E4"))
        if matched:
            tr = np.concatenate(pool_tr); te = np.concatenate(pool_te); hard = np.concatenate(pool_hard)
            b = dict(seed=seed, category="pooled", matched=True)
            m = fit_eval("lightgbm", feat, y, tr, {"id_test": te, "heldout_templates": hard}, seed, rows, dict(b, exp="E1E3"))
            if seed == 0:
                np.save(f"{OUT}/E6_feature_importance_seed0.npy", m.feature_importances_.reshape(97, 97))
    # E2 cross-category (matched, LightGBM)
    for cx in CATS:
        for cy in CATS:
            tr, te, base = splits[cy]
            idx = te if cx == cy else base
            m = models[cx]; p = m.predict(feat.get("lightgbm", idx)); pr = m.predict_proba(feat.get("lightgbm", idx))[:, 1]
            rows.append(dict(seed=seed, exp="E2", category=cx, matched=True, model="lightgbm", test=cy, n_train=len(splits[cx][0]),
                             **metrics(y[idx], p, pr)))
    # E7 template-pair generalization
    rs = np.random.default_rng(seed)
    pick = lambda idx: idx[match_mask(df.length.values[idx] // 1, y[idx], rs)]
    for c in CATS:
        ic = (df.category == c).values; tm = df[ic].groupby("template").label.first()
        for b in [t for t, l in tm.items() if l == 0]:
            for m in [t for t, l in tm.items() if l == 1]:
                held = df.template.isin([b, m]).values
                te = pick(np.where(ic & held)[0]); tr = pick(np.where(ic & ~held)[0])
                if len(te) < 40 or len(set(y[te])) < 2: continue
                for name in ["lightgbm", "length_only"]:
                    fit_eval(name, feat, y, tr, {"pair": te}, seed, rows, dict(seed=seed, category=c, matched=True, exp="E7", benign_template=b, malicious_template=m))
    os.makedirs(OUT, exist_ok=True)
    pd.DataFrame(rows).to_csv(f"{OUT}/raw_seed{seed}.csv", index=False)
    print(f"seed {seed}: {len(rows)} result rows in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--seed", type=int, default=0); a = ap.parse_args(); run(a.seed)
