# Non-URL Quishing Detection

Experiment code for a research paper on detecting malicious QR codes whose payload is not a URL: Wi-Fi configuration,
UPI payment, vCard and calendar invites. Two objectives are evaluated separately: **detection** (are seen constructions
separated?) and **generalization** (does the classifier work on constructions it has not seen?).

## Run everything (about 12 minutes, CPU only)
```bash
pip install qrcode lightgbm pyzbar pillow numpy pandas scikit-learn flask matplotlib
bash run_all.sh
```
`pyzbar` needs the system library `libzbar0` (Ubuntu/Debian: `sudo apt-get install libzbar0`; Windows: it is bundled with the pip wheel).
`run_all.sh` builds 5 seeds of data, saves real QR pictures, runs all experiments, aggregates mean ± std, and regenerates
`PAPER_WRITING_GUIDE.md` from the result files.

## See the QR codes
* `outputs/sample_qr_images/overview_<category>.png`: one picture per category showing all 8 templates (benign green, malicious red).
* `outputs/sample_qr_images/<category>/...png`: 96 individual scannable QR images; `index.csv` lists the payload text of each.
* Demo app, panel 1: pick a category and benign/malicious and click **Generate QR**.

## Demo app
```bash
cd demo_app && python3 app.py      # wait about 10 seconds, then open http://localhost:5000
```
Panel 1 generates a QR code and shows the true label and the model verdict. Panel 2 classifies an uploaded QR image
(decode, read payload type from the text, re-render, classify).

## Folders
```
data_generation/  payload_generators.py (32 templates), qr_generator.py (QR drawing), build_dataset.py, export_qr_images.py
models/           run_experiments.py (E1 to E7 for one seed), aggregate.py (tables and figures)
demo_app/         app.py (Flask backend), templates/index.html (page)
docs/             make_guide.py (writes PAPER_WRITING_GUIDE.md from the results)
outputs/          data/ (datasets per seed), results/ (tables, figures), sample_qr_images/
```
See `PAPER_WRITING_GUIDE.md` for definitions, parameters, results and limits, and the explanation document for a plain-language tour.
