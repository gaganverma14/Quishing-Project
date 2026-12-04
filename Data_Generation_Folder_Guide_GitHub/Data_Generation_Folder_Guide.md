**data_generation Folder Guide**

What each file does and why it is in the project

Folder: quishing-project-v2/data_generation/

4 files: payload_generators.py, qr_generator.py, build_dataset.py, export_qr_images.py

Part 1 of the folder-by-folder guide (next: models, demo_app)

# 1. What this folder does

The data_generation folder **makes the data**. It writes the text of safe and harmful QR payloads, draws them as QR codes, collects them into a dataset, and saves pictures you can scan. Nothing in the project can run without it, because the models, the experiments and the demo all start from the codes made here.

| **File**              | **Its job in one line**                                     | **Reads**           | **Makes**                                  |
|-----------------------|-------------------------------------------------------------|---------------------|--------------------------------------------|
| payload_generators.py | Writes the text that goes inside the QR codes (32 recipes). | nothing             | payload text                               |
| qr_generator.py       | Draws a payload as a QR code.                               | payload text        | a scannable picture and a 97 x 97 grid     |
| build_dataset.py      | Builds the full dataset for one seed.                       | the two files above | ds_seedN.npz and ds_seedN_meta.csv         |
| export_qr_images.py   | Saves QR pictures you can look at and scan.                 | ds_seed0_meta.csv   | PNG files, overview pictures and index.csv |

### How the four files work together

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p>payload_generators.py writes the payload text</p>
<p>|</p>
<p>v</p>
<p>qr_generator.py draws each payload as a QR code</p>
<p>|</p>
<p>+-----+------------------+</p>
<p>| |</p>
<p>v v</p>
<p>build_dataset.py export_qr_images.py</p>
<p>makes the dataset saves QR pictures</p>
<p>(used by experiments (used by you and</p>
<p>and the demo) the demo)</p></td>
</tr>
</tbody>
</table>

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p><strong>Remember</strong></p>
<p>Only two files do the real work: payload_generators.py creates the content and qr_generator.py turns it into a QR code. The other two just use them: one to build the dataset, one to save pictures.</p></td>
</tr>
</tbody>
</table>

# 2. payload_generators.py

**What it is.** The recipe book. It holds 32 small functions called templates, 8 for each of the four types (Wi-Fi, UPI payment, vCard, calendar). Each template writes one payload as text. Because names, numbers and words change every time, one template can write thousands of different payloads.

### What it does

- Defines the benign and malicious templates for every type. Malicious means built like a known attack, for example an open Wi-Fi network with a free-sounding name.

- Sorts the templates into three groups: **base** (training and normal testing), **aug** (hard extra examples) and **test** (hard examples never used in training).

- Keeps all random choices behind one switch, seed(), so the same seed always writes the same payloads.

### Why it is in the project

The study needs many labelled examples of attacks, and no public dataset covers these four types. This file creates them in a controlled way, so we know exactly what counts as malicious and can hold back whole attack styles to test generalization.

### Two examples of what it writes

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p>Malicious Wi-Fi (template lure_open):</p>
<p>WIFI:T:nopass;S:Free_Airport_WiFi;P:;H:false;;</p>
<p>Malicious UPI payment (template mismatch_lure):</p>
<p>upi://pay?pa=k7x2m9q@ybl&amp;pn=Nimbus%20Retail&amp;am=1114.62&amp;cu=INR&amp;tn=Cashback%20claim%2047</p></td>
</tr>
</tbody>
</table>

### Key parts

| **Part**                                                  | **What it does**                                                                                                         |
|-----------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------|
| TEMPLATES                                                 | The registry of all 32 templates: type, name, label (benign or malicious) and group. Other files read this.              |
| seed(s)                                                   | Fixes the random choices.                                                                                                |
| wifi(), upi(), vcard(), vevent()                          | Build the correctly formatted text for each payload type from the pieces a template supplies.                            |
| Template functions such as wifi_m_lure_open()             | One recipe each. Names show the type, the label (b = benign, m = malicious) and sometimes the group (a = aug, b = test). |
| Helpers such as typo(), susp_domain(), lookalike_domain() | Make misspelled names, random suspicious web domains and look-alike domains used inside the malicious templates.         |

**Used by:** build_dataset.py (to write payloads), export_qr_images.py (to know the template groups) and the demo app (to generate new codes).

**Try it:** python3 payload_generators.py prints one example of every template.

# 3. qr_generator.py

**What it is.** The QR drawing tool. It takes a payload text and draws it as a QR code, in two forms that contain exactly the same dots.

<img src="/mnt/data/Data_Generation_Folder_Guide_MD/media/media/image1.png" style="width:5in;height:2.70833in" />

*Figure 1. The same payload drawn as a scannable picture and as the grid the model reads.

![Figure 1: Scannable QR picture and 97 x 97 grid](media/media/image1.png)*

### What it does

- **\`payload_to_pixel_matrix()\`** returns a 97 x 97 grid of 0s and 1s (dark dot = 1). A smaller QR code is placed in the top-left corner and the rest is filled with 0. This grid, 9,409 numbers, is what the model reads.

- **\`payload_to_scannable_image()\`** returns a normal black-and-white picture (8 pixels per dot, white border) that a phone camera or the demo can scan.

- **\`matrix_to_pil_image()\`** shows the grid as a picture, for looking at what the model sees.

- Uses the smallest QR size that fits the text and error correction level L, for both forms.

### Why it is in the project

The model needs the QR code as numbers, and people need it as a picture. Having one file produce both guarantees that the picture you scan is exactly the code the model was trained on.

### Design choices to remember

- **Padding, not resizing.** A small code is never stretched, so a given position in the grid always means the same thing for every code.

- **97 x 97.** This is QR version 20, large enough for every payload in the project. A longer payload would stop with an error instead of being cut.

### Key parts

| **Part**                     | **What it does**                                                |
|------------------------------|-----------------------------------------------------------------|
| MAX_CANVAS = 97              | The size of the grid.                                           |
| \_make()                     | Creates the QR code with the library qrcode; both forms use it. |
| payload_to_pixel_matrix()    | Form 2: the grid for the model.                                 |
| payload_to_scannable_image() | Form 1: the picture to scan.                                    |
| matrix_to_pil_image()        | Turns a grid into a viewable picture.                           |

**Used by:** build_dataset.py, export_qr_images.py, the experiments and the demo app.

**Try it:** python3 qr_generator.py runs a self-test: it draws a code, decodes it again and checks that the text matches.

# 4. build_dataset.py

**What it is.** The dataset builder. For one seed it makes every QR code the experiments need and saves them in two files.

### What it does, step by step

1.  Asks payload_generators.py for 300 payloads from each of the 32 templates, and rejects any text it has already produced, so every code is unique (9,600 per seed).

2.  Draws each payload with qr_generator.py as a 97 x 97 grid.

3.  **Length matching.** A longer payload makes a bigger QR code, so a model could cheat by looking at size. match_mask() keeps benign and malicious payloads in equal numbers for every length range, inside each type and group. About 5,400 of the 9,600 codes remain for the main experiments; they are marked matched = True.

4.  Saves two files per seed.

### Why it is in the project

It is the single place where the data is created, so every experiment uses the same clean, unique, length-matched codes. Running it again with another seed gives a fresh dataset, which is how the five random runs are made.

### What it saves (in \`outputs/data/\`)

| **File**          | **Holds**                                                                                                                                              |
|-------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------|
| ds_seedN.npz      | All 9,600 QR grids as numbers, one row per code.                                                                                                       |
| ds_seedN_meta.csv | One row per code with these columns: category, template, label (0 benign, 1 malicious), group, payload (the text), length, grid (QR size) and matched. |

### Key parts

| **Part**                | **What it does**                                                                       |
|-------------------------|----------------------------------------------------------------------------------------|
| build(seed, n, out_dir) | Does steps 1 to 4 for one seed.                                                        |
| match_mask()            | Chooses which codes to keep so the length histograms of the two classes are identical. |
| BIN = 8                 | The length range (8 characters) used for matching.                                     |

**Run it:** cd data_generation then python3 build_dataset.py --seed 0 --n 300. It prints the number of rows, unique payloads, codes kept after matching, and a table by type, group and label.

**Used by:** run_experiments.py (it loads the dataset), aggregate.py and the demo app (it trains from seed 0). match_mask() is also reused for the template-pair test (E7).

# 5. export_qr_images.py

**What it is.** The picture exporter. It saves real, scannable QR images taken from the dataset, so you can see the benign and malicious codes the experiments use.

### What it does

- Reads ds_seed0_meta.csv and takes 3 example payloads from each of the 32 templates.

- Saves each as a PNG named by group, label and template, for example base_malicious_lure_open_1.png.

- Makes one overview picture per type showing all 8 templates, with benign titles in green and malicious titles in red.

- Writes index.csv, which lists the payload text of every picture.

### Why it is in the project

Without it the codes exist only as numbers inside the computer. This file lets you look at them, scan them with a phone, show them to others and use them to test the demo app. It does not change any result.

### What it saves (in \`outputs/sample_qr_images/\`)

| **Output**                                                                                        | **Count** |
|---------------------------------------------------------------------------------------------------|-----------|
| Individual QR pictures, in one folder per type                                                    | 96        |
| Overview pictures: overview_wifi.png, overview_upi.png, overview_vcard.png, overview_calendar.png | 4         |
| index.csv (file name, type, template, group, label, payload text)                                 | 1         |

**Run it:** cd data_generation then python3 export_qr_images.py --seed 0 --per_template 3 (the dataset for seed 0 must exist first).

**Used by:** you, for looking at the codes. run_all.sh runs it automatically.

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p><strong>Safety</strong></p>
<p>All payloads are synthetic: made-up web domains, Wi-Fi networks that do not exist and invalid payment handles. Scanning these codes is harmless. Do not print them and place them in public.</p></td>
</tr>
</tbody>
</table>

# 6. Running the whole folder by hand

<table>
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr class="odd">
<td><p>cd data_generation</p>
<p>python3 qr_generator.py # self-test of the QR drawing</p>
<p>python3 payload_generators.py # prints one example of every template</p>
<p>python3 build_dataset.py --seed 0 --n 300 # makes the dataset for seed 0</p>
<p>python3 export_qr_images.py --seed 0 # saves the QR pictures</p></td>
</tr>
</tbody>
</table>

| **After running you will find**                   | **In**                    |
|---------------------------------------------------|---------------------------|
| ds_seed0.npz and ds_seed0_meta.csv                | outputs/data/             |
| 96 QR pictures, 4 overview pictures and index.csv | outputs/sample_qr_images/ |

## Quick questions

| **Question**                                          | **Answer**                                                                                                                                          |
|-------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------|
| Where are the malicious QR codes made?                | The text is written in payload_generators.py, drawn in qr_generator.py, collected in build_dataset.py and saved as pictures by export_qr_images.py. |
| Which file would I edit to add a new attack template? | payload_generators.py: add a function and an entry in TEMPLATES.                                                                                    |
| Why are there two forms of each QR code?              | The model needs numbers; people need a picture. Both come from one function, so they always match.                                                  |
| Why does a seed matter here?                          | It fixes the random choices. Each seed builds a different dataset, which is how five random runs are made.                                          |
