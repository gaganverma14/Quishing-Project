"""
app.py  (v2) - research demo, NOT a production scanner.

Two features:
  /generate  builds a benign or malicious QR code from one of the project's templates, shows the scannable
             image, the payload text, the true label, the template group, and what the model says.
  /classify  reads an uploaded QR image and classifies it (decode-then-classify, see below).

HOW IT WORKS (state this honestly in the paper): the uploaded image is first
DECODED with pyzbar, the payload type is read from the decoded text prefix,
the payload is re-rendered with the same padded 97x97 renderer used in the
experiments, and the category-specific LightGBM model classifies the matrix.
So this demo is decode-then-classify. The experiments evaluate the classifier
on matrices rendered from payloads (pre-scan feasibility); extracting the
module grid from a photographed image and predicting the payload type from
pixels are NOT implemented.

The models are trained at start-up on seed 0 data: base templates plus the
'aug' templates (never the held-out 'test' templates).

Run: python3 app.py   then open http://localhost:5000
"""
import io, os, sys, base64, random
import numpy as np, pandas as pd, lightgbm as lgb
from flask import Flask, request, render_template, jsonify
from PIL import Image
from pyzbar.pyzbar import decode as zdecode

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "data_generation"))
import payload_generators as pg
from qr_generator import payload_to_pixel_matrix, matrix_to_pil_image, payload_to_scannable_image

app = Flask(__name__)
MODELS = {}
CATS = ["wifi", "upi", "vcard", "calendar"]


def detect_category(p):
    u = p.upper()
    if u.startswith("WIFI:"): return "wifi"
    if p.startswith("upi://"): return "upi"
    if u.startswith("BEGIN:VCARD"): return "vcard"
    if u.startswith("BEGIN:VEVENT") or u.startswith("BEGIN:VCALENDAR"): return "calendar"
    return "unknown"


def load_models(seed=0):
    d = os.path.join(HERE, "..", "outputs", "data")
    df = pd.read_csv(f"{d}/ds_seed{seed}_meta.csv"); X = np.load(f"{d}/ds_seed{seed}.npz")["X"]
    for c in CATS:
        m = ((df.category == c) & df.group.isin(["base", "aug"]) & df.matched).values
        clf = lgb.LGBMClassifier(n_estimators=150, max_depth=6, learning_rate=0.1, random_state=seed, n_jobs=4, verbosity=-1)
        clf.fit(X[m].astype(np.float32), df.label.values[m]); MODELS[c] = clf
    print("models ready:", list(MODELS))


@app.route("/")
def index(): return render_template("index.html")


def png_b64(img):
    buf = io.BytesIO(); img.save(buf, format="PNG"); return base64.b64encode(buf.getvalue()).decode()


@app.route("/generate")
def generate():
    cat = request.args.get("category", "wifi"); kind = request.args.get("label", "malicious")
    if cat not in CATS or kind not in ("benign", "malicious", "random"):
        return jsonify({"error": "category must be wifi/upi/vcard/calendar and label benign/malicious/random"}), 400
    grp = request.args.get("group", "any")
    if grp not in ("any", "base", "aug", "test"):
        return jsonify({"error": "group must be any/base/aug/test"}), 400
    pool = [t for t in pg.TEMPLATES[cat] if (kind == "random" or t[1] == (1 if kind == "malicious" else 0)) and (grp == "any" or t[2] == grp)]
    name, label, group, fn = random.choice(pool)
    pg.seed(random.randrange(10 ** 9)); payload = fn()
    proba = float(MODELS[cat].predict_proba(payload_to_pixel_matrix(payload).reshape(1, -1))[0, 1])
    verdict = "MALICIOUS" if proba >= 0.5 else "BENIGN"
    truth = "MALICIOUS" if label else "BENIGN"
    return jsonify({"category": cat, "template": name, "group": group, "true_label": truth, "payload": payload,
                    "qr_png_base64": png_b64(payload_to_scannable_image(payload)), "verdict": verdict,
                    "malicious_probability": round(proba, 4), "model_correct": verdict == truth,
                    "seen_in_training": group in ("base", "aug")})


@app.route("/classify", methods=["POST"])
def classify():
    if "qr_image" not in request.files: return jsonify({"error": "No file uploaded"}), 400
    img = Image.open(request.files["qr_image"].stream).convert("L")
    dec = zdecode(img)
    if not dec: return jsonify({"error": "Could not decode a QR code from this image."}), 400
    payload = dec[0].data.decode("utf-8", errors="replace"); cat = detect_category(payload)
    if cat == "unknown":
        return jsonify({"error": f"Unsupported payload type (supported: wifi, upi, vcard, calendar). Decoded: {payload[:100]}"}), 400
    try: mat = payload_to_pixel_matrix(payload)
    except ValueError: return jsonify({"error": "Payload too long for the 97x97 canvas used in the experiments."}), 400
    proba = float(MODELS[cat].predict_proba(mat.reshape(1, -1))[0, 1])
    buf = io.BytesIO(); matrix_to_pil_image(mat, 3).save(buf, format="PNG")
    return jsonify({"category": cat, "decoded_payload": payload, "verdict": "MALICIOUS" if proba >= 0.5 else "BENIGN",
                    "malicious_probability": round(proba, 4), "rendered_qr_base64": base64.b64encode(buf.getvalue()).decode(),
                    "note": "Research demo: trained on synthetic constructions; unseen attack constructions may be missed."})


if __name__ == "__main__":
    load_models(); app.run(host="0.0.0.0", port=5000, debug=False)
