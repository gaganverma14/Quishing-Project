# Paper-Writing Guide (v2): Detecting Malicious Non-URL QR Codes

Every number in this guide is generated from `outputs/results/` by `docs/make_guide.py` (mean ± std over 5 seeds). If you re-run the experiments, regenerate this file, and update the review paper and the research paper from it, so that project, review and paper always agree.

## 1. What the research paper claims (and what it does not)

**Contribution:** extend quishing detection beyond phishing URLs to malicious Wi-Fi, payment (UPI), vCard and calendar QR payloads, and evaluate two separate objectives:

1. **Detection:** can a classifier separate malicious from benign constructions of each payload type?
2. **Generalization:** does it keep working on attack constructions it has not seen, or does it rely on cues specific to the training templates?

**Findings:** (1) seen constructions are detected well; (2) a length-only model stays near chance after length matching, so the detection result is not a size artifact; (3) a detector trained on one payload type does not transfer to another; (4) on attack constructions the model has not seen, accuracy is near or below chance in every category, shown by two independent tests (E3 held-out cue-inverted templates and E7 template-pair holdout); (5) adding hard training templates raises accuracy on unseen templates for Wi-Fi, UPI and calendar but not for vCard, and never to the seen-construction level. **Scope:** the payloads are synthetic constructions of the stated attack patterns, so the findings describe how pixel-based classifiers behave on these constructions; they are not field detection rates.

## 2. Definitions used everywhere (keep identical in all three documents)

- A Wi-Fi, payment, vCard or calendar QR code is **not malicious by itself**. *Malicious* means one of the stated attack constructions below.
- **Base templates** are used for training and in-distribution testing. **Aug templates** are hard, cue-inverted templates used only for the mitigation experiment. **Test templates** are hard, cue-inverted, and never used in training. Aug and test templates are different constructions.
- **Cue-inverted:** the most obvious marker of the base malicious templates (open network, urgent wording, random payment handle) is absent from the hard malicious templates and present in the hard benign templates.

| Category | Group | Benign templates | Malicious templates |
|---|---|---|---|
| Wi-Fi | base | home_wpa, office_wpa | lure_open, brand_open |
| Wi-Fi | aug | public_open_a | lure_wpa_a |
| Wi-Fi | test | public_open_b | typosquat_wpa_b |
| UPI payment | base | merchant_match, person | mismatch_random, mismatch_lure |
| UPI payment | aug | opaque_a | nearmiss_a |
| UPI payment | test | phone_b | nearmiss_b |
| vCard | base | basic, with_url | urgent_note, payroll_link |
| vCard | aug | support_a | lookalike_a |
| vCard | test | vendor_b | lookalike_b |
| Calendar | base | meeting, meeting_link | urgent_link, hr_link |
| Calendar | aug | urgent_legit_a | mild_lookalike_a |
| Calendar | test | timesens_b | mild_lookalike_b |

Attack constructions: Wi-Fi = evil-twin style network (open lure, protected lure, typo-squatted brand); UPI = payment destination that does not match the claimed recipient (random or near-miss handle) or a lure in the note field; vCard = card whose link domain is unrelated to or imitates the organisation; calendar = invite with a link to a suspicious or look-alike domain. Peer-reviewed support exists for Wi-Fi rogue access points and UPI/payment attacks (review paper refs [21]-[25]); for vCard and calendar the review found no peer-reviewed measurement studies, so describe those two as plausible constructions given the standard formats, not as documented attacks.

## 3. Parameters (copy into Experimental Setup)

- 8 templates per category x 4 categories = 32 templates; 300 unique payload strings per template (duplicates rejected) = 9600 payloads per seed.
- Rendering: Python `qrcode`, error correction L, box size 1, border 0, minimal version, padded (not resized) onto a 97x97 canvas; 9,409 binary pixel features.
- Length matching: inside every (category, group) cell the two classes are subsampled to identical payload-length histograms (8-character bins). Rows kept after matching (seed 0): 5418 of 9600. Reason: the QR grid size grows with payload length, so length alone can leak the label.
- Split: base templates, 75/25 stratified, random state = seed. Test templates are never part of a training set.
- Models: LightGBM (150 trees, depth 6, learning rate 0.1), logistic regression (max 300 iterations), and a length-only baseline (LightGBM on payload length and QR grid size only).
- Seeds 0 to 4: each seed regenerates all payloads, the matching, the split and the models. Seeds do not vary the template definitions, so they do not capture template-choice variance (see Limitations).
- E7 template-pair holdout: for every (benign template, malicious template) pair of a category, train on the remaining six templates and test on the held-out pair, with training and test rows length-matched; pairs with fewer than 40 matched test rows are skipped (12 to 15 of the 16 pairs per category are kept).
- Positive class = malicious. Reported: accuracy, precision, recall (TPR), specificity (TNR), F1, AUC.

## 4. Measurement plan (one row per experiment, mapped to result files)

| Experiment | Question | Result file |
|---|---|---|
| E1 Detection | Can seen constructions be separated? | `T1_detection.csv` |
| E1b Length control | Is payload length a shortcut? | `T2_length_control.csv` |
| E2 Cross-category | Does a detector transfer to another payload type? | `T3_cross_category_mean.csv`, `fig_cross_category.png` |
| E3 Generalization | Does it work on unseen, cue-inverted constructions? | `T4_generalization.csv` |
| E4 Mitigation | Does adding aug templates help on the test templates, and what does it cost? | `T5_mitigation.csv`, `fig_generalization.png` |
| E6 Importance | Which pixels does the model use? (seed 0) | `fig_feature_importance.png` |
| E7 Template-pair holdout | Does it work when a benign and a malicious template are both unseen? | `T6_template_pairs_numeric.csv`, `fig_template_pairs.png` |

## 5. Results

### 5.1 Detection (E1, length-matched, in-distribution test)

| Category | LightGBM acc | LightGBM F1 | LightGBM AUC | TPR | TNR | LogReg acc | Length-only acc |
|---|---|---|---|---|---|---|---|
| Wi-Fi | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.993 ± 0.007 | 0.628 ± 0.040 |
| UPI payment | 0.857 ± 0.038 | 0.858 ± 0.038 | 0.926 ± 0.029 | 0.864 ± 0.043 | 0.851 ± 0.046 | 0.767 ± 0.035 | 0.615 ± 0.048 |
| vCard | 0.958 ± 0.024 | 0.958 ± 0.023 | 0.994 ± 0.006 | 0.968 ± 0.032 | 0.947 ± 0.048 | 0.850 ± 0.039 | 0.540 ± 0.028 |
| Calendar | 0.974 ± 0.015 | 0.974 ± 0.015 | 0.995 ± 0.006 | 0.971 ± 0.018 | 0.977 ± 0.014 | 0.889 ± 0.021 | 0.578 ± 0.035 |
| Pooled | 0.931 ± 0.007 | 0.931 ± 0.007 | 0.984 ± 0.003 | 0.931 ± 0.007 | 0.931 ± 0.017 | n/a | n/a |

Seen constructions are detected well by LightGBM, less well by logistic regression, and a length-only model reaches only 0.54 to 0.63 after matching. UPI is the hardest category because several benign and malicious templates differ only in the handle and note text.

### 5.2 Length control (E1b)

| Category | LightGBM unmatched | LightGBM matched | Length-only unmatched | Length-only matched |
|---|---|---|---|---|
| Wi-Fi | 1.000 ± 0.000 | 1.000 ± 0.000 | 0.780 ± 0.023 | 0.628 ± 0.040 |
| UPI payment | 0.921 ± 0.013 | 0.857 ± 0.038 | 0.739 ± 0.038 | 0.615 ± 0.048 |
| vCard | 0.979 ± 0.003 | 0.958 ± 0.024 | 0.695 ± 0.018 | 0.540 ± 0.028 |
| Calendar | 0.989 ± 0.007 | 0.974 ± 0.015 | 0.787 ± 0.018 | 0.578 ± 0.035 |

Without matching, a model that sees only payload length already reaches 0.70 to 0.79 accuracy; matching removes most of that, so report the matched numbers as the main results and the unmatched ones as the shortcut evidence.

### 5.3 Cross-category transfer (E2, LightGBM accuracy, rows = trained on, columns = tested on)

| | Wi-Fi | UPI payment | vCard | Calendar |
|---|---|---|---|---|
| **Wi-Fi** | 1.000 | 0.419 | 0.529 | 0.520 |
| **UPI payment** | 0.514 | 0.857 | 0.525 | 0.506 |
| **vCard** | 0.461 | 0.505 | 0.958 | 0.515 |
| **Calendar** | 0.481 | 0.502 | 0.496 | 0.974 |

All off-diagonal cells are between 0.42 and 0.53: a detector trained on one payload type is no better than chance on another, so a deployed system needs category-specific models.

### 5.4 Detection vs generalization vs mitigation (E3 and E4, LightGBM)

| Category | In-distribution acc | Held-out templates acc (base only) | Held-out TPR | Held-out TNR | Held-out acc (base + aug) | In-distribution acc (base + aug) |
|---|---|---|---|---|---|---|
| Wi-Fi | 1.000 ± 0.000 | 0.071 ± 0.009 | 0.036 ± 0.011 | 0.106 ± 0.011 | 0.607 ± 0.070 | 0.989 ± 0.004 |
| UPI payment | 0.857 ± 0.038 | 0.308 ± 0.042 | 0.436 ± 0.061 | 0.179 ± 0.053 | 0.534 ± 0.023 | 0.807 ± 0.048 |
| vCard | 0.958 ± 0.024 | 0.505 ± 0.030 | 0.340 ± 0.160 | 0.670 ± 0.131 | 0.493 ± 0.028 | 0.936 ± 0.026 |
| Calendar | 0.974 ± 0.015 | 0.509 ± 0.035 | 0.215 ± 0.043 | 0.804 ± 0.038 | 0.671 ± 0.046 | 0.982 ± 0.015 |
| Pooled | 0.931 ± 0.007 | 0.294 ± 0.018 | 0.216 ± 0.023 | 0.372 ± 0.014 | n/a | n/a |

**Interpretation to write:** on unseen, cue-inverted constructions accuracy falls to or below chance in every category (Wi-Fi 0.07, UPI 0.31, vCard 0.51, calendar 0.51). Wi-Fi and UPI fall well below 0.5, which means the classifier is consistently wrong in the direction predicted by the cue (for Wi-Fi, open networks are flagged and protected evil twins are passed). This is the shortcut-learning pattern, and it is the main finding of the project. Adding the aug templates raises held-out accuracy for Wi-Fi (0.07 to 0.61), UPI (0.31 to 0.53) and calendar (0.51 to 0.67) but not for vCard (0.51 to 0.49), no category returns to its in-distribution level, and in-distribution accuracy drops slightly for Wi-Fi, UPI and vCard. Describe augmentation as a partial and uneven mitigation, not a fix.

### 5.5 Template-pair holdout (E7, LightGBM)

| Category | Accuracy (unseen pair) | TPR | TNR | Length-only acc | Pairs kept (of 16) | Share of pairs below 0.60 |
|---|---|---|---|---|---|---|
| Wi-Fi | 0.489 ± 0.005 | 0.709 ± 0.018 | 0.270 ± 0.010 | 0.518 ± 0.021 | 12.4 | 0.76 |
| UPI payment | 0.446 ± 0.020 | 0.513 ± 0.016 | 0.378 ± 0.032 | 0.472 ± 0.019 | 14.2 | 0.96 |
| vCard | 0.470 ± 0.010 | 0.387 ± 0.020 | 0.553 ± 0.027 | 0.501 ± 0.008 | 13.0 | 0.86 |
| Calendar | 0.713 ± 0.018 | 0.540 ± 0.038 | 0.886 ± 0.019 | 0.524 ± 0.033 | 15.0 | 0.35 |

When both a benign and a malicious template are unseen, accuracy is 0.49 (Wi-Fi), 0.45 (UPI), 0.47 (vCard) and 0.71 (calendar). Only calendar is clearly above chance, and even there malicious codes are missed about half the time (TPR 0.540 ± 0.038). This agrees with E3: the two tests use different hold-outs and give the same conclusion, which is why the generalization result is stable. The Wi-Fi and UPI TNR values below 0.5 show benign codes being flagged as malicious.

![Cross-category accuracy](outputs/results/fig_cross_category.png)

![Detection vs generalization](outputs/results/fig_generalization.png)

![Template pairs](outputs/results/fig_template_pairs.png)

![Feature importance](outputs/results/fig_feature_importance.png)

## 6. How the three documents line up

| Statement in the review paper (IEEE format) | Evidence in this project | Research paper section |
|---|---|---|
| Non-URL payloads are the primary gap; contribution is to extend detection and evaluate detection and generalization | The project covers the same four payload types and reports both objectives | Introduction, Contributions |
| Malicious means a specific construction, not the format (Section V, Fig. 5) | Section 2 of this guide and `payload_generators.py` | Dataset construction |
| Pre-scan analysis from a fixed-size module matrix, padding smaller grids (Section VI-A) | Padded 97x97 renderer; experiments classify rendered matrices | Method |
| Gradient-boosted trees such as LightGBM (Section VI-A) | LightGBM main model, logistic regression and length-only baselines | Method |
| Synthetic data can introduce artifacts classifiers exploit; length is one such cue (Sections VI-D, VIII-B) | E1b length control and E3 held-out templates | Results, Discussion |
| Detection and generalization reported separately, with seed variance (Section VIII-C) | E1 versus E3, five seeds, mean ± std | Results |
| Tests across payload types (Section VIII-C) | E2 cross-category matrix | Results |
| Generalization tested on unseen attack templates, for example by leaving out template pairs (Section VIII-C) | E3 and E7 | Results |
| vCard and calendar misuse has no peer-reviewed measurement studies in the review sample (Section V) | Described as plausible constructions only | Threat model, Limitations |
| Fig. 3 is the target pre-scan architecture | Demo app is decode-then-classify; true pre-scan from images is future work | Limitations, Future work |

The review paper reports no experimental results, so it cannot contradict this project. Keep it that way: results appear only in the research paper, taken from `outputs/results/`.

## 7. Scope of the study (state this in the paper)

- The payloads are synthetic constructions of the stated attack patterns; labels are defined by construction. Every category has 8 hand-written templates, and each result is an average over 5 seeds and, for E7, over 12 to 15 template pairs.
- The hard templates are cue-inverted by design, so E3 and E7 measure behaviour on deliberately demanding constructions. They do not estimate a field detection rate, and the paper should not report them as one.
- The classifiers read pixel positions of the rendered module matrix with default LightGBM settings; no hyperparameter search was run.
- The demo decodes the payload before classifying and reads the payload type from the text. Reading photographed codes and predicting the payload type from pixels are outside this study.
- vCard and calendar constructions are defined by the format fields that can carry links (URL, NOTE, LOCATION, DESCRIPTION). UPI constructions follow the destination-mismatch pattern; the exact strings are generated by this project.

## 8. Reproduce

```bash
pip install qrcode lightgbm pyzbar pillow numpy pandas scikit-learn flask matplotlib
bash run_all.sh        # builds 5 seeds, exports QR images, runs all experiments, aggregates, regenerates this guide
```
Takes roughly 12 minutes on a laptop CPU (E7 is the slow part). The QR pictures appear in `outputs/sample_qr_images/` (one overview per category plus every individual PNG), and the demo app can generate more.

## 9. Checklist before submitting

- [ ] Re-run `bash run_all.sh` yourself and confirm the numbers above.
- [ ] Cite only published work in the related-work section of the research paper (the review paper already does).
- [ ] Re-run `docs/make_guide.py` after any change and update the research paper tables from it.
- [ ] State the demo limitation and the synthetic-data limitation in the abstract or introduction.
