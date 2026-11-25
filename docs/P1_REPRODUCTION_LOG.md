# P1 reproduction log: `will_solution.ipynb` → `will_solution_reproduced.ipynb`

**Source.** Will Koehrsen, *"A Complete Introduction and Walkthrough"*, a Kaggle kernel from 2018 for the Costa Rican Household Poverty Level Prediction competition. Our copy is [`will_solution.ipynb`](../will_solution.ipynb), and it was **not modified**.

**Output.** [`will_solution_reproduced.ipynb`](../will_solution_reproduced.ipynb). It is the original plus:
- two added cells at the top: a note, and an environment cell;
- the line edits listed below.

Each edited line has an inline tag, such as `# [P1-FIX-02]`, that matches a row in this log. The notebook is saved **with the outputs** of a clean local run.

**What was done.**
- Every change was driven by running the original top to bottom in a fresh kernel and fixing **only** the lines that raised an error.
- There are two exceptions to that rule:
  - random seeds, so that runs repeat exactly;
  - pinning a few library defaults that changed *silently* since 2018, so that the original output is kept.
- No parameters were reduced: hyperopt `MAX_EVALS = 100`, and all folds, estimator counts and thresholds are as the author wrote them.
- The feature engineering was **not** wrapped into a function in this pass.

**Cell numbers.** Cell numbers below are **0-based indices into the original notebook, counting markdown cells**. In the reproduced notebook, add 2 because of the two inserted cells (original cell 259 is reproduced cell 261).

---

## 1. How to run

### Google Colab
1. Open `will_solution_reproduced.ipynb` in Colab.
2. Upload `train.csv` and `test.csv` (from `data/`) to the session folder `/content`. The notebook reads `'train.csv'` and `'test.csv'`.
3. Run the first code cell (the environment cell, **ENV-01**).
   - On Colab it installs any pinned version that is missing.
   - It then **restarts the runtime** itself.
4. Then run *Runtime → Run all*. On second and later runs the env cell only prints versions.

All 11 pins have prebuilt wheels for Colab (Linux x86_64, CPython 3.12). This was checked with `pip download --only-binary=:all: --platform manylinux… --python-version 3.12` for each pin. LightGBM 2.2.2 ships a `py2.py3-none-manylinux1_x86_64` wheel, so nothing is compiled on Colab.

> **Caveat:** the notebook itself has **not yet been run on Colab**. The saved outputs come from the local run described below. If Colab raises something new, fix it in the same style and add a row here.

**Runtime.** A single run of the final notebook took about 55 minutes locally (Apple M1, 3286 s), and about 80 minutes when two runs were in parallel.
- The 100-trial hyperopt search (orig cell 300) takes about 32 minutes of that.
- The final 10-fold GBM (orig cell 335) takes about 3 minutes.
- Expect Colab's 2 vCPUs to be slower.

### Local (how the saved outputs were produced)
- `venv/` (Python 3.14.7), with the same pinned versions installed.
- The notebook ran cell by cell through `nbclient` in a fresh kernel, from a scratch folder with `train.csv` and `test.csv` linked in. The notebook writes its CSV, PNG and JSON outputs to its working directory.
- The driver treats an `error` output as a failure even when the cell reports `ok`. This matters because `%%capture` cells hide exceptions (see §7).

## 2. Environment

| Package | Version | Why this version |
|---|---|---|
| Python | 3.14.7 locally; Colab ships 3.12 | – |
| **lightgbm** | **2.2.2** | See below |
| scikit-learn | 1.7.2 | LightGBM 2.2.2 calls `check_X_y(force_all_finite=...)`, which was removed in sklearn 1.8 (`TypeError` with 1.9.1) |
| pandas | 2.3.3 | Kept below 3.0, which makes string dtype and copy-on-write the default and would silently change behaviour |
| numpy | 2.5.5 | Current |
| scipy | 1.18.1 | Current |
| matplotlib | 3.11.2 | Current |
| seaborn | 0.13.2 | Current |
| hyperopt | 0.3.0 | Current |
| umap-learn / numba / pynndescent | 0.6.0 / 0.68.1 / 0.7.0 | Current |
| graphviz (`dot` binary) | system | Orig cells 348 and 352 shell out to `!dot` to render trees. Colab has it already; locally it came from `brew install graphviz` |

**Why LightGBM 2.2.2.**
- The author's default `boosting_type` is `'dart'`, and `model_gbm` / `objective` call `fit(..., early_stopping_rounds=100, verbose=...)`.
- LightGBM v2.2.3 and later **disable early stopping for dart** (they warn and ignore it), so the models would run all 10 000 estimators and give different results.
- LightGBM 4.x also removed the `early_stopping_rounds` and `verbose` arguments to `fit`, and changed the shape of the predictions passed to custom eval metrics.
- 2.2.2 is the newest release that runs the author's LightGBM code **unchanged**. That is why no LightGBM call is edited for errors. The one LightGBM edit is PIN-05, which restores a default that changed silently.
- *Local build note:* arm64 macOS has no 2.2.2 wheel, so it was built from the source tarball with CMake against Homebrew `libomp`, then installed into `venv`. On Colab the PyPI wheel is used.

## 3. Changes

### 3.1 Added cells

| Tag | Where | What |
|---|---|---|
| — | new cell 0 (markdown) | A note: this is a reproduction copy, the tags point to this log, and how to run it on Colab |
| **ENV-01** | new cell 1 (code) | Pins the 11 versions above. On Colab it `pip install`s any that differ and restarts the runtime. It always prints the versions in use |

### 3.2 Fixes for code that raised an error (FIX)
"Error observed" is the exception raised by the **original** line on the pinned stack.

| Tag | Orig cell(s) | Original | Reproduced | Error observed |
|---|---|---|---|---|
| FIX-01 | 4 | `pd.read_csv('../input/train.csv')`, `'../input/test.csv'` | `pd.read_csv('train.csv')`, `'test.csv'` | `../input/` exists only on Kaggle. Changed to the Colab upload layout, which was the agreed setup |
| FIX-02 | 20, 211, 259, 275, 282, 307, 308, 337 | `a = a.append(b, …)` | `a = pd.concat([a, b], …)`, keeping the same `ignore_index` / `sort` arguments | `AttributeError: 'DataFrame' object has no attribute 'append'` (removed in pandas 2.0) |
| FIX-03 | 121 | `sns.regplot('x', 'y', data = data, …)` | `sns.regplot(x = 'x', y = 'y', data = data, …)` | `TypeError: regplot() got multiple values for argument 'data'`. This is the plotting helper used by cells 122, 124 and 126 |
| FIX-04 | 193 | `from sklearn.preprocessing import Imputer` | `from sklearn.impute import SimpleImputer as Imputer` | `ImportError: cannot import name 'Imputer'`. Cell 196 (`Imputer(strategy = 'median')`) is unchanged: `SimpleImputer`'s default `axis` behaviour (column-wise) matches the old `Imputer(axis=0)` |
| FIX-05 | 58 | `rename(columns = {x: 'raw_count'})` and `rename(columns = {x: 'normalized_count'})` | `{'count': 'raw_count'}` and `{'proportion': 'normalized_count'}` | `KeyError: 'normalized_count'` (in callers 59, 61, 92, …). Since pandas 2.0, `value_counts()` names its output `count` / `proportion` instead of the column name |
| FIX-06 | 77, 90, 116, 137, 139, 159, 305 (lmplot / violinplot / regplot); 143 (PairGrid); 265 (FacetGrid) | positional `x, y` (and `data`); `size = n` | keyword `x = …, y = …` (`data = data` in 90); `height = n` | `TypeError: … got multiple values for argument 'data'` / `got an unexpected keyword argument 'size'` (seaborn ≥ 0.12) |
| FIX-07 | 84, 128, 149, 173 | `df.corr()` | `df.corr(numeric_only = True)` | `ValueError: could not convert string to float: 'ID_279628684'`. pandas < 2.0 silently dropped non-numeric columns, and `numeric_only=True` reproduces that |
| FIX-08 | 163 | `ind.drop(columns = 'Target').groupby('idhogar').agg([…, 'std', range_])` | `ind.drop(columns = ['Target', 'Id', 'rez_esc-missing']).groupby(…)` | Two errors, in this order:<br>1. `ValueError: could not convert string to float: 'ID_…'` (the string `Id` column);<br>2. `TypeError: numpy boolean subtract … is not supported`, which `range_` raises on the bool column `rez_esc-missing`.<br>pandas 0.23 silently dropped any column whose aggregation raised (a "nuisance column"), so dropping both columns explicitly reproduces the 2018 output. Verified against the author's own saved outputs (§5a): 111 correlated columns removed and final shape (10307, 228), both exact matches. |
| FIX-09 | 247 | `plt.plot(selector.grid_scores_)` | `plt.plot(selector.cv_results_['mean_test_score'])` | `AttributeError: 'RFECV' object has no attribute 'grid_scores_'` (removed in sklearn 1.2) |
| FIX-10 | 331 | `plt.cm.get_cmap(base_cmap)` | `plt.get_cmap(base_cmap)` | `AttributeError: module 'matplotlib.cm' has no attribute 'get_cmap'` (removed in matplotlib 3.9) |
| FIX-11 | 116 | `sns.violinplot(…, figsize = (10, 6))` | `figsize` argument removed | `AttributeError: FillBetweenPolyCollection.set() got an unexpected keyword argument 'figsize'`. Old seaborn passed it through and matplotlib ignored it, so it never had an effect |
| FIX-12 | 58 | `plt.annotate(xy = …, s = f"…")` | `plt.annotate(xy = …, text = f"…")` | `TypeError: annotate() missing 1 required positional argument: 'text'` (`s=` removed in matplotlib 3.3) |
| ~~FIX-13~~ | 163 | *withdrawn* | — | An earlier version of this reproduction computed `range_` for bools as XOR. That created 6 features (`rez_esc-missing-*`) that the 2018 run never had: final shape 230 instead of 228. It was replaced by dropping the column in FIX-08. The tag number is kept unused so the other tags stay stable. |
| FIX-14 | 206 | `colors[int(subset['Target'].unique())]` | `colors[int(subset['Target'].unique()[0])]` | `TypeError: only 0-dimensional arrays can be converted to Python scalars` (NumPy 2; raised from callers 207 and 208). The array always has exactly one element |
| FIX-15 | 314 | `.plot.hist(normed = True, …)` (×2) | `.plot.hist(density = True, …)` | `AttributeError: Rectangle.set() got an unexpected keyword argument 'normed'` (removed in matplotlib 3.1) |

### 3.3 Seeds (SEED): all `10`, the value the author already uses everywhere else

| Tag | Orig cell | Change | Why |
|---|---|---|---|
| SEED-01 | 2 | `np.random.seed(10)` after `import numpy as np` | Global NumPy RNG: seaborn's jitter and bootstrap CIs, and any other use of the global RNG |
| SEED-02 | 259 (`model_gbm`) | `StratifiedKFold(n_splits = nfolds, shuffle = True, random_state = 10)` | Was shuffled **without** a seed, so every GBM CV score and submission changed from run to run |
| SEED-03 | 292 (`objective`) | Same as SEED-02 | Same reason, for every hyperopt trial |
| SEED-04 | 295 | `sample(space, rng = np.random.default_rng(10))` | The printed example draw from the search space |
| SEED-05 | 300 | `fmin(…, rstate = np.random.default_rng(10))` | The TPE search itself, which decides which 100 hyperparameter sets get tried |
| SEED-06 | 212 | `LinearSVC(random_state = 10, …)` | The dual coordinate descent shuffles |
| SEED-07 | 216 | `MLPClassifier(…, random_state = 10, …)` | Weight init and batch shuffling |
| SEED-08 | 329 | `random_state = 10` on `UMAP`, `PCA`, `FastICA`, `TSNE` | All four are stochastic. Their outputs become features for the DR model (orig 335) |
| SEED-09 | 344, 352 | `RandomForestClassifier(…, n_estimators=10, random_state = 10)` | The trees that are exported and drawn (`estimators_[5]`) |

**Already seeded by the author** (unchanged):
- the RFs in 198, 226, 236 and 243;
- `ExtraTrees` in 224;
- `train_test_split` and its LGBM in 319;
- the `LGBMClassifier` inside `model_gbm` (259).

**Deliberately not seeded:** the `LGBMClassifier` inside `objective` (292).
- It passes no `random_state`, so LightGBM 2.2.2 uses its fixed C++ default seeds. It is already deterministic.
- Adding `random_state` would *change* the seeds it uses and move the results away from the author's.

### 3.4 Old defaults pinned (PIN): defaults that changed silently, so the code ran but gave different output

Checked against the sklearn 0.19 / pandas 0.23 documentation that was current when the kernel was written (mid-2018).

| Tag | Orig cell | Change | 2018 behaviour → today's behaviour |
|---|---|---|---|
| PIN-01 | 212 | `LinearSVC(…, dual = True)` | `dual=True` → `'auto'` (sklearn 1.5) |
| PIN-02 | 216 | `MLPClassifier(…, n_iter_no_change = 2)` | Early-stopping patience was fixed at 2 epochs in 0.19 → became a parameter with default 10 (0.20) |
| PIN-03 | 329 | `PCA(…, svd_solver = 'randomized')` | 0.19's `'auto'` chose `randomized` when `max(X.shape) > 500` and `n_components < 0.8·min(X.shape)`, which is true here. The current `'auto'` (1.5) chooses `covariance_eigh` for this shape |
| PIN-03 | 329 | `FastICA(…, whiten = 'arbitrary-variance')` | `whiten=True` → `'unit-variance'` (1.3). `'arbitrary-variance'` is the old `True` |
| PIN-03 | 329 | `TSNE(…, init = 'random', learning_rate = 200.0)` | `init='random'`, `learning_rate=200` → `'pca'` and `'auto'` (1.2) |
| PIN-04 | 108 | `rename(columns = {'proportion': 'Normalized Count'})` (was `{'Target': …}`) | Same `value_counts` rename as FIX-05. The original ran without error, but the column was silently left as `proportion`, so the plot labels came out wrong |
| PIN-05 | 259 (`model_gbm` default params) | add `'subsample_freq': 1` | **LightGBM sklearn default `subsample_freq` 1 → 0 in v2.1.2** (June 2018). The author sets `'subsample': 0.54` but not the frequency, so in his version (≤ 2.1.1; he committed on 2018-08-20, before 2.2.0) bagging ran every round, and from 2.1.2 on bagging is silently **off**. Found by comparing with the author's saved outputs (§5a): the 5-fold baseline was 0.4455 for the author against ours, which averaged 0.4175 over 10 split seeds (range 0.411–0.428). On identical folds, 2.2.2 + PIN-05 reproduces 2.1.1 within 0.0001 (5-fold mean 0.4342 vs 0.4341; 2 of 5 folds identical to every digit). Only `model_gbm`'s default params are affected: `objective`, `best_hyp` and cell 319 set `subsample_freq` explicitly. |

**Checked and left alone.** Every `RandomForestClassifier` and `ExtraTreesClassifier` sets `n_estimators` explicitly, so the sklearn 0.22 default change from 10 to 100 does not matter. `cross_val_score` and `RFECV` set `cv` explicitly. LightGBM defaults are unchanged because the version is pinned.

### 3.5 Expected to break but did not, so not changed
- `np.bool` (cells 84, 149, 168, 239): removed in NumPy 1.24 but **re-added** in NumPy 2.0, so it works.
- `ast.literal_eval` on the hyperparameters saved to CSV (306): works. The dict is written with plain Python floats.
- `int(Series)` in cell 33: only a `FutureWarning`.
- LightGBM `early_stopping_rounds` / `verbose` → callbacks: not needed with LightGBM 2.2.2.

**Minimality check.** 40 of the 356 original cells differ from the original, and every one of them carries at least one tag (checked by script). No cell was added, removed or reordered except the two header cells.

## 4. Differences from 2018 that cannot be removed (logged, not changed)
- **Plots look different.** seaborn 0.13 has a new KDE implementation, new default styles and colours, and new violin and lmplot rendering. This is visual only.
- **Displayed `value_counts` headers** (cells 100, 184) now read `count` instead of the column name. They are display only, and nothing downstream uses them.
- **Fold assignment, unshuffled.** sklearn 0.22 also changed how **unshuffled** `StratifiedKFold` assigns rows. That is what `cross_val_score(cv = 10)` (cells 198, 211) and `RFECV(cv = 3)` use. So even deterministic models get slightly different CV scores.
  - *Proof:* re-scoring GaussianNB on our `train_set` with a re-implementation of the 0.19 fold assignment gives **0.17935 (std 0.03867)**, exactly the author's output. Today's folds give 0.18451.
  - This also proves that our features and labels are identical to the author's.
  - Restoring the old folds would mean adding a custom CV splitter to the notebook. That is more than a minimal change, so it was **not** done.
- **Random forest and liblinear internals** (sklearn 0.19 → 1.7): even with the same seed and the same 2018 folds, RF gives 0.3474 against the author's 0.3425, and LinearSVC 0.2835 against 0.2840. These come from implementation changes inside sklearn that code edits can't undo.
- **Fold assignment, shuffled.** sklearn ≥ 0.22 also changed how `StratifiedKFold(shuffle=True)` assigns rows, and the author never seeded it. The 2018 folds are therefore unrecoverable, and our seeded folds are one valid draw. How much this matters: the author's own notebook ran the *same* default GBM twice with fresh random folds, and the score moved by 0.004 (5-fold: 0.4455 → 0.4415) and 0.009 (10-fold: 0.4527 → 0.4436).
- **PCA sign convention** (`svd_flip`, sklearn 1.5): component signs may be flipped. Trees are unaffected.
- **Implementation changes in UMAP (0.3 → 0.6) and hyperopt TPE (0.1 → 0.3).** Seeded runs are reproducible, but they will not match 2018 draws.
- **LightGBM version.** The author's exact version is unknown, but it was ≤ 2.1.2, because 2.2.0 came out on 2018-09-18, after his 2018-08-20 commit. Tests on identical data and folds (LightGBM 2.0.12, 2.1.1 and 2.1.2 built from source):
  - 2.1.2 and 2.2.2 give **identical** results, to every digit and in every fold.
  - 2.1.1 differs, mostly because of the `subsample_freq` default (pinned by PIN-05) and slightly because of other internal changes in 2.1.2 (up to about 0.005 per fold).
  - 2.0.x also stops early on the custom F1 **alone**, because a callable `eval_metric` replaced `multi_logloss` there. From 2.1 on, both are watched. We can't tell whether the author ran 2.0.x or 2.1.x, and this was not pinned.
- **Python version:** 3.14 locally, 3.12 on Colab. No dependence on it is expected.

## 5. Results

Test labels are not public, so leaderboard scores cannot be checked locally. The five submission files are written to the working folder.

### 5a. Reproduced vs the author's own saved outputs

**Source of the author's outputs.** Kaggle's kernel page cannot be fetched as text: it is a JavaScript shell. The author published the same notebook *with outputs* at <https://github.com/WillKoehrsen/data-science-for-good/blob/master/costa-rican-poverty/A%20Complete%20Walkthrough.ipynb>.
- It was committed on 2018-08-20 and run locally (it reads `data/train.csv`) on Python 3.6.4.
- All 356 cells are **identical** to our `will_solution.ipynb` except the data-path line in cell 4.
- 132 of its 199 code cells have saved outputs. The `%%capture` cells don't.
- These are the author's local outputs. The Kaggle run behind the 0.42736 private score is a different execution, with different unseeded folds.

**Cell-by-cell result.** The text outputs of the 132 cells were compared automatically. Pandas 2 display differences (`Name: count` vs `Name: Target`, an extra index-name line, where `...` truncation falls) were treated as equal. The rows below are the ones that carry results.

| Orig cell | Quantity | Author (2018) | Reproduced | Note |
|---|---|---|---|---|
| 0–162 | All data-cleaning outputs (counts, missing values, shapes, value counts) | — | **identical** | |
| 168 | Correlated aggregate columns removed | 111 | **111** | Matches only with the corrected FIX-08 |
| 170 | Final feature matrix | (10307, 228) | **(10307, 228)** | |
| 204 | Features for 95% of RF importance | 132 | **132** | |
| 240 | `train_set` after correlation drop | (2973, 222) | **(2973, 222)** | |
| 198 | RF 10-fold CV F1 | 0.3425 ± 0.032 | 0.3400 ± 0.045 | sklearn fold and forest changes (§4) |
| 212 | LinearSVC | 0.2840 | 0.2855 | |
| 214 | GaussianNB | 0.1794 | 0.1845 | 0.17935, exact, with 2018 folds (§4) |
| 216 | MLP | 0.3019 | 0.3220 | Largest baseline gap, about 1 SE |
| 218 | LDA | 0.3222 | 0.3179 | |
| 220 | Ridge | 0.2790 | 0.2780 | |
| 222 | kNN-5 / 10 / 20 | 0.3508 / 0.3215 / 0.3104 | 0.3477 / 0.3199 / 0.3072 | |
| 224 | ExtraTrees | 0.3222 | 0.3220 | |
| 247 | RFECV `n_features_` | 63 | 88 | The RFECV curve is flat, so the argmax is unstable |
| 253 | RF on selected features | 0.3628 | 0.3490 | Follows from the different feature subset |
| 261 | GBM 5-fold (default params) | 0.4455 ± 0.018 | **0.4342** ± 0.016 | Was 0.4177 before PIN-05 |
| 271 (`model_results`) | GBM 5-fold, second call | 0.4415 ± 0.012 | 0.4342 ± 0.016 | Author's folds were re-drawn; ours are seeded |
| 274 | GBM 5-fold, selected features | 0.4432 ± 0.013 | **0.4420** ± 0.018 | |
| 278 | GBM 10-fold | 0.4527 ± 0.035 | **0.4516** ± 0.028 | |
| 280 / 307 | GBM 10-fold, selected (`GBM_OPT_10Fold_SEL`) | 0.4497 ± 0.018 | 0.4529 ± 0.031 | |
| 308 | `GBM_OPT_10Fold` (same model as 278) | 0.4436 ± 0.021 | 0.4516 ± 0.028 | |
| 304 | Best hyperopt trial | 0.4484 ± 0.013 (iter 70) | **0.4477** ± 0.024 (iter 96) | Different search path; same best score |
| 306 | `best_hyp` | dart, lr 0.134, 18 leaves, … | dart, lr 0.053, 22 leaves, … | Unseeded TPE in 2018, so it can't match |
| 316 | Test predictions per class (4/2/3/1) | 4268 / 1421 / 1052 / 611 | 4275 / 1385 / 1079 / 613 | |
| 321 | Hold-out F1 (`best_hyp` LGBM) | 0.4075 | **0.4117** | |

**Are the differences significant?** Some yardsticks:
- A 10-fold CV mean has a standard error of about the fold std divided by √10, roughly 0.010–0.015 here.
- The author's own notebook shows the fold noise directly. The identical default GBM scored 0.4527 and then 0.4436 (10-fold), and 0.4455 and then 0.4415 (5-fold), only because the unseeded folds changed between calls.

What falls inside that noise:
- Every baseline difference is at most 0.005, apart from MLP (+0.020, about 1 SE).
- RF on the selected features (−0.014, about 1 SE).
- After PIN-05, every GBM difference: −0.011, −0.001, −0.001, +0.003 and +0.008 against the author's matching rows. That is inside the 0.004–0.009 swing the author's own reruns show.
- The best hyperopt trial (−0.0007) and the hold-out F1 (+0.004).

None of these is significant. The one difference that *was* significant came before PIN-05: the GBM was 0.02–0.03 low, and the author's value lay outside our 10-seed range of 0.411–0.428. It was caused by LightGBM's `subsample_freq` default and is fixed (§3.4).

**Conclusions are unchanged.**
- GBM is clearly best (about 0.43–0.45 CV).
- kNN-5 and RF follow (about 0.34–0.35), and GaussianNB is worst.
- Tuning reaches a best CV of about 0.448.
- The hold-out F1 is about 0.41.
- The dimensionality-reduction features don't help (0.397 < 0.45), which matches the author's own conclusion in md 339.

### 5b. Against the claims in the notebook text and `will_solution_stats.txt`

| Quantity | Author | Reproduced |
|---|---|---|
| RF baseline, 10-fold CV macro F1 (orig 198) | "best macro F1 of 0.35" (md 209) | **0.340** (std 0.045) |
| RF submission public LB (orig 237) | **0.370** | n/a (`rf_submission.csv` written) |
| Kernel private LB score | **0.42736** | n/a. Best GBM CV is 0.453 |

### 5c. Full `model_results` (final run)

CV macro F1. `_SEL` means the 88 RFECV-selected features.

| Model | CV mean | CV std | Folds |
|---|---|---|---|
| GNB | 0.1845 | 0.0366 | 10 |
| RIDGE | 0.2780 | 0.0342 | 10 |
| LSVC | 0.2855 | 0.0399 | 10 |
| knn-20 | 0.3072 | 0.0476 | 10 |
| LDA | 0.3179 | 0.0620 | 10 |
| knn-10 | 0.3199 | 0.0321 | 10 |
| MLP | 0.3220 | 0.0544 | 10 |
| EXT | 0.3220 | 0.0439 | 10 |
| RF | 0.3400 | 0.0450 | 10 |
| knn-5 | 0.3477 | 0.0335 | 10 |
| RF-SEL | 0.3490 | 0.0475 | 10 |
| GBM_OPT_10Fold_DR | 0.3974 | 0.0383 | 10 |
| GBM | 0.4342 | 0.0164 | 5 |
| GBM_SEL | 0.4420 | 0.0180 | 5 |
| GBM_10Fold | 0.4516 | 0.0278 | 10 |
| GBM_OPT_10Fold ⚠ | 0.4516 | 0.0278 | 10 |
| GBM_OPT_10Fold_SEL ⚠ | 0.4529 | 0.0312 | 10 |
| **GBM_10Fold_SEL** (best) | **0.4529** | 0.0312 | 10 |

⚠ These rows equal the non-"OPT" rows exactly; see §7 item 2.

*How these were obtained.* Most of these values are printed directly in the notebook. Three rows (GBM_SEL, GBM_OPT_10Fold_DR and the final sort) are stored only inside `%%capture` cells and in a bar chart. To read them, a scratch copy was re-run with the 32-minute search replaced by run A's saved `optimization.csv`, and `print(model_results)` was added at the end. That run reproduced all 5 submission files byte-for-byte, so it is the same computation.

**`best_hyp`** (orig 306):
```python
{'boosting_type': 'dart', 'colsample_bytree': 0.653186700689023, 'learning_rate': 0.052535540582575146,
 'limit_max_depth': False, 'max_depth': -1, 'min_child_samples': 10, 'num_leaves': 22,
 'reg_alpha': 0.5449618051870463, 'reg_lambda': 0.1902881420730595, 'subsample_for_bin': 54000,
 'drop_rate': 0.2735228234116407, 'subsample': 0.5576763179655888, 'subsample_freq': 9, 'n_estimators': 140}
```
Best trial: iteration 96, CV loss 0.5523, so F1 0.4477 (std 0.024).

## 6. Determinism check
- **The final notebook was executed twice in fresh kernels.**
  1. *Run A* is the saved notebook: 3286 s, 0 errors.
  2. A *results run* with the same notebook, with the search cell skipped and run A's `optimization.csv` reused.

  All 5 submission CSVs (`rf_submission`, `gbm_baseline`, `gbm_10fold`, `gmb_10fold_selected`, `gbm_opt_10fold_dr`) came out **byte-identical** in both.
- **The previous build was checked with two full runs** (runs A and B in separate fresh kernels and folders). That build was identical except for PIN-05.
  - All text outputs were identical, except the wall-clock `runtime` column in orig cell 304.
  - All 5 submission CSVs and both tree `.dot`/`.png` files were byte-identical.
  - `optimization.csv` was identical apart from `runtime`.
  - `trials.json` differed only by a memory address, because the author saves `str(trials)`.

  The build before that, with the old FIX-13, passed the same two-run check.
- **A second full run of the final build was stopped part-way** at the user's request to save time. PIN-05 only adds a fixed parameter value, and the hyperparameter search (unaffected by PIN-05) was already verified twice, so the risk is low. Running it again later is optional.

## 7. Issues in the original noticed while reproducing (not changed; for later phases)
1. **`%%capture` hides exceptions.** In cells 261, 271, 274, 278, 280, 300, 307, 308 and 335 a crash shows no traceback and Jupyter reports success. Only later `NameError`s give it away. Anyone editing these cells should temporarily remove `%%capture`.
2. **The "optimized" GBM rows aren't optimized.** Cells 307 and 308 call `model_gbm` **without `hyp = best_hyp`**, so `GBM_OPT_10Fold` and `GBM_OPT_10Fold_SEL` re-run the default model. In our seeded run their CV scores exactly equal `GBM_10Fold` and `GBM_10Fold_SEL` (0.451636 / 0.452900). In the author's unseeded run they differ only by fold noise (0.4436 vs 0.4527). Only cell 335 (`GBM_OPT_10Fold_DR`) actually uses `best_hyp`.
3. **`limit_max_depth` reaches LightGBM.** This search-space helper key stays in `best_hyp` and is passed to LightGBM in 319 and 335. LightGBM warns `Unknown parameter: limit_max_depth` and ignores it, so the results are unaffected.
4. **The `objective` LightGBM model has no `random_state`.** It relies on LightGBM's built-in default seeds (see §3.3).
5. **The private score's source is unclear.** It is not clear which of the kernel's five submission files the 0.42736 private score belongs to. This matters for P1's open question of which model counts as "the ADS".
