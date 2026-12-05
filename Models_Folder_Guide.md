# models Folder Guide

**What each file does and why it is in the project**

Folder: `quishing-project-v2/models/`

2 files: `run_experiments.py` and `aggregate.py`

*Part 2 of the folder-by-folder guide (part 1 was data_generation; next: demo_app, docs)*

---

## 1. What this folder does

The models folder **trains the classifiers and measures them**. It takes the datasets made by data_generation, trains three models, runs the seven experiments, and turns the raw scores into the tables and figures used in the research paper.

| File | Its job in one line | Reads | Makes |
|---|---|---|---|
| `run_experiments.py` | Trains the models and runs experiments E1 to E7 for one seed. | `ds_seedN.npz`, `ds_seedN_meta.csv` | `raw_seedN.csv` (and a pixel-importance file for seed 0) |
| `aggregate.py` | Averages the five seeds into tables and figures. | `raw_seed*.csv` | T1 to T6 tables, four figures, `summary.json` |

### How the two files work together

```text
data_generation/  ->  ds_seed0..4 files
          |
          v
run_experiments.py    run once for each seed (0, 1, 2, 3, 4)
          |
          v
raw_seed0..4.csv      every score of every experiment
          |
          v
aggregate.py          averages the five seeds
          |
          v
T1..T6 tables, figures, summary.json   (used by make_guide.py and the papers)
```

> **Remember**
>
> `run_experiments.py` works on one seed at a time and writes raw scores. `aggregate.py` is the only file that sees all five seeds together, so every number in a table is an average with its spread (mean ± std).

---

## 2. run_experiments.py

**What it is.** The experiment runner. For one seed it trains the models and answers the project's two questions: can the model detect attack styles it has seen (detection), and attack styles it has not seen (generalization).

### What it does, step by step

1. Loads the dataset of the seed: the QR grids and the table with each code's type, template, group and label.
2. For each of the four types it takes the **base** templates, splits them 75% for training and 25% for testing, and keeps the **aug** and **test** templates apart.
3. Trains the three models (below) on the base training rows.
4. Tests them on the held-out part of the base templates (detection) and on the hard **test** templates (generalization).
5. Repeats with the aug templates added to training, to see whether extra hard examples help.
6. Tests how each type's model works on the other types, and how a model works when a benign and a malicious template are both left out.
7. Writes every score, one row per model and test, to `raw_seedN.csv`.

### The three models

| Model | What it sees | Why it is there |
|---|---|---|
| LightGBM (150 small decision trees, depth 6) | The 9,409 numbers of the QR grid. | The main model. |
| Logistic regression | The same grid. | A simpler model for comparison. |
| Length-only model | Only the payload length and the QR size. | A control: if it scores high, the main result could be a size trick. |

### The experiments it runs

| ID | Trained on | Tested on | Question it answers |
|---|---|---|---|
| E1 Detection | Base templates (75%) | Base templates (25%) | Can the model recognise attack styles it has seen? |
| E1b Length control | The same, with and without length matching | The same | Is the model cheating with code size? |
| E2 Cross-type | One type | Every other type | Does a model for one type work on another? |
| E3 Unseen templates | Base templates | Hard test templates | Does it work on attack styles it never saw? |
| E4 More training | Base + aug templates | Hard test templates and base 25% | Do extra hard examples help, and do they hurt seen styles? |
| E6 Importance | All types, base templates | Not tested | Which positions of the QR grid does the model use? (seed 0) |
| E7 Template pairs | All templates except one benign and one malicious | The two held-out templates | Does it work when a benign and a malicious style are both unseen? |

### Why it is in the project

It is where the research questions are answered. Keeping every experiment in one file and one seed per run means each run is repeatable, and the five runs can be compared fairly.

### What it saves

`outputs/results/raw_seedN.csv`: one row per score. The main columns are the seed, experiment, payload type, model, test set, number of training and test rows, and the metrics below. For seed 0 it also saves `E6_feature_importance_seed0.npy`.

| Metric | Simple meaning |
|---|---|
| `acc` (accuracy) | Share of codes classified correctly. |
| `tpr` (catch rate) | Share of malicious codes the model catches. |
| `tnr` | Share of benign codes the model leaves alone. |
| `precision` | Of the codes called malicious, the share that really are. |
| `f1` | A single score combining precision and catch rate. |
| `auc` | How well the model ranks malicious codes above benign ones; 0.5 is guessing. |

### Key parts

| Part | What it does |
|---|---|
| `metrics()` | Turns predictions into the metrics above. |
| `make()` | Creates one of the three models. |
| `Feat` | Gives each model its input: the grid, or only length and QR size. |
| `fit_eval()` | Trains one model and scores it on one or more test sets. |
| `run(seed)` | Runs all the experiments above for one seed. |

**Run it:** `cd models` then `python3 run_experiments.py --seed 0` (the dataset of that seed must exist). It takes about 100 seconds and prints `seed 0: ... result rows`.

**Used by:** `aggregate.py` (reads its output) and `run_all.sh` (runs it for seeds 0 to 4). `build_dataset.match_mask()` is reused here for the template-pair test.

---

## 3. aggregate.py

**What it is.** The summariser. It reads the raw scores of all five seeds and turns them into the tables and figures of the paper.

### What it does

- Joins `raw_seed0.csv` to `raw_seed4.csv` into `raw_all_seeds.csv`.
- Averages each score over the seeds and reports the average and the spread, written as mean ± std.
- Writes two versions of every table: one with mean ± std text for reading, and a `_numeric` one with separate number columns for calculations.
- Draws the four figures.

### What it writes (in `outputs/results/`)

| File | What it holds | From |
|---|---|---|
| `T1_detection.csv` | Detection scores per type and model. | E1 |
| `T2_length_control.csv` | Scores with and without length matching. | E1b |
| `T3_cross_category_mean.csv`, `_std.csv` | 4 x 4 maps: trained on the row type, tested on the column type. | E2 |
| `T4_generalization.csv` | Scores on unseen templates. | E3 |
| `T5_mitigation.csv` | Scores before and after adding aug templates. | E3, E4 |
| `T6_template_pairs_numeric.csv` | Scores when a benign and a malicious template are both unseen, with how many pairs were kept. | E7 |
| `fig_cross_category.png` | Heat map of the cross-type result. | E2 |
| `fig_generalization.png` | Bars: seen styles, unseen styles, unseen after extra training. | E1, E3, E4 |
| `fig_template_pairs.png` | Heat map of accuracy for every held-out template pair. | E7 |
| `fig_feature_importance.png` | Heat map of the grid positions the model uses most (seed 0). | E6 |
| `summary.json` | Key numbers in one small file. | All |

### Why it is in the project

One run can be lucky or unlucky. This file combines five runs, so each number in the paper is an average with a spread, and it creates every figure in the same place, so the figures always match the tables.

### Key parts

| Part | What it does |
|---|---|
| `table()` | Averages a group of scores and writes both the text and the numeric version. |
| Block for T3 and the heat map | Builds the cross-type matrices and `fig_cross_category.png`. |
| Block for T5 and the bar chart | Builds the mitigation table and `fig_generalization.png`. |
| Block for T6 | Averages E7 over the pairs of one seed first, then over the seeds, and draws `fig_template_pairs.png`. |

**Run it:** `cd models` then `python3 aggregate.py` (the raw files of the seeds must exist).

**Used by:** `docs/make_guide.py` reads its tables to write the guide; the research paper takes its numbers and figures from them.

---

## 4. Running the folder by hand

```bash
cd models
python3 run_experiments.py --seed 0   # about 100 seconds
python3 run_experiments.py --seed 1
python3 run_experiments.py --seed 2
python3 run_experiments.py --seed 3
python3 run_experiments.py --seed 4
python3 aggregate.py                  # a few seconds
```

| After running you will find, in `outputs/results/` | How many |
|---|---|
| `raw_seedN.csv` | 5 (one per seed) |
| `raw_all_seeds.csv` | 1 |
| Tables T1 to T6 (text and numeric versions) | 11 files |
| Figures `fig_*.png` | 4 |
| `summary.json`, `E6_feature_importance_seed0.npy` | 2 |

## Quick questions

| Question | Answer |
|---|---|
| Which file answers the research questions? | `run_experiments.py` runs the experiments; `aggregate.py` turns them into the numbers and figures. |
| Why is `run_experiments.py` run five times? | Each seed gives a different dataset, split and model start. Five runs give an average and a spread. |
| What is the length-only model for? | It shows whether code size alone can separate the classes. After length matching it scores far below LightGBM, so the main result is not a size trick. |
| Where do the numbers in the paper come from? | From the tables written by `aggregate.py`, which are averages of the five `raw_seedN.csv` files. |
