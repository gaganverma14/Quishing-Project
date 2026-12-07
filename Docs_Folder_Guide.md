# docs Folder Guide

**What the file does and why it is in the project**

Folder: `quishing-project-v2/docs/`

1 file: `make_guide.py`

*Part 4 of the folder-by-folder guide (part 1: data_generation, part 2: models, part 3: demo_app)*

---

## 1. What this folder does

The docs folder holds **one script, `make_guide.py`**, which writes the project guide `PAPER_WRITING_GUIDE.md` from the result files. The guide is the document you use when you write the research paper: it has the definitions, the settings, the result tables and the scope statements.

| File | Its job in one line | Reads | Makes |
|---|---|---|---|
| `make_guide.py` | Writes the guide, with every number taken from the results, and refuses to write it if the results no longer support its text. | `outputs/results/` tables and `summary.json`, the template list in `payload_generators.py`, `ds_seed0_meta.csv` | `PAPER_WRITING_GUIDE.md` in the project folder |

### Where it fits

```text
outputs/results/ (T1 to T6, summary.json)
payload_generators.py (the 32 templates)
ds_seed0_meta.csv (rows kept after length matching)
          |
          v
docs/make_guide.py
          |
          v
PAPER_WRITING_GUIDE.md  ->  research paper tables and text
```

> **Remember**
>
> Run it from the **project folder**, not from inside docs: `python3 docs/make_guide.py`. It finds the results through relative paths such as `outputs/results`.

---

## 2. make_guide.py

**What it is.** The guide writer. It has about 90 lines and it is the last step of `run_all.sh`.

### What it does, step by step

1. Loads the result tables (T1 to T6), `summary.json`, the template list and `ds_seed0_meta.csv`.
2. Defines small helper functions that pick a number from a table and write it as mean ± std.
3. Runs the **consistency checks** (next table). If one fails, it stops with a message.
4. Writes the guide section by section, inserting the numbers.
5. Saves `PAPER_WRITING_GUIDE.md` and prints `guide written`.

### The consistency checks

The guide contains sentences such as "generalization fails on unseen styles". Each such sentence is protected by a check on the numbers. If a new run changes the numbers so a sentence is no longer true, the script stops instead of writing a wrong guide.

| The check | The sentence it protects |
|---|---|
| Seen-style accuracy is at least 0.85 for every type | Seen attack styles are detected well. |
| Unseen-style accuracy is at least 0.30 below seen-style accuracy | Generalization fails on unseen styles. |
| Wi-Fi below 0.2 and UPI below 0.4 on unseen styles | Wi-Fi and UPI fall well below guessing. |
| Extra training raises Wi-Fi, UPI and calendar | Extra hard examples help in three types. |
| vCard gains less than 0.05 from extra training | They do not help vCard. |
| Even with extra training, unseen accuracy stays at least 0.20 below seen accuracy | Extra training is a partial help, not a fix. |
| Template-pair accuracy below 0.55 for Wi-Fi, UPI and vCard, between 0.6 and 0.8 for calendar, and at least 0.15 below seen accuracy | The second generalization test agrees with the first. |
| Every cross-type accuracy is below 0.6 | A model for one type does not work on another. |

### What the guide contains

| Section | Purpose |
|---|---|
| 1. What the research paper claims | The contribution and the findings in one place. |
| 2. Definitions | Malicious by construction, the template groups, the attack constructions. |
| 3. Parameters | Every setting for the Experimental Setup section. |
| 4. Measurement plan | Each experiment, its question and its result file. |
| 5. Results | The tables with real numbers, the interpretation and the figures. |
| 6. How the three documents line up | Review paper, project and research paper side by side. |
| 7. Scope of the study | What the study covers and what it does not claim. |
| 8. Reproduce | The commands to rebuild everything. |
| 9. Checklist before submitting | Final steps. |

### Why it is in the project

Three documents must always tell the same story: the project, the review paper and the research paper. If the numbers were typed by hand, they would drift apart after any re-run. Here every number comes from the result files, and a wrong sentence cannot be written.

### Key parts

| Part | What it does |
|---|---|
| `pm()`, `g1()`, `g2()`, `g5()`, `g6()`, `f5()` | Read a value from a table and format it. |
| The check lines (`assert ...`) | The consistency checks above. |
| `A()` and the list `L` | Collect the guide text line by line. |
| The last line | Writes `PAPER_WRITING_GUIDE.md`. |

> **Important**
>
> Do not edit `PAPER_WRITING_GUIDE.md` by hand. The next run of `make_guide.py` overwrites it. To change a sentence, edit the text inside `make_guide.py` and run it again.

### If a check fails

1. Read the message, for example `generalization story changed`.
2. Look at the table that the check reads (for example `T4_generalization_numeric.csv`).
3. If the results really changed, rewrite the affected sentence in `make_guide.py` and adjust the check, and update the review paper and research paper in the same way.
4. If the results look wrong, re-run `bash run_all.sh` and investigate before changing any text.

### Run it

```bash
cd quishing-project-v2
python3 docs/make_guide.py
# prints: guide written: 74 blocks
```

**Used by:** `run_all.sh` (last step) and you, when you copy tables and numbers into the research paper.

---

## 3. Quick questions

| Question | Answer |
|---|---|
| Why is there a script instead of a normal document? | A script keeps every number tied to the results. A typed document could contradict the data. |
| Where do I edit the guide text? | In `docs/make_guide.py`, then run it again. |
| What if I change the number of seeds or templates? | Re-run `bash run_all.sh`. The guide updates itself; if a check fails, follow the steps above. |
| Is the guide part of the paper? | No. It is a working document. The paper takes its tables, figures and statements from it. |
| Does the review paper depend on it? | The review paper has no results. The guide's section 6 shows which review statements the project covers. |
