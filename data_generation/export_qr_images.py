"""
export_qr_images.py

Saves real, scannable QR code images for payloads taken from the dataset, so you can SEE and scan
the benign and malicious codes the experiments use.

Output (default ../outputs/sample_qr_images):
  <category>/<group>_<benign|malicious>_<template>_<k>.png   one PNG per example
  overview_<category>.png                                    one picture per category: all 8 templates
  index.csv                                                  file name, category, template, group, label, payload text

Every payload here is synthetic: domains are made-up, network names do not exist, payment handles are
invalid. Scanning a code is safe; do not print them and place them in public.
Usage: python3 export_qr_images.py --seed 0 --per_template 3
"""
import argparse, os, sys
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(__file__))
import payload_generators as pg
from qr_generator import payload_to_scannable_image

NAMES = {"wifi": "Wi-Fi", "upi": "UPI payment", "vcard": "vCard", "calendar": "Calendar"}


def export(seed, per_template, data, out):
    df = pd.read_csv(f"{data}/ds_seed{seed}_meta.csv")
    rows = []
    for cat, templates in pg.TEMPLATES.items():
        os.makedirs(f"{out}/{cat}", exist_ok=True)
        fig, axes = plt.subplots(2, 4, figsize=(10, 5.6))
        for ax, (name, label, group, _) in zip(axes.ravel(), templates):
            sub = df[(df.category == cat) & (df.template == name)].head(per_template)
            kind = "malicious" if label else "benign"
            for k, (_, r) in enumerate(sub.iterrows(), start=1):
                fname = f"{cat}/{group}_{kind}_{name}_{k}.png"
                payload_to_scannable_image(r.payload).save(f"{out}/{fname}")
                rows.append(dict(file=fname, category=cat, template=name, group=group, label=kind, payload=r.payload))
                if k == 1:
                    ax.imshow(payload_to_scannable_image(r.payload))
            ax.set_xticks([]); ax.set_yticks([])
            ax.set_title(f"{name}\n{kind.upper()} ({group})", fontsize=8, color="#B22222" if label else "#2E7D32")
        fig.suptitle(f"{NAMES[cat]} QR codes: one example of each of the 8 templates", fontsize=11)
        fig.tight_layout(); fig.savefig(f"{out}/overview_{cat}.png", dpi=130); plt.close(fig)
    pd.DataFrame(rows).to_csv(f"{out}/index.csv", index=False)
    print(f"saved {len(rows)} QR images and 4 overview pictures to {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--per_template", type=int, default=3)
    ap.add_argument("--data", default="../outputs/data")
    ap.add_argument("--out", default="../outputs/sample_qr_images")
    a = ap.parse_args()
    export(a.seed, a.per_template, a.data, a.out)
