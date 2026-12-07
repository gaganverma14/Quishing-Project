# demo_app Folder Guide

**What each file does and why it is in the project**

Folder: `quishing-project-v2/demo_app/`

2 files: `app.py` and `templates/index.html`

*Part 3 of the folder-by-folder guide (part 1: data_generation, part 2: models, next: docs)*

---

## 1. What this folder does

The demo_app folder is a **small website that runs on your own computer**. It lets you generate a benign or malicious QR code and see what the model says about it, and upload a QR image to have it checked. It makes the project visible: instead of only tables, you can show real codes and the model's answers.

| File | Its job in one line | Think of it as |
|---|---|---|
| `app.py` | The server: trains the models when it starts and answers the page's requests. | The brain |
| `templates/index.html` | The page you see in the browser: menus, buttons and result boxes. | The face |

The page file sits in a folder called `templates` because the Flask library looks for pages in a folder with that name.

![Layout of the demo page: Panel 1 generates a QR code, Panel 2 classifies an uploaded image](images/demo_page_layout.png)

*Figure 1. Layout of the demo page: Panel 1 generates a QR code, Panel 2 classifies an uploaded image.*

### How the two files work together

```text
Browser shows index.html
    | you click a button
    v
request to app.py: /generate or /classify
    |
    +--> payload_generators.py writes a payload (generate)
    +--> qr_generator.py draws the QR code
    +--> LightGBM model gives the malicious score
    |
    v
app.py sends back the answer (JSON)
    |
    v
index.html shows the picture, label, verdict and score
```

> **Remember**
>
> The demo does not train anything new. At start-up it trains four small models from the seed 0 dataset made by data_generation, so the dataset files must exist before you start it.

---

## 2. app.py

**What it is.** The web server of the demo, written with the Flask library. It has about 85 lines.

### What happens when you start it

1. It adds the `data_generation` folder to Python's search path, so it can use `payload_generators.py` and `qr_generator.py`.
2. `load_models()` reads the seed 0 dataset and trains one LightGBM model for each of the four types. It uses the **base** and **aug** templates only, and only the length-matched rows. The held-out **test** templates are never used.
3. It prints `models ready` and starts the server on port 5000.
4. It waits for requests from the page.

Training takes about 10 seconds, which is why the page is not available straight away.

### The three addresses it answers

| Address | What it does | Returns |
|---|---|---|
| `/` | Shows the page `index.html`. | The web page. |
| `/generate` (inputs: category, label, group) | Picks a template at random from those that match your choices, writes a payload, draws a scannable QR code and asks the model for a score. | The QR picture, template name, group, true label, model verdict, malicious score, whether the model was right, and whether the template was used in training. |
| `/classify` (an uploaded image) | Decodes the QR code, reads the payload type from the start of the text, draws the code again as the 97 x 97 grid, and asks the matching model for a score. | The type, the decoded text, the verdict, the score and a picture of the grid. |

### Error messages the page can show

| Message | Cause |
|---|---|
| No file uploaded | Check pressed without choosing an image. |
| Could not decode a QR code from this image | The picture is blurry, low contrast or has no QR code. |
| Unsupported payload type | The code is not Wi-Fi, UPI, vCard or calendar, for example a web link. |
| Payload too long for the 97x97 canvas | The text needs a bigger QR code than the experiments use. |
| category must be ... / group must be ... | A wrong value was sent to `/generate`. |

### Key parts

| Part | What it does |
|---|---|
| `detect_category()` | Reads the start of the decoded text (`WIFI:`, `upi://`, `BEGIN:VCARD`, `BEGIN:VEVENT`) to find the type. |
| `load_models()` | Trains the four models at start-up. |
| `png_b64()` | Turns a picture into text so it can be sent to the page. |
| `generate()` | Handles `/generate`. |
| `classify()` | Handles `/classify`. |
| `MODELS` | A dictionary holding the four trained models. |

### Why it is in the project

It lets anyone, including a teacher with no technical background, see the idea working: a malicious code, a benign code, and the model's verdict. Choosing the group **test** shows the generalization problem the study measures, because the model has never seen those templates.

### Design choices to remember

- **Decode, then classify.** An uploaded picture is decoded first. The experiments classify the QR grid itself; reading a photographed code and finding its type from the picture alone are not part of this study.
- **Honest training data.** The test templates are never used in the demo's training, so wrong answers on them are expected and meaningful.
- **Cut-off 0.5.** A malicious score of 0.5 or more is shown as MALICIOUS.

> **Good to know**
>
> The server listens on all network addresses (`host="0.0.0.0"`). While it runs, other devices on your network can open it. Stop it with Ctrl+C when you finish.

---

## 3. templates/index.html

**What it is.** The single web page of the demo. The style (CSS) and the behaviour (JavaScript) are inside the same file, and it needs no internet connection.

### What is on the page

| Part | What you see | What it does |
|---|---|---|
| Heading and safety note | Title and a line saying all codes are synthetic and harmless. | Reminds users not to print and post the codes. |
| Card 1: Generate a QR code | Menus for type, label (malicious, benign, random) and group (any, base, aug, test), and a **Generate QR** button. | Calls `/generate`, then shows the QR picture and its details. |
| Card 2: Classify an uploaded image | A file chooser and a **Check this QR code** button. | Sends the image to `/classify` and shows type, verdict and score. |

### The three small JavaScript functions

| Function | What it does |
|---|---|
| `gen()` | Reads the three menus, asks `/generate`, fills the picture and the fields, or shows an error. |
| `classify()` | Sends the chosen file to `/classify` and fills the result box, or shows an error. |
| `tag()` | Colours a label green for BENIGN and red for MALICIOUS. |

### What each result field means

| Field on the page | Meaning |
|---|---|
| True label | Whether the template that made the code is benign or malicious. |
| Model verdict | What the model says, followed by (correct) or (wrong). |
| Malicious score | The model's confidence that the code is malicious. |
| Seen in training | Yes for base and aug templates; no for held-out test templates. |
| Payload text | The text stored inside the QR code. |

### Why it is in the project

It is the only part users touch. Without it the project is a set of scripts; with it, the work can be shown live in a few clicks.

---

## 4. Running and using the demo

```bash
cd demo_app
python3 app.py
# wait for: models ready
# then open: http://localhost:5000
# stop with Ctrl+C
```

### A five-step demonstration

1. Choose Wi-Fi, malicious, group **base** and click Generate QR several times: the model usually says MALICIOUS.
2. Choose Wi-Fi, benign, group **base**: it says BENIGN.
3. Choose group **test**, and generate benign and malicious codes: the model is often wrong. Say: "These are attack styles it never saw."
4. Right-click a generated picture, save it, and upload it in Card 2: you get the same verdict.
5. Try a QR code from `outputs/sample_qr_images/` in Card 2.

### If something goes wrong

| Problem | What to do |
|---|---|
| `FileNotFoundError ... ds_seed0_meta.csv` | Build the dataset first: `bash run_all.sh`, or `python3 build_dataset.py --seed 0 --n 300` inside `data_generation`. |
| `Unable to find zbar shared library` | Install zbar: Linux `sudo apt-get install libzbar0`, macOS `brew install zbar`. |
| `Address already in use` | Another program uses port 5000. Close it, or change `port=5000` at the end of `app.py` and open that port. |
| Page opens but Generate shows an error | Read the message under the button; see the error table in section 2. |

## Quick questions

| Question | Answer |
|---|---|
| Is the demo the same as the experiments? | It uses the same templates, the same QR drawing and the same kind of model. The experiments are the five-seed results; the demo is a live illustration. |
| Why does it sometimes get a base code wrong? | No model is perfect: the reported base accuracy is 0.86 to 1.00 depending on the type, and the demo also trains on the hard aug templates. |
| Why is it often wrong on test codes? | The model never saw those templates, and the study shows accuracy on unseen styles is about 0.5 or lower. |
| Can it check any QR code? | Only Wi-Fi, UPI, vCard and calendar codes. A QR code with a web link is not supported. |
