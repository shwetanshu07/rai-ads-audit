# Project Plan: Audit of a Poverty-Level Prediction ADS

CS-GY 6973 Responsible AI, Fall 2026. Team: Michael Blanchette, Shwetanshu Raj.
Plan written 2026-11-13, revised 2026-11-14 (LIME lab and the two proposal papers added). Sources: `docs/project_instructions.pdf`, `docs/project_proposal.tex`, `docs/kaggle_overview.txt`, `docs/dataset_description.txt`, `will_solution.ipynb`, `labs/lab_1..8.ipynb`.

Papers, cited below by these tags:
- **Paper 1** = Dietrich, Malerba & Gassmann (2024), "Predicting social assistance beneficiaries: On the social welfare damage of data biases", *Data & Policy* 6:e3 (proposal ref [3]; `docs/predicting-social-assistance-beneficiaries.pdf`).
- **Paper 2** = Goodman et al. (2025), "Equitable AI: Exploring the role of gender in poverty estimation models using geospatial data", *PLoS One* 20(9):e0332193 (proposal ref [4]; `docs/equitable-ai-exploring-role-of-gender.pdf`).

Paper-derived items are optional extras; the course doesn't require them. Each one carries a **Priority** line: **Keep** (cheap or needed to justify claims), **Optional** (could reveal something; do it if time allows), **Cut first** (drop if time is short).

---

## 1. Project summary

**The ADS.** The Inter-American Development Bank (IDB) ran a Kaggle competition to improve the Proxy Means Test (PMT): instead of asking poor families for income records, it predicts a household's need from things you can observe, like wall, floor and roof materials, assets, education and household composition. Each household gets one of four labels: 1 = extreme poverty, 2 = moderate poverty, 3 = vulnerable, 4 = non-vulnerable. The metric is macro F1, and only heads of household are scored. The decisions decide which households receive social aid.

**What we audit.** Will Koehrsen's Kaggle kernel "A Complete Introduction and Walkthrough" (`will_solution.ipynb`). The pipeline:
- Fix inconsistent labels: every member takes the head's label (`parentesco1 == 1`). Households without a head are dropped from training.
- Domain-based imputation: `v18q1` → 0, `v2a1` → 0 for owners, and `rez_esc` rules, each with a missing-value flag.
- Engineer household features (`walls+roof+floor`, `warning`, `bonus`, per-capita ratios, `female-head`).
- Aggregate individual rows to household level (min/max/sum/count/std/range).
- Drop features with correlation above 0.95.
- Median imputation and MinMax scaling.
- RFECV feature selection with a Random Forest.
- LightGBM with `class_weight='balanced'` and early stopping on macro F1, under stratified 5- or 10-fold CV, averaging fold probabilities.

The output is a class label (1–4) plus a probability per class.

**What the course requires.** A team-of-two audit of a finished ADS, with code and data sources cited prominently. Deliverables:
- Draft report (PDF, LaTeX) plus Colab notebook, due **Nov 24, 11:59pm ET**. It must fill in the "Background" and "Input and Output" sections and give a detailed plan for the rest.
- Final report (≤10 pages plus optional appendix), Colab notebook(s), slides (PDF), 5-minute video (not sped up), and an individual contributions document from each partner, all due **Dec 15, 11:59pm ET**.

No late days are allowed. Grading: proposal 2 (already submitted), part 1 presentation 3, part 1 report 5, final report 10.

---

## 2. Requirements checklist

| # | Requirement (from project_instructions.pdf) | Satisfied by phase(s) |
|---|---|---|
| R1 | Cite sources of code and data prominently | P2, P5, P11, P12 |
| R2 | Colab notebook(s) supporting the computation (draft and final) | P1, P3, P5, P6–P10 (incl. P7b, P8b) |
| R3 | Draft: fill in **Background** (1a purpose/goals, 1b trade-offs between goals) | P2, P5 |
| R4 | Draft: fill in **Input and Output** (2a data and how it was collected; 2b per-feature type, missingness, distribution, pairwise correlations, other profiling; 2c output type and interpretation) | P3, P5 |
| R5 | Draft: detailed plan for the remaining sections, and refer to the audited ADS | P4, P5 |
| R6 | 3a: data cleaning and pre-processing | P1, P6 |
| R7 | 3b: high-level implementation | P1, P6 |
| R8 | 3c: how the ADS was validated and whether it meets its goals | P6 |
| R9 | 4a: accuracy across subpopulations with justified accuracy metrics | P4, P7, P7b |
| R10 | 4b: fairness with justified fairness metrics | P4, P8, P8b |
| R11 | 4c: additional methods (stability, robustness, difficult or important examples), justified | P7b, P9, P10 |
| R12 | 5a–5d: data appropriateness; robust, accurate and fair?; stakeholders; deploy in public sector or industry?; recommended improvements | P8b, P11 |
| R13 | Final report ≤10 pages plus optional appendix, PDF via LaTeX | P11 |
| R14 | Slides (PDF) and 5-minute video, not sped up | P12 |
| R15 | Individual project-contributions document (one per partner) | P12 |
| R16 | Both partners submit identical deliverables on Brightspace, no late days | P5, P12 |
| R17 | Plots must be informative and support the analysis | P3, P7–P10 |

---

## 3. Lab relevance overview

| Lab | Topic | Relevant? | How we would use it |
|---|---|---|---|
| 1 | ProPublica's COMPAS analysis: pandas profiling, distribution plots by group, crosstabs, statsmodels logistic regression with odds ratios, FPR/FNR from crosstabs | Partly | Reuse the "profile, preprocess, profile again" pattern and group-wise distributions and crosstabs (e.g. female head × Target, region × Target) for Input/Output. Reuse its FPR/FNR-by-group logic for exclusion and inclusion error. The dataset itself (COMPAS) is excluded by the rules; only the methods carry over. |
| 2 | Fairlearn detection on ACS Income: MetricFrame (accuracy, selection rate, FNR, FPR), demographic parity difference and ratio, majority-class baseline per group, "blind" model, 10 random splits with boxplots | Yes | MetricFrame for group metrics in 4a/4b; per-group baselines; a "blind" retrain without `female-head` and its proxies (fairness through unawareness); the repeated-split boxplot pattern to show how much group metrics vary, reused for the repeated balanced-retraining runs in P7b. |
| 3 | Fairlearn mitigation: CorrelationRemover, GridSearch/ExponentiatedGradient (reductions), ThresholdOptimizer | Partly | Not required by the report and not promised in the proposal. Useful for framing the accuracy–fairness trade-off (1b, 5b), and optionally for a small mitigation test to back the recommendations (P11). These Fairlearn methods target binary tasks, so they would only apply to a binarized poor/not-poor version. |
| 4 | Data cleaning and profiling (NYC restaurant inspections): value counts, impossible values, `test_dependency` functional-dependency check, finding the unique identifier and the right level of analysis, documented judgement calls, missingness that means something | Yes | Data-quality part of 2b: check individual vs household level (`Id` vs `idhogar`), check that household variables are constant within `idhogar`, check redundancy (`hhsize`/`tamhog`/`hogar_total`/`r4t3`), check `edjefe`/`edjefa` against the head's `escolari` and sex, check `area1` vs `area2`, and assess the author's imputation choices. |
| 5 | SQL with DuckDB on COMPAS: GROUP BY base rates, `SUM(CASE WHEN …)` for TP/FP/FN/TN, calibration by score bin, HAVING minimum group size, JOIN | Partly | Patterns for group tables (base rate, FPR, FNR, PPV side by side) and calibration by probability bin. The "HAVING n ≥ threshold" idea becomes our minimum-group-size rule. Can be done in pandas instead; DuckDB is optional. |
| 6 | Virny on ACS Income: bootstrap-based stability and uncertainty metrics per group (Label_Stability, Std, IQR, aleatoric/epistemic uncertainty), disparity metrics (Equalized_Odds_FPR/FNR, Disparate_Impact, Statistical_Parity_Difference, Accuracy_Difference), intersectional groups, querying results with DuckDB | Partly | Main tool for 4c stability and uncertainty, plus a cross-check of 4b disparity metrics, including an intersectional group (e.g. female head & rural). Caveats: Virny uses its own train/test split and bootstrap rather than CV; the lab only shows binary tasks; LightGBM must be passed in as a sklearn-style estimator. |
| 7 | SHAP on an IMDB TF-IDF logistic regression: LinearExplainer (interventional), beeswarm summary plot, dependence plots, force plots, additivity check (baseline + ΣSHAP = model output) | Yes | The proposal promises SHAP, so this is the main explanation method. Reuse the global (summary), feature-level (dependence) and local (force plot plus additivity check) workflow. Needs a TreeExplainer for multiclass LightGBM, which the lab doesn't cover. The LIME lab (8/9) serves as a cross-check on the same households. Note on "incomplete": the copy in `labs/` ends after TODO 2, with TODOs 1 and 2 answered. I found no unfinished code cells, so whatever is missing is a section not present in this copy. Its evident intent is explaining a model globally and per prediction; no results are assumed beyond what the file contains. |
| 8/9 | LIME on Adult income (`labs/lab_8.ipynb`, titled "Lab 9: LIME"): XGBoost built-in importance (split count vs gain) as a "before LIME" baseline; `LimeTabularExplainer` + `explain_instance` (top-5 weighted features per prediction, through a `predict_proba` wrapper); `SubmodularPick` for representative examples. Only 2 of 27 code cells were ever run, so it has no saved results. | Partly | A secondary explanation method next to SHAP. (1) Local LIME explanations of the same misclassified poor households SHAP explains, as an agreement check (P10). (2) The split-vs-gain lesson, applied to the author's own LightGBM importance plots, which he reads as "education reigns supreme" (P10). (3) A corrected submodular pick to choose representative households for the video (P12). Caveats: the lab's submodular pick indexes the training set but explains test rows (bug); our one-hot families (walls, floor, roof, region) must be regrouped into single categorical columns; LIME is random, so it needs fixed seeds and repeated runs. It fits nowhere in P1–P9 or P11. |

---

## 4. Phase-by-phase plan

### Deadline 1: Draft report + Colab (Nov 24, 11:59pm ET)

#### P1. Set up Colab and reproduce the ADS
- **Goal:** A Colab notebook that runs Koehrsen's pipeline end-to-end on `data/train.csv`/`data/test.csv` with fixed seeds.
- **Why:** The proposal requirement "able to run the code" and R2. Every later phase depends on working predictions.
- **What to do:**
  - Port deprecated APIs: `sklearn.preprocessing.Imputer` → `SimpleImputer`; `DataFrame.append` → `pd.concat`; `np.bool` → `bool`; `grid_scores_` → `cv_results_`; LightGBM `early_stopping_rounds`/`verbose` → callbacks; `hist(normed=)` → `density=`; seaborn positional arguments.
  - Fix data paths.
  - Set `random_state` on `StratifiedKFold`. It currently shuffles with no seed.
  - Log every code change.
  - Wrap the feature engineering as one function from raw individual rows to the household feature matrix, so P7b and P9 can re-run it on modified data.
    - *Priority: Keep only if P7b or the P9 household-size test stays.*
  - Record the CV macro F1 we get next to the author's own claims: RF CV about 0.35 and leaderboard 0.370 (cells 209, 237); private score 0.42736 (`will_solution_stats.txt`).
  - Pin down which model counts as "the ADS" (see Open Questions).
- **From the labs:** None. This is about the solution's own code.
- **New work beyond the labs:** Porting the code to current library versions, plus a written changelog.
- **Output:** A runnable audit notebook (section "Reproduction") and a reproduction note listing the changes and the scores we got.
- **Deadline:** Nov 16

#### P2. Background research and Background section
- **Goal:** Write report Section 1: the PMT's purpose and the IDB's stated goals; trade-offs between goals.
- **Why:** R3, which is required in the draft.
- **What to do:**
  - Summarize the goals from `kaggle_overview.txt`: target aid to the poorest; improve PMT accuracy "as the region's population grows and poverty declines"; reuse in other countries.
  - Discuss trade-offs:
    - Macro F1 (equal weight per class) vs the real costs of exclusion error (missed poor households) and inclusion error (aid going to the non-poor).
    - Accuracy vs interpretability and auditability of a PMT.
    - The author's own remark that macro F1 is an odd fit for imbalanced classes (cell 23).
  - Position the audit using the proposal's two papers:
    - Paper 1: when the data are biased, the welfare losses from targeting errors are underestimated, and the hidden losses fall more on smaller households. PMTs are also opaque: of 11 East-African PMT programmes reviewed, only 2 published their weights.
    - Paper 2: poverty models trained on female-headed households were less accurate (R² 0.75 vs 0.85), and about half of that gap traced to the smaller sample of female-headed households.
    - *Priority: Keep (writing only).*
- **From the labs:** Lab 3's accuracy–fairness trade-off discussion (GridSearch dominant models) frames 1b. Lab 1's discussion of false-positive vs false-negative harms carries over to exclusion vs inclusion error.
- **New work beyond the labs:** A short literature read (proposal refs [3], [4]; the reading list, e.g. Raji et al. 2020).
- **Output:** Draft Section 1 (about 1 page), with citations.
- **Deadline:** Nov 18

#### P3. Input and Output analysis (data profiling and data quality)
- **Goal:** Write report Section 2.
- **Why:** R4 and R17. Required in the draft and must be backed by the Colab notebook.
- **What to do:**
  - 2a: Describe the data. It is individual-level rows grouped into households by `idhogar`, 142/143 columns (`dataset_description.txt`, `codebook.csv`), and only heads are labelled and scored. Say what is and isn't documented about how it was collected.
  - 2b: Build a per-feature profile table (type, % missing, distribution), grouped by feature family (walls/floor/roof one-hots, assets, education, demographics, region/area). The full table goes in the appendix.
  - 2b: Missingness analysis for `v2a1`, `v18q1`, `rez_esc`, `meaneduc`, including whether missingness relates to Target.
  - 2b: Pairwise correlations, reusing the author's 0.95 redundancy finding and his heatmap.
  - 2b: Label consistency within households, and households without a head.
  - 2b: Distributions of the candidate sensitive and proxy attributes (head's sex and age, urban/rural, region, household size, disability) by Target.
  - 2b: Compare how common each asset and housing feature is by head's sex, with significance tests: e.g. `computer`, `refrig`, `v18q`, `television`, `mobilephone`, wall/floor/roof materials, `tipovivi*`. This copies Paper 2's Table 1, which found large gender gaps in asset ownership. Features with big gaps are candidate gender proxies and feed the blind check in P8. (from Paper 2)
    - *Priority: Optional, likely keep (low cost; makes P8's blind check better targeted).*
  - 2c: The output is a class label from the argmax of fold-averaged probabilities; the max probability is the "confidence". Explain how to read it and what happens to households without a head (filled with 4, cells 234 and 259).
- **From the labs:**
  - Lab 4: profiling, `test_dependency` for functional dependencies (household variables constant within `idhogar`; `edjefe`/`edjefa` vs head's `escolari`/`female`), level-of-analysis reasoning, judging imputations ("missing data shouldn't always be imputed").
  - Lab 1: group distributions and crosstabs.
  - Lab 2: target distribution by group and pairwise correlation heatmap.
  - Lab 5 (optional): base rates by group.
- **New work beyond the labs:** Household-level consistency checks specific to this dataset (individual-to-household aggregation, label conflicts, headless households). Label conflicts within a household are exactly the kind of "inconsistent answers from individuals in the same household" that Paper 1 lists as a source of label bias, so the report should present them that way. The gender-gap significance tests (from Paper 2). *Priority of the label-conflict framing: Keep (writing only).*
- **Output:** Draft Section 2 (about 2–3 pages), the profiling table, 4–6 figures, and the notebook section "Input & Output".
- **Deadline:** Nov 20

#### P4. Detailed plan for the remaining sections
- **Goal:** The "detailed plan for the other sections" the draft must contain.
- **Why:** R5. It also fixes the metric and group choices that P7–P10 run on.
- **What to do:**
  - Fix the unit of analysis: households, using the head's label.
  - Fix the evaluation set: out-of-fold predictions on labelled households, since test.csv has no labels.
  - Choose the groups: head sex, head age bands, urban/rural, region, household-size bins, disability present, and one intersection (e.g. female head × rural).
  - Choose the metrics and justify them:
    - Per-class recall/precision/F1 and macro F1 by group.
    - A binarized "poor vs not poor" view giving exclusion error (FNR) and inclusion error (FPR). Report them separately, not just accuracy: Paper 1 shows accuracy doesn't distinguish the two errors or what over-predicting poverty costs. (from Paper 1)
      - *Priority: Keep (citation; the rubric asks us to justify metric choices).*
    - Selection rate.
    - Calibration of predicted probabilities.
  - Set a minimum group size and use bootstrap CIs.
  - Write the 3–5 plans.
- **From the labs:** Lab 2 (MetricFrame metric set), Lab 5 (group-size threshold, base rates, calibration bins), Lab 6 (stability/disparity metric menu), Lab 7 (SHAP workflow).
- **New work beyond the labs:** Mapping the 4-class output onto eligibility (binarization) and justifying it for welfare targeting.
- **Output:** Draft "Plan" section (about 1–1.5 pages) covering Sections 3, 4a–c and 5.
- **Deadline:** Nov 21

#### P5. Draft write-up and submission
- **Goal:** Submit the draft PDF and Colab notebook.
- **Why:** R1, R3–R5, R16. Worth 5 points.
- **What to do:**
  - Assemble the LaTeX draft in Overleaf, naming the audited ADS explicitly and citing the Kaggle competition, kernel and data.
  - Clean the notebook so it runs top to bottom in Colab.
  - Each partner proofreads.
  - Both partners submit identical files on Brightspace.
- **From the labs:** None.
- **Output:** Draft PDF and Colab link/notebook, submitted.
- **Deadline:** Nov 23 (Nov 24 is buffer)

### Deadline 2: Final report, slides, video (Dec 15, 11:59pm ET)

#### P6. Implementation and validation (Section 3), plus out-of-fold predictions
- **Goal:** Explain the pipeline at a high level and critically assess how it was validated. Produce the out-of-fold predictions every later phase uses.
- **Why:** R6–R8. P7–P10 need OOF predictions, and the current `model_gbm` returns only averaged test predictions.
- **What to do:**
  - Diagram the pipeline (3a/3b).
  - Modify `model_gbm` to store validation-fold probabilities per `idhogar`.
  - 3c: Document the validation weaknesses visible in the code:
    - The imputer and scaler are fit on all training rows before CV (cell 196).
    - Correlation-based dropping and RFECV run on the full training set before CV (cells 239–252), so CV scores are optimistic.
    - Hyperopt tunes on the same data.
    - Folds were unseeded.
    - The "OPT" runs in cells 307/308 never pass `best_hyp`.
    - The final check (cell 319) is a single random 1,000-household split with no stratification.
  - Compare the reported CV with a CV where feature selection happens inside the folds. Use Paper 2's nested cross-validation (tuning only inside the outer training folds) as the reference design. Cite Paper 1's observation that PMT scores are often estimated and validated on the same data, which is the weakness the solution repeats. (from Papers 1 and 2)
    - *Priority: Keep (citation only; the leakage-free CV was already planned).*
  - Fold in draft feedback.
- **From the labs:** Lab 3's train/validation/test discipline (thresholds fit on a separate validation fold) as the reference for good practice. Lab 7's point about fitting the vectorizer on training data only.
- **New work beyond the labs:** OOF collection, and a leakage-free CV comparison to quantify optimism.
- **Output:** Section 3 (about 1.5 pages), a pipeline figure, a table of reported vs leakage-free CV macro F1, and the OOF prediction file.
- **Deadline:** Nov 30

#### P7. Accuracy across subpopulations (4a)
- **Goal:** Show how performance varies by group.
- **Why:** R9 and R17. This is the core claim of the proposal.
- **What to do:**
  - Compute per-group macro F1, per-class recall/precision, and accuracy vs a majority-class baseline per group.
  - Draw normalized confusion matrices per group.
  - Add bootstrap CIs and flag groups below the size threshold.
  - Split each group's error into direction and spread: the mean signed class error (predicted minus true; positive means predicted less poor than they are) and its variance. Paper 2 found that estimates for female-headed households were noisier rather than shifted one way. This check shows whether our ADS systematically under-rates a group's poverty or is just less precise for it, which changes both the fairness reading and the fix. (from Paper 2)
    - *Priority: Keep (low cost, best value of the paper items).*
  - Justify the metrics: macro F1 because it is the official goal; per-class recall because missing extreme or moderate poverty is the costly error.
- **From the labs:** Lab 2 (MetricFrame `by_group`, per-group baselines, grouped bar plots), Lab 1 (crosstab-based rates), Lab 5 (group tables with HAVING-style size filter). The solution's own `plot_confusion_matrix` (cell 323) is reused for the per-group matrices.
- **New work beyond the labs:** Multiclass metrics inside MetricFrame through custom metric functions; bootstrap CIs for small groups.
- **Output:** A group-metrics table, CI plot, per-group confusion matrices, and a signed-error (direction vs spread) table for Section 4a.
- **Deadline:** Dec 3

#### P7b. Is a small-group gap a sample-size effect? (from Paper 2)
- **Priority:** Keep, conditional. It runs only if P7 finds a gap and is the most expensive item, but it's the only test of whether a gap comes from too little training data.
- **Goal:** Test whether a performance gap for female-headed households (or another small group P7 flags) comes from how few of them are in the training data, rather than from the model or the features.
- **Why:** The abstract says "we also want to test whether any gaps come from small group sizes, such as female headed households". P7's bootstrap CIs only say how uncertain a measured gap is. They can't say whether more training data for that group would close it. Paper 2's balancing design answers exactly this question. R9, R11.
- **What to do:**
  - Run only if P7 finds a gap whose CI excludes zero. If not, report that no test was needed.
  - Balanced retraining: inside each CV training fold, randomly drop households from the larger group (e.g. male-headed) until it matches the smaller one, keeping that group's class mix. Retrain and re-score on the same out-of-fold households. Repeat with at least 5 seeds, as Paper 2 did. (from Paper 2)
  - Size-only control: retrain on random subsets of all households shrunk to the same total size, to separate "less data overall" from "fewer female-headed households". (from Paper 2)
  - Report how much of the gap closes under balancing. Paper 2 saw about half its gap close. Also report whether balancing just lowers the larger group's score, as happened in Paper 2.
- **From the labs:** Lab 2 (repeated-split boxplots of group metrics, reused across seeds). Lab 6 (Virny's bootstrap view of variance, for comparison).
- **New work beyond the labs:** The balanced-retraining and size-matched control experiments.
- **Output:** A table and boxplot of female- vs male-headed macro F1 and exclusion error under original, balanced and size-matched training across seeds, plus one sentence answering the abstract's question.
- **Deadline:** Dec 4

#### P8. Fairness analysis (4b)
- **Goal:** Measure disparities with fairness metrics suited to welfare targeting.
- **Why:** R10.
- **What to do:**
  - On the binarized poor/not-poor view: exclusion-error (FNR) parity, inclusion-error (FPR) parity / equalized odds, selection-rate parity (demographic parity difference and ratio), PPV.
  - Calibration of predicted poverty probability by group.
  - Look at base rates side by side with error rates, and discuss why parity metrics conflict when base rates differ.
  - Run the "blind" check: retrain without `female-head`, `female-*` aggregates and `edjefa`/`edjefe` (plus any strong proxies found in P3), then compare.
  - Run a second blind variant without the household-size features (`hhsize`, `tamviv`, `hogar_*`, `r4*`, per-capita ratios), as Paper 1 did. It shows whether smaller households' error rates depend on how the model uses size. (from Paper 1)
    - *Priority: Optional (one extra retrain).*
  - When interpreting any gap, use Paper 1's four possible sources: true base-rate difference, label bias, instability over time, and estimation error. Our data can only measure base rates directly. Label bias can only be hinted at (e.g. households with conflicting labels), and instability over time can't be tested because there's one survey snapshot. The report should say so rather than blame every gap on the model. (from Paper 1)
    - *Priority: Keep (writing only; keeps claims honest).*
  - Justify which metric each stakeholder would care about (households, IDB/government, taxpayers).
- **From the labs:**
  - Lab 2: DP difference and ratio, FNR/FPR via MetricFrame, blind-model comparison.
  - Lab 5: base rate, FPR, FNR and PPV table; calibration by bin.
  - Lab 6: Virny composed disparity metrics (Equalized_Odds_FPR/FNR, Disparate_Impact) as a cross-check.
  - Lab 1: false-positive vs false-negative harm framing.
- **New work beyond the labs:** Calibration curves by group for a multiclass model (one-vs-rest on the poor classes).
- **Output:** Fairness metrics table, error-rate bar charts, calibration plot, and blind-vs-full comparisons (gender features, household-size features) for Section 4b.
- **Deadline:** Dec 5

#### P8b. Welfare-weighted targeting assessment (from Paper 1)
- **Priority:** Cut first. The welfare weights rest on an invented value per class. If time is short, keep only the cheap ordinal-distance table (share of poor households placed 2+ classes too high).
- **Goal:** Measure which groups bear the cost of targeting errors, where missing an extremely poor household counts as worse than missing a moderately poor or vulnerable one, and where the aid budget is fixed.
- **Why:** P8's FNR/FPR count every error the same. Paper 1 shows that equal accuracy can hide very different welfare losses. A more accurate model can even lose more welfare if it over-predicts poverty and so spreads a fixed budget thinner. This turns the abstract's exclusion and inclusion errors into a cost that reflects how poor the missed household is, and gives 5b a stakeholder-relevant number. R10, R12.
- **What to do:**
  - Severity-weighted exclusion error by group: weight each missed poor household by how poor its true class is, using Paper 1's Atkinson-style welfare weights over a range of inequality-aversion values ρ. At ρ = 0 every error counts equally, which reproduces plain FNR. Because our data has class labels, not consumption, use class rank as the welfare proxy and state that limitation. (from Paper 1)
  - Ordinal error distance by group: the share of poor households placed two or more classes too high (e.g. extreme predicted non-vulnerable). These are the most harmful mistakes, and macro F1 doesn't distinguish them.
  - Fixed-budget simulation (from Paper 1): set the budget to one unit for every truly poor household.
    - (a) Poverty-line rule: split the budget among all predicted-poor households, so over-predicting poverty shrinks each transfer.
    - (b) Quota rule: give it to the k households with the highest predicted P(poor), where k is the true number of poor households.
    - Report the welfare loss against perfect targeting, overall and by group.
- **From the labs:** Lab 5 (`SUM(CASE WHEN …)` pattern for weighted error counts by group). Lab 1 (false-negative vs false-positive harm framing).
- **New work beyond the labs:** All of it. No lab covers welfare weighting or budget simulation.
- **Output:** A plot of welfare loss vs ρ by group (head's sex, household size, urban/rural), a severity-weighted exclusion table, and an ordinal-distance table for Sections 4b and 5b.
- **Deadline:** Dec 6

#### P9. Stability, robustness and hard cases (4c, part 1)
- **Goal:** Check whether predictions and group gaps hold up.
- **Why:** R11.
- **What to do:**
  - Measure variance of group metrics across CV seeds and folds.
  - Compute Virny bootstrap label stability and uncertainty by group.
  - Look at performance on difficult or important cases:
    - Low-confidence households.
    - Class 2 vs 3 boundary errors.
    - Households whose labels were inconsistent.
    - Small households (proposal ref [3]).
    - Headless households, which get a default prediction of 4 (non-vulnerable).
  - Household-size sensitivity: add or remove one member in the raw data, re-run the feature pipeline from P1, and measure how often the predicted class flips, for smaller vs larger households. Paper 1 found smaller households' classifications were about twice as sensitive to such changes, and household size is a group in our abstract. (from Paper 1)
    - *Priority: Optional (medium cost; a good 4c robustness item if time allows).*
  - Optionally test sensitivity to the author's imputation choices.
- **From the labs:** Lab 6 (Virny stability/uncertainty and intersectional groups), Lab 2 (repeated-split boxplots), Lab 4 (judgement-call sensitivity mindset).
- **New work beyond the labs:** Hard-case slices specific to this ADS (headless households, inconsistent labels, class boundaries). The household-size perturbation test (from Paper 1).
- **Output:** Stability boxplots, Virny metric table, hard-case table, and a flip-rate-by-household-size table for Section 4c.
- **Deadline:** Dec 8

#### P10. Interpretability with SHAP (4c, part 2)
- **Goal:** Explain what drives predictions overall and for each group, as promised in the proposal.
- **Why:** R11, and it supports the 5b/5c discussion.
- **What to do:**
  - Run TreeExplainer on the fitted LightGBM for the extreme and moderate poverty classes.
  - Make a global beeswarm plot and dependence plots for the top features (education and age aggregates were the author's top features, cells 205 and 273).
  - Compare mean |SHAP| between female- and male-headed households and between urban and rural. Paper 2 did the same kind of per-gender importance comparison (and checked two importance measures agree), which supports this design.
    - *Priority: Keep (citation only; no extra work).*
  - Check how much `female-head`/proxy features contribute.
  - Show force plots for a few misclassified poor households.
  - Explain the same misclassified households with LIME and note where it agrees or disagrees with SHAP.
  - Re-plot the author's LightGBM importances by split count and by gain, and compare both with SHAP. This tests whether his "education reigns supreme" reading (cells 205, 273) depends on the importance type.
  - Run the additivity check.
- **From the labs:**
  - Lab 7: summary, dependence and force plots; the additivity check; the interventional vs observational choice, which matters here because education features are highly correlated.
  - Lab 8/9 (LIME): the `predict_proba` wrapper pattern and `explain_instance` for local cross-checks; its split-vs-gain importance comparison.
- **New work beyond the labs:** Multiclass TreeExplainer; per-group SHAP comparison; regrouping one-hot families into single categorical columns for LIME, with fixed seeds and repeated runs.
- **Output:** 2–3 SHAP figures plus a short interpretation for Section 4c, with extra plots in the appendix.
- **Deadline:** Dec 9

#### P11. Summary, recommendations and final report
- **Goal:** Write Section 5 and finish the ≤10-page report.
- **Why:** R12, R13, R1. Worth 10 points.
- **What to do:**
  - 5a: Was the data appropriate?
  - 5b: Robust, accurate, fair? Which stakeholders would accept which metrics?
  - 5c: Would we deploy it in the public sector or industry?
  - 5d: Recommended improvements to data, processing and validation (e.g. leakage-free validation, reporting by group, revisiting the macro-F1 objective). Back them with the papers' recommendations where our findings support them:
    - Report performance by head's sex routinely, and over-sample female-headed households in surveys if P7b shows a sample-size effect. (from Paper 2)
    - Publish the targeting method and weights, and judge targeting by welfare loss rather than accuracy alone, using P8b. (from Paper 1)
    - *Priority: Keep (writing only; tie each recommendation to whichever results we actually have).*
  - Optional: a small Lab 3 mitigation test on the binarized task to back a recommendation, only if time allows.
  - Trim to 10 pages and move the overflow to the appendix.
- **From the labs:** Lab 3 (optional mitigation evidence; trade-off framing), Lab 2 (takeaway that blindness doesn't remove proxy bias).
- **Output:** Final report PDF.
- **Deadline:** Dec 12

#### P12. Slides, video, contributions document and submission
- **Goal:** Final submission package.
- **Why:** R14–R16.
- **What to do:**
  - Build 5-minute slides from the report's key figures.
  - Rehearse and record at normal speed.
  - Each partner writes their own contributions document.
  - Run the final notebook in Colab.
  - Both partners submit identical files on Brightspace.
- **From the labs:** Lab 8/9 (LIME): a submodular pick, with the lab's index bug fixed and a much larger sample than its 10, can pick 2–3 representative households to walk through in the video.
- **Output:** Slides PDF, video, two contributions documents, final notebook, all submitted.
- **Deadline:** Dec 14 (Dec 15 is buffer)

---

## 5. Timeline summary

| Phase | Target date | Deadline |
|---|---|---|
| P1 Set up Colab and reproduce the ADS | Nov 16 | 1 |
| P2 Background | Nov 18 | 1 |
| P3 Input and Output | Nov 20 | 1 |
| P4 Plan for remaining sections | Nov 21 | 1 |
| P5 Draft write-up and submission | Nov 23 | 1 (due Nov 24) |
| P6 Implementation, validation, OOF predictions | Nov 30 | 2 |
| P7 Accuracy by subpopulation (4a) | Dec 3 | 2 |
| P7b Sample-size test for small-group gaps (from Paper 2; keep, conditional) | Dec 4 | 2 |
| P8 Fairness (4b) | Dec 5 | 2 |
| P8b Welfare-weighted targeting assessment (from Paper 1; cut first) | Dec 6 | 2 |
| P9 Stability, robustness, hard cases (4c) | Dec 8 | 2 |
| P10 SHAP interpretability (4c) | Dec 9 | 2 |
| P11 Summary and final report | Dec 12 | 2 |
| P12 Slides, video, contributions, submission | Dec 14 | 2 (due Dec 15) |

---

## 6. Risks and open questions

1. **Which model is "the ADS"?** The notebook trains many models. The proposal describes "LightGBM with balanced class weights under ten-fold stratified CV" after RFE. But the "GBM_OPT_10Fold(_SEL)" runs (cells 307–308) call `model_gbm` without `hyp=best_hyp`, so they use default hyperparameters. Only the dimension-reduction run (cell 335) uses the tuned parameters. Re-running the 100-trial hyperopt search is also costly. We need to decide which configuration to audit.
2. **What counts as "poor" for exclusion and inclusion error?** The Kaggle overview doesn't say which classes qualify for aid. Is it {1, 2}, or {1, 2, 3}? This choice drives all of P8.
3. **"Part 1 presentation: 3 points."** The grading line lists it, but the deliverables only describe one presentation, due Dec 15. Is there a presentation due with the draft on Nov 24? This needs to be asked on Piazza or of the TA soon.
4. **How the data was collected (2a).** The provided docs don't say which survey, which year, or how households were sampled. We need an external source (e.g. IDB or Kaggle discussion) and shouldn't guess.
5. **The notebook has no saved outputs.** Every number must be regenerated. The scores in `will_solution_stats.txt` (private 0.42736, best 0.42789 "V21") can't be tied to a specific cell or kernel version.
6. **Porting may change results.** The code needs Python 3.6-era library versions. Ported runs will differ somewhat from the author's, so we need to agree on what counts as "reproduced".
7. **Validation leakage in the solution.** Preprocessing, correlation filtering and RFECV are fit on all training data before CV. This is a finding, not a blocker, but it means the author's CV scores are optimistic.
8. **No out-of-fold predictions.** `model_gbm` returns only averaged test predictions, so OOF collection has to be added before any group analysis.
9. **Small groups.** About 3,000 labelled households (proposal), with an imbalanced Target (extreme poverty is the smallest class, per the author). Female-headed extreme-poverty or small-region cells may be tiny, giving wide CIs.
10. **Tool limits.** Virny (Lab 6) and Fairlearn mitigation (Lab 3) are only shown on binary tasks. Multiclass support needs checking, and binarization may be required. Virny also uses its own split and bootstrap rather than the ADS's CV.
11. **Sensitive attribute used directly.** `female-head` is a model input (cell 183), and `edjefe`/`edjefa`, `female-*` and `r4m*` act as gender proxies. This is in scope for the audit but complicates the "blind" comparison.
12. **Households without a head** are dropped from training and given a default prediction of 4 (non-vulnerable) at test time. That is a built-in exclusion risk worth quantifying, but there are no labels for them.
13. **Unexplained file `data/test 2.csv`.** It has 9,697 rows and an extra `factor` column, and it is not the same as `test.csv`. Where does it come from, and should it be used or ignored?
14. **Lab 7 "incomplete".** The copy in `labs/` appears to end after TODO 2, with no unfinished code cells. Which part is missing?
15. **Draft feedback timing** is unknown, which affects when P6 can fold it in.
16. **Is mitigation in scope?** It is neither required by the report outline nor promised in the proposal. It is treated as optional here.
17. **Welfare proxy for P8b.** Paper 1 weights errors by per-capita consumption. Our data has only 4 ordered classes, so P8b uses class rank as the welfare level. Both that mapping and the range of ρ values are our choices and need agreeing. Paper 1 takes ρ from Barrientos et al. (2022) without listing the values in the text, so we'd need to look them up.
18. **Compute cost of P7b.** Repeated 10-fold LightGBM retraining (at least 5 seeds × 2 experiments) may be slow in Colab. We may need to use 5-fold CV or fewer repeats.
19. **LIME lab numbering and state.** The file is `labs/lab_8.ipynb` but titled "Lab 9", so which number do we cite? It was also never run, and its submodular pick has an index bug, so nothing in it can be quoted as a result.
20. **Some of Paper 1's checks can't be done here.** Its label-bias and instability tests needed a second measurement of the same households (diary vs recall, lean vs harvest season). Our dataset is one snapshot with no alternative label, so those two sources of bias can only be discussed, not measured.

---

## 7. Assumptions (please confirm)

1. The audited ADS is LightGBM via `model_gbm` with 10-fold stratified CV on the RFECV-selected features, using the configuration the code actually runs (default hyperparameters, see Open Question 1).
2. The unit of analysis is the household, with the head's `Target` as ground truth, matching competition scoring.
3. Evaluation uses out-of-fold predictions on labelled training households, since test.csv has no labels (per the proposal).
4. We port the code to current Colab library versions rather than recreate a Python 3.6 environment, and document every change.
5. The primary binarization is "poor" = classes {1, 2}, with {1, 2, 3} as a sensitivity check.
6. Sensitive groups are those named in the proposal: head's sex and age, urban/rural, region, household size, and disability, plus one intersection.
7. Mitigation is optional and only used to support recommendations.
8. The backup competition in the proposal (Home Credit, ref [6]) is not used.
9. Deadlines are 11:59pm ET. Target dates leave 1 day of buffer before each deadline and start from today, 2026-11-13.
10. Both partners work on every phase together (as the course requires). No split of tasks is assigned here.
11. P7b runs only if P7 finds a small-group gap whose CI excludes zero.
12. P8b uses class rank (1–4) as the welfare proxy and a fixed budget of one unit per truly poor household, following Paper 1's set-up.
13. LIME is a secondary explanation method. SHAP stays the primary one because the proposal promises it.
