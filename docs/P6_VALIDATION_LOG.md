# P6 log: implementation, validation and out-of-fold predictions

Written 2026-12-11. Covers plan phase P6 (`docs/PROJECT_PLAN.md`): report Section 3 (3a–3c), the out-of-fold (OOF)
predictions every later phase uses, and the test of how optimistic the author's validation is.

**Cell numbers** are 0-based indices into the original notebook, counting markdown cells, as in the P1 log.

---

## 1. What P6 produced

| File | What it is |
|---|---|
| [`audit.ipynb`](../audit.ipynb) | The audit notebook, saved with outputs. Sections P6.1–P6.4 so far; P7–P10 go after them. |
| `results/selected_features.csv` | The 88 features RFECV keeps (same list as P1). |
| `results/oof_predictions.csv` | One row per labelled household (2,973): true class, the four OOF class probabilities, predicted class, confidence, group attributes. Column list in §6. |
| `results/leakage_free_cv.csv` | Per-fold results of the 2 × 2 leakage test (§4.6). |
| `results/leakage_free_cv_inner5.csv` | Per-fold results of the steadier stopping rule (B5, §4.6). |
| [`docs/figures/fig_pipeline.pdf`](figures/fig_pipeline.pdf) | Pipeline figure for Section 3 (source `fig_pipeline.tex`). |

## 2. How to run

**Colab.**
1. Upload `train.csv` and `test.csv` to `/content`.
2. Run the first code cell. It installs the pinned versions and restarts the runtime.
3. Run all.

Two flags skip the slow parts by loading saved results from `results/`, so upload that folder too if you use them:
- `RUN_RFECV` (about 80 s locally);
- `RUN_LEAKAGE_FREE` (about 20 min, set to `False` in the saved notebook);
- `RUN_INNER_CV` (about 10 min).

The notebook has **not been run on Colab yet**. That happens in P12.

**Locally on Apple Silicon.** `venv/` is git-ignored, so each of us builds it. LightGBM 2.2.2 has no arm64 macOS wheel,
so it is built from source. This needs `brew install libomp`; cmake comes from pip.
```bash
/opt/homebrew/bin/python3.13 -m venv venv
venv/bin/pip install scikit-learn==1.7.2 pandas==2.3.3 numpy==2.5.5 scipy==1.18.1 matplotlib==3.11.2 \
    seaborn==0.13.2 cmake wheel setuptools ipykernel nbclient nbformat
mkdir -p /tmp/lgbm && venv/bin/pip download lightgbm==2.2.2 --no-binary :all: --no-deps -d /tmp/lgbm
cd /tmp/lgbm && tar xzf lightgbm-2.2.2.tar.gz && mkdir lightgbm-2.2.2/build && cd lightgbm-2.2.2/build
OMP=/opt/homebrew/opt/libomp; VENV=~/Desktop/rai-ads-audit/venv
$VENV/bin/cmake ../compile -DCMAKE_POLICY_VERSION_MINIMUM=3.5 -DCMAKE_BUILD_TYPE=Release \
  -DOpenMP_C_FLAGS="-Xpreprocessor -fopenmp -I$OMP/include" -DOpenMP_CXX_FLAGS="-Xpreprocessor -fopenmp -I$OMP/include" \
  -DOpenMP_C_LIB_NAMES=omp -DOpenMP_CXX_LIB_NAMES=omp -DOpenMP_omp_LIBRARY=$OMP/lib/libomp.dylib \
  -DOpenMP_libomp_LIBRARY=$OMP/lib/libomp.dylib
make -j8 _lightgbm && cp ../compile/lib_lightgbm.so ../lightgbm/ && cd .. && $VENV/bin/python setup.py install --precompile
```
`CMAKE_POLICY_VERSION_MINIMUM` is needed because CMake 4 rejects LightGBM's old `cmake_minimum_required`. Then run
the notebook from the repo root. It reads `data/` and writes `results/`.

## 3. What the notebook does

- **P6.1 The author's pipeline.**
  - The author's cells for the audited model (`GBM_10Fold_SEL`: `model_gbm` with its built-in parameters, 10-fold
    stratified CV, on the RFECV features), copied byte for byte from `will_solution_reproduced.ipynb`. The P1 tags are
    kept.
  - Only display-only lines were removed (plots, `.head()`, shapes). They are tagged `[AUDIT-DISPLAY]`.
  - A script compared every skipped author cell for assignments to the pipeline's data. That check found orig cell 92,
    which creates the feature `hhsize-diff` inside a plotting cell, so the cell is included with its plot removed.
- **P6.2 OOF predictions.**
  - `model_gbm_oof` is `model_gbm` with additions only, tagged `[AUDIT-OOF]`. It keeps each fold model's
    predictions on its validation fold, the fold models (for SHAP in P10) and their best rounds.
  - It takes `fold_seed`, for the seed reruns in P9.
- **P6.3 OOF table.** The OOF predictions joined with the group attributes from `household_groups` (profiling notebook,
  cell 64). This keeps group definitions and sizes identical to the draft's Section 2.
- **P6.4 Validation test.** The 2 × 2 leakage design and the stopping-rule check (§4.6).

**Checks against P1, all exact:**
- training matrix of 2,973 × 222 after the correlation filter;
- 88 RFECV features;
- fold scores with a mean of **0.452900**, P1's `GBM_10Fold_SEL` value to six digits.

## 4. Findings for Section 3

### 4.1 The label fix never reaches the model (3a)
- Orig cell 35 gives every member the head's label.
- But it edits `train` *after* `data` was built from it (orig cell 20), so `data`, and everything built from it, keeps
  the original labels.
- It doesn't matter in practice: only the head's row carries a label into training. A check in P6.3 confirms that the
  model's label equals the head's raw `Target` for all 2,973 households.

### 4.2 Households without a head drop out silently (3a)
- The household table is built from head rows only (orig cell 81), so the 15 headless train households never reach
  the model. No step decides this explicitly.
- In test, the 18 headless households get class 4 by `fillna(4)` (draft Section 2).

### 4.3 The reported CV score belongs to a model that no longer exists (3c)
- **The two scores differ.** The author's fold score is `best_score_`: macro F1 at the best round, on the validation
  fold. We recomputed macro F1 from the final fold models' actual predictions on the same folds.
  - The actual score is lower in 8 of 10 folds, by up to 0.027.
  - Mean of folds: **0.4529 reported, 0.4402 actual**. Pooled OOF macro F1: **0.4398**.
- **Test:** retrain each fold for exactly its best number of rounds, with the same data, parameters and seeds and no
  early stopping. This reproduces `best_score_` exactly in all 10 folds (largest difference 0.0).
- **Explanation:**
  - Early stopping keeps training for 100 rounds past the best round.
  - With `boosting_type='dart'`, every new round rescales the earlier trees.
  - So the first `best_iteration` trees of the final model are no longer the trees that were scored.
- **Why it matters:** the final fold models are the ones that make the author's test predictions.
- **Verified in the LightGBM source:** 2.2.3's `callback.py` (line 189) switches early stopping off under dart, with
  the warning "Early stopping is not available in dart mode". 2.2.2 has no such check.

### 4.4 The stop is chosen by a noisy F1 peak on the scored fold (3c)
- LightGBM 2.2.2 early stopping watches every metric on every evaluated dataset: log-loss and macro F1, on train and
  validation.
- In **all 10 folds** the stop came from **validation macro F1**.
- When training stopped, **validation log-loss was still improving** in every fold: its best round was within the last
  1–26 rounds trained.
- So the round is picked at a peak of macro F1 on the same ~300 households that are then scored.

### 4.5 Feature selection is unstable (3b/3c)
- Our RFECV keeps 88 features; the author's 2018 run kept 63 (P1).
- Re-run on each 90% training fold, it kept **195, 64, 34, 29, 59, 217, 33, 170, 81, 190**.
- The RFECV curve is flat, so where its maximum lands is close to arbitrary.

### 4.6 How optimistic is the validation? (3c)
Two steps use labels of households that later serve as validation data: RFECV (all labelled households, before CV)
and early stopping (on the scored fold). Imputation, scaling and the correlation filters use no labels. Three of the
four filters are computed on train and test together (transductive, not label leakage), and scaling cannot change a
tree model.

The test crosses the two leaks on the **same ten folds** (seed 10), so the differences are paired. Every cell is
scored by macro F1 of the fold models' actual predictions. "Inner split" means a stratified 10% of the training fold
picks the number of rounds; the model is then refit on the whole training fold with that many rounds.

| Variant | Features chosen | Stopping round chosen on | Macro F1 (mean of 10 folds) | Difference vs A (SE) |
|---|---|---|---|---|
| reported | all labelled households | scored fold | 0.4529 (`best_score_`) | |
| **A** author's model, actual predictions | all labelled households | scored fold | **0.4402** | — |
| **C** | inside each fold | scored fold | 0.4394 | −0.001 (0.006) |
| **B** | all labelled households | 10% inner split | 0.4094 | −0.031 (0.006) |
| **B5** | all labelled households | mean F1 curve of 5 inner folds | **0.4226** | −0.018 (0.005) |
| **D** no label leakage | inside each fold | 10% inner split | **0.4062** | −0.034 (0.008) |

**Reading.**
- **Choosing the stopping round on the scored fold is the optimism.**
  - With a 10% inner split the score drops by 0.031 (B). But only about 270 households pick the round there, and the
    chosen rounds swing from 6 to 271, so part of that drop is the noisy split itself.
  - B5 picks the round from the average macro F1 curve over 5 inner folds of the training fold. Each inner model is
    trained for 300 rounds; the rounds chosen are 38–268, so the cap never binds. The model is then refit on the whole
    training fold.
  - B5 recovers 0.013 of the drop (B5 − B = +0.013, SE 0.006). The optimism from the stopping round is therefore about
    **0.018** (B5 − A, SE 0.005, about 3.7 SE).
- **Feature selection on all data costs nothing measurable** (C − A = −0.001), even though the selected sets vary
  wildly (§4.5).
- **From reported to realistic:**
  - 0.453 → 0.440 (−0.013), because the score belongs to the model at its best round (§4.3);
  - → **0.423** (−0.018) without the stopping-round leak.
  - So the realistic macro F1 is **about 0.42**.
- **Context:** the kernel's private leaderboard score is 0.427, measured on households never seen in training. Which
  submission file it belongs to is unclear (P1 §7).

### 4.7 Already in the draft, confirmed in the code (3c)
- Folds were never seeded (P1 SEED-02). The author's identical reruns moved by up to 0.009.
- The final check (orig 319) is one `train_test_split` of 1,000 households:
  - no `stratify`;
  - it trains the tuned `best_hyp` model, not the audited one;
  - those 1,000 households were not held out from RFECV or from the hyperparameter search. Both ran on all labelled
    households.
  - P1 hold-out F1: 0.4117.
- The "OPT" runs (orig 307–308) never pass `best_hyp`. `best_hyp` reaches only orig 319 and the dimension-reduction
  model (orig 335).
- Orig 310 saves `gbm_opt_10fold_selected.csv`, but `submission` was overwritten in orig 308. The file therefore holds
  the **all-features** model's predictions.

## 5. First look at the OOF predictions (details in P7/P8)

Rows are true classes, columns predicted classes:

| | pred 1 | pred 2 | pred 3 | pred 4 |
|---|---|---|---|---|
| true 1 (222) | 89 | 71 | 30 | 32 |
| true 2 (442) | 85 | 173 | 99 | 85 |
| true 3 (355) | 36 | 101 | 109 | 109 |
| true 4 (1,954) | 86 | 174 | 250 | 1,444 |

- **Class shares.** Predicted 10.0 / 17.5 / 16.4 / 56.2% against true 7.5 / 14.9 / 11.9 / 65.7%. The balanced class
  weights push predictions towards the poorer classes.
- **Recall:** 40% for class 1, 39% for class 2.
- **Worst misses:** 32 of 222 extremely poor households (14%) are predicted non-vulnerable.
- **Poor = classes 1–2:**
  - exclusion error (poor predicted 3 or 4): **37.0%**;
  - inclusion error (3 or 4 predicted poor): **17.2%**.

## 6. `results/oof_predictions.csv` columns

| Column | Meaning |
|---|---|
| `idhogar` | household id |
| `Target` | true class 1–4 (the head's label) |
| `fold` | the fold (1–10) whose model predicted this household |
| `p1`–`p4` | OOF class probabilities |
| `pred` | predicted class (argmax, as the author does) |
| `confidence` | the largest probability (the author's "confidence") |
| `head_sex`, `head_age_band`, `area`, `region`, `hh_size`, `any_member_disabled`, `head_disabled` | groups, defined as in the profiling notebook (cell 64) |
| `sex_x_area` | the plan's intersection, e.g. `Female / Rural` (264 households) |
| `label_conflict` | members disagree with the head's label (85 households; for P9) |

## 7. Notes for later phases

- **P7/P8:** read `results/oof_predictions.csv`. Everything is precomputed; no model run is needed.
- **P8, blind model:**
  - The author's `female-head` is **not** among the 88 features.
  - The proxies are: `edjefe`, `edjefa`, `r4h2`, `r4h3`, `r4m1`, `r4m2`, `r4m3` and `female-std`.
  - To build the blind model, drop these from `train_selected` and rerun `model_gbm_oof` (about 1 minute).
- **P9:** `model_gbm_oof(..., fold_seed=s)` reruns with other folds.
- **P10:** the fold models are in `gbm['boosters']`. LightGBM 2.2.2's `predict(..., pred_contrib=True)` gives SHAP
  values (checked: shape is (n, (features + 1) × 4) for 4 classes). Explain each household with the fold model that
  did not train on it (`oof_df['fold']`).

## 8. Draft text for Section 3 (adapt freely)

The numbers below match §4. There are no citations except the author's notebook. The
draft's plan section cited Dietrich et al. for "PMT weights are often estimated and validated on the same data".
Check that claim in the paper before reusing it here.

```latex
\section{Implementation and validation}

\subsection{Cleaning and pre-processing}
The ADS predicts a class for each household, but the data has one row per person. The author first maps the yes/no
text in \var{dependency}, \var{edjefe} and \var{edjefa} to 1 and 0. He then fills missing values with domain rules:
tablet counts with 0, rent with 0 for owners who have paid off their home, and years behind in school with 0 for
people outside ages 7 to 19, capped at 5. A flag marks households whose rent is still missing.
He builds one row per household from the head's row, removes columns that copy others, and adds his own features:
ordinal wall, roof and floor quality and their sum, a count of missing basics (toilet, electricity, floor, water,
ceiling), a count of assets, per-capita ratios and the head's sex. Person-level variables are summarised per household
(minimum, maximum, sum, count, standard deviation and range), and one column of each pair correlated above 0.95 is
dropped. This gives 2,973 labelled households and 226 features. Missing values are then filled with the median,
features are scaled to $[0,1]$, a second correlation filter leaves 222, and recursive feature elimination with a
random forest keeps 88 (Figure~\ref{fig:pipeline}).

Two steps do less than they appear to. The author gives every member the head's label, but only after the train and
test rows were combined, so the fix never reaches the model; it does not need to, because only the head's row carries
a label into training. And households without a head are never assessed: the household table is built from heads'
rows, so the 15 such training households drop out, and the 18 in test get class 4 by default.

\subsection{Implementation}
The model is LightGBM, a gradient-boosted tree ensemble, with balanced class weights and the author's fixed
parameters. It uses the dart variant of boosting, which drops a random set of earlier trees while fitting each new tree
and then rescales them. It is trained under stratified 10-fold cross-validation. In each fold, boosting stops when
macro F1 on the validation fold has not improved for 100 rounds, and the model is used at its best round. The ten fold
models each predict the four class probabilities of every test household; the averages decide the class. The author
also tuned the parameters with a Bayesian search, but the tuned values are used only in a hold-out check and in a
variant with extra dimension-reduction features; we audit the untuned model, which has the best cross-validation score
in the notebook.

\subsection{Validation}
The author validates with the mean macro F1 over the ten folds (0.453 in our reproduction) and with one random split of
1,000 households (0.41). That split is not stratified, trains the tuned model rather than the audited one, and its
households were not held out from feature selection or tuning. The folds were not seeded, so his scores moved by up to
0.009 between identical runs. We kept each fold model's predictions on its own validation fold, which gives one
out-of-fold prediction per labelled household; all of Section~4 uses them.

The reported score is too high, for two reasons (Table~\ref{tab:validation}). First, it is not the score of the models
that make the predictions. It is LightGBM's record of the best round, but training continues for 100 more rounds before
it stops, and under dart each new round rescales the earlier trees. Retraining each fold for exactly its best number of
rounds reproduces the reported score in all ten folds. The final fold models, which make the test predictions, score
0.440. Second, the best round is chosen on the fold that is then scored. In every fold the stop came from macro F1 on
about 300 validation households peaking early, while the validation log-loss was still improving. When the round is
chosen without the scored fold, from the average macro F1 over five inner folds of the training fold, the model scores
0.423. Choosing the features on all labelled households before cross-validation, the leak we expected to matter, makes
no measurable difference (0.439), but the selection is unstable: repeated on 90\% subsets, it kept between 29 and 217
features. The realistic macro F1 of the audited model is therefore about 0.42 rather than 0.45, close to the kernel's
private leaderboard score of 0.427.

The author never checks the errors that matter for targeting. In the out-of-fold predictions, 37\% of households in the
two poorest classes are predicted as vulnerable or non-vulnerable, and 14\% of extremely poor households as
non-vulnerable. Section~4 examines who these errors fall on.
```

Table for 3c (column width):
```latex
\begin{table}[t]
\centering\small
\begin{tabular}{@{}llr@{}}
\hline
Features chosen on & Stopping round chosen on & Macro F1 \\ \hline
all households & scored fold, as reported & 0.453 \\
all households & scored fold (author) & 0.440 \\
inside each fold & scored fold & 0.439 \\
all households & five inner folds & 0.423 \\
all households & one 10\% inner split & 0.409 \\
inside each fold & one 10\% inner split & 0.406 \\ \hline
\end{tabular}
\caption{Macro F1 of the audited model under the author's validation and with each label leak removed (mean of the
same ten folds; standard error of each paired difference 0.005--0.008).}
\label{tab:validation}
\end{table}
```
