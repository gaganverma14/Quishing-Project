"""aggregate.py: merge raw_seed*.csv into mean +/- std tables, figures and summary.json."""
import glob, json, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
OUT = "../outputs/results"; CATS = ["wifi", "upi", "vcard", "calendar"]
raw = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f"{OUT}/raw_seed*.csv"))]); raw.to_csv(f"{OUT}/raw_all_seeds.csv", index=False)
S = raw.seed.nunique(); MET = ["acc", "precision", "tpr", "tnr", "f1", "auc"]
def agg(d, by):
    g = d.groupby(by)[MET + ["n"]].agg(["mean", "std"]); return g
def pm(m, s): return f"{m:.3f} ± {s:.3f}"
summary = {"seeds": int(S)}

def table(d, by, cols=("acc", "tpr", "tnr", "f1")):
    g = d.groupby(by)[list(cols)].agg(["mean", "std"]); out = g.copy(); out.columns = [f"{a}_{b}" for a, b in out.columns]
    fmt = g.index.to_frame(index=False).copy()
    for c in cols: fmt[c] = [pm(a, b) for a, b in zip(g[(c, "mean")], g[(c, "std")])]
    return out.reset_index(), fmt

# T1 detection (matched, id_test)
d = raw[(raw.exp == "E1E3") & raw.matched & (raw.test == "id_test")]
t1, t1f = table(d, ["category", "model"], ("acc", "precision", "tpr", "tnr", "f1", "auc"))
t1.to_csv(f"{OUT}/T1_detection_numeric.csv", index=False); t1f.to_csv(f"{OUT}/T1_detection.csv", index=False)
# T2 length control
d = raw[(raw.exp == "E1E3") & (raw.test == "id_test") & raw.model.isin(["lightgbm", "length_only"])]
t2, t2f = table(d, ["category", "model", "matched"], ("acc",)); t2.to_csv(f"{OUT}/T2_length_control_numeric.csv", index=False); t2f.to_csv(f"{OUT}/T2_length_control.csv", index=False)
# T3 cross category
d = raw[raw.exp == "E2"]; m = d.pivot_table(index="category", columns="test", values="acc", aggfunc="mean").loc[CATS, CATS]
sd = d.pivot_table(index="category", columns="test", values="acc", aggfunc="std").loc[CATS, CATS]
m.to_csv(f"{OUT}/T3_cross_category_mean.csv"); sd.to_csv(f"{OUT}/T3_cross_category_std.csv")
fig, ax = plt.subplots(figsize=(4.6, 3.9)); im = ax.imshow(m.values, cmap="RdYlGn", vmin=0.3, vmax=1)
ax.set_xticks(range(4)); ax.set_xticklabels(CATS, rotation=30); ax.set_yticks(range(4)); ax.set_yticklabels(CATS)
ax.set_xlabel("tested on"); ax.set_ylabel("trained on"); ax.set_title(f"Cross-category accuracy (mean of {S} seeds)", fontsize=9)
for i in range(4):
    for j in range(4): ax.text(j, i, f"{m.values[i, j]:.2f}", ha="center", va="center", fontsize=8)
fig.colorbar(im, ax=ax); fig.tight_layout(); fig.savefig(f"{OUT}/fig_cross_category.png", dpi=200); plt.close(fig)
# T4 generalization
d = raw[(raw.exp == "E1E3") & raw.matched & (raw.test == "heldout_templates")]
t4, t4f = table(d, ["category", "model"], ("acc", "tpr", "tnr", "f1")); t4.to_csv(f"{OUT}/T4_generalization_numeric.csv", index=False); t4f.to_csv(f"{OUT}/T4_generalization.csv", index=False)
# T5 mitigation
a = raw[(raw.exp == "E1E3") & raw.matched & raw.model.isin(["lightgbm", "logreg"])].assign(train="base only")
b = raw[raw.exp == "E4"].assign(train="base + aug")
d = pd.concat([a, b]); t5, t5f = table(d, ["category", "model", "test", "train"], ("acc", "tpr", "tnr"))
t5.to_csv(f"{OUT}/T5_mitigation_numeric.csv", index=False); t5f.to_csv(f"{OUT}/T5_mitigation.csv", index=False)
# figure: id vs heldout vs aug for lightgbm
fig, ax = plt.subplots(figsize=(5.4, 3.3)); cats = CATS + ["pooled"]; w = 0.26; x = np.arange(len(cats))
def val(cat, test, train, model="lightgbm"):
    q = t5[(t5.category == cat) & (t5.model == model) & (t5.test == test) & (t5.train == train)]
    return (q.acc_mean.iloc[0], q.acc_std.iloc[0]) if len(q) else (np.nan, 0)
series = [("in-distribution test", "id_test", "base only", "#4A86C5"), ("held-out templates, base only", "heldout_templates", "base only", "#C0504D"),
          ("held-out templates, base + aug", "heldout_templates", "base + aug", "#4E9A55")]
for k, (lab, te, tr, col) in enumerate(series):
    vals = [val(c, te, tr) for c in cats]; ax.bar(x + (k - 1) * w, [v[0] for v in vals], w, yerr=[v[1] for v in vals], label=lab, color=col, capsize=2)
ax.axhline(0.5, color="gray", ls="--", lw=0.8); ax.set_xticks(x); ax.set_xticklabels(cats); ax.set_ylabel("accuracy (LightGBM)"); ax.set_ylim(0, 1.05)
ax.legend(fontsize=6.5, loc="lower left"); ax.set_title(f"Detection vs generalization (mean ± std, {S} seeds)", fontsize=9)
fig.tight_layout(); fig.savefig(f"{OUT}/fig_generalization.png", dpi=200); plt.close(fig)
# feature importance
imp = np.load(f"{OUT}/E6_feature_importance_seed0.npy"); fig, ax = plt.subplots(figsize=(3.6, 3.4))
im = ax.imshow(imp, cmap="hot"); ax.axis("off"); ax.set_title("Pixel importance, pooled LightGBM (seed 0)", fontsize=8); fig.colorbar(im, fraction=0.046)
fig.tight_layout(); fig.savefig(f"{OUT}/fig_feature_importance.png", dpi=200); plt.close(fig)
# summary json for docs
def g(df, **kw):
    q = df
    for k, v in kw.items(): q = q[q[k] == v]
    return q
for c in cats:
    summary[c] = dict(
        id_acc=val(c, "id_test", "base only"), held_acc=val(c, "heldout_templates", "base only"), aug_held_acc=val(c, "heldout_templates", "base + aug"),
        aug_id_acc=val(c, "id_test", "base + aug"))
open(f"{OUT}/summary.json", "w").write(json.dumps(summary, indent=1, default=float))

# T6 template-pair generalization (E7): mean over folds inside a seed, then mean +/- std over seeds
e7 = raw[raw.exp == "E7"]
per_seed = e7.groupby(["category", "model", "seed"]).agg(acc=("acc", "mean"), tpr=("tpr", "mean"), tnr=("tnr", "mean"),
                                                        folds=("acc", "size"), share_below_60=("acc", lambda a: float((a < 0.6).mean()))).reset_index()
t6 = per_seed.groupby(["category", "model"]).agg(acc_mean=("acc", "mean"), acc_std=("acc", "std"), tpr_mean=("tpr", "mean"), tpr_std=("tpr", "std"),
                                                 tnr_mean=("tnr", "mean"), tnr_std=("tnr", "std"), folds_mean=("folds", "mean"),
                                                 share_below_60_mean=("share_below_60", "mean")).reset_index()
t6.to_csv(f"{OUT}/T6_template_pairs_numeric.csv", index=False)
fig, axes = plt.subplots(2, 2, figsize=(7.4, 6.2))
for ax, c in zip(axes.ravel(), CATS):
    q = e7[(e7.category == c) & (e7.model == "lightgbm")].pivot_table(index="benign_template", columns="malicious_template", values="acc", aggfunc="mean")
    im = ax.imshow(q.values, cmap="RdYlGn", vmin=0.2, vmax=1.0)
    ax.set_xticks(range(q.shape[1])); ax.set_xticklabels(q.columns, rotation=40, ha="right", fontsize=6)
    ax.set_yticks(range(q.shape[0])); ax.set_yticklabels(q.index, fontsize=6); ax.set_title(c, fontsize=9)
    for i in range(q.shape[0]):
        for j in range(q.shape[1]):
            if not np.isnan(q.values[i, j]): ax.text(j, i, f"{q.values[i, j]:.2f}", ha="center", va="center", fontsize=6)
fig.suptitle(f"E7: accuracy when a benign and a malicious template are both unseen (LightGBM, mean of {S} seeds)", fontsize=9)
fig.supxlabel("held-out malicious template", fontsize=8); fig.supylabel("held-out benign template", fontsize=8)
fig.tight_layout(); fig.savefig(f"{OUT}/fig_template_pairs.png", dpi=200); plt.close(fig)
for c in CATS + ["pooled"]:
    pass
summary["e7"] = {c: [float(t6[(t6.category == c) & (t6.model == "lightgbm")].acc_mean.iloc[0]), float(t6[(t6.category == c) & (t6.model == "lightgbm")].acc_std.iloc[0])] for c in CATS}
open(f"{OUT}/summary.json", "w").write(json.dumps(summary, indent=1, default=float))
print(t6.round(3).to_string())

print(t1f.to_string()); print(); print(t2f.to_string()); print(); print(m.round(3).to_string()); print(); print(t4f.to_string()); print(); print(t5f.to_string())
