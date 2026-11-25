 
# P2 draft-content guide: Section 1 "Background"
Task: build the Phase 3 (Input and Output) profiling notebook and a draft-content guide for our Responsible AI audit

## Read first, fully
1. `docs/PROJECT_PLAN.md`: Phase P3 "Input and Output analysis (data profiling and data quality)". Its "What to do" list (2a, 2b, 2c) is the to-do list for this task. Also read the "From the labs" field and any paper-derived items in P3 with their Priority lines.
2. `will_solution_reproduced.ipynb`: our reproduced copy of the author's notebook, with outputs. Read every data profiling and feature engineering part: label fixing, missing values, imputation, engineered features, household aggregation, correlation analysis and plots. Note what he did, why, and what his outputs show.
3. `docs/P1_REPRODUCTION_LOG.md`: the changes we made to get it running.
4. The labs that P3 refers to: `labs/lab_4.ipynb` (data cleaning and profiling, `test_dependency`), `labs/lab_1.ipynb` (group distributions, crosstabs), `labs/lab_2.ipynb` (target by group, correlation heatmap), and `labs/lab_5.ipynb` (optional, base rates by group). Follow their code structure and libraries wherever they fit.
5. `docs/project_instructions.pdf` (Section 2 requirements), `docs/dataset_description.txt`, `docs/kaggle_overview.txt`, `data/codebook.csv`.

## Step 1: Analyse the author's work (in chat)
Before writing anything, give a short summary in chat:
- each profiling and feature-engineering step the author did, with cell numbers
- for each step: keep it as is, adapt it, or skip it for our draft, and why
- which P3 to-dos the author's work does NOT cover, so we have to add them

## Step 2: Create the profiling notebook
Create `p3_input_output_profiling.ipynb` in the repo root. Requirements:
- It must run top to bottom in Google Colab. Put a setup cell at the top that loads `train.csv` and `test.csv`, with an easy-to-edit data path.
- Structure it step by step with markdown headers that follow the report: 2a Data description, 2b Feature profiling (types, missing values, distributions, correlations, data-quality checks, sensitive and proxy attributes by Target), 2c Output.
- Each section starts with a markdown cell saying what we check and why, and ends with a short markdown cell on what the output shows.
- Copy relevant code from the author's notebook where it fits. Mark copied cells with "Adapted from Koehrsen original work”.
- Where a lab covers the technique, use that lab's approach and libraries. (do not note the lab in a comment).
- Cover every P3 to-do. That includes the household-level checks (household variables constant within `idhogar`, label conflicts within a household, households without a head, redundant size columns, `edjefe`/`edjefa` vs the head's `escolari`), the missing-value analysis for `v2a1`, `v18q1`, `rez_esc` and `meaneduc`, and distributions of head's sex, head's age, urban/rural, region, household size and disability by Target.
- 2c should describe the output (class label 1–4 from the argmax of averaged fold probabilities, and the default prediction of 4 for households without a head) from the code. Do not train the model in this notebook.
- Keep plots informative and readable, with titles, axis labels and class names rather than only 1–4.
- Run the notebook locally (the repo has a `venv`) so it has outputs, and fix any errors.

## Step 3: Create the draft-content guide
Create `docs/P3_DRAFT_CONTENT.md`. For each item we should put in Section 2 of the draft, give:
- **Report subsection** (2a, 2b or 2c)
- **What to include**: a figure, table or number, with the exact notebook cell or section it comes from
- **Why we did it**: which requirement or audit question it answers
- **What it shows**: the actual finding, using real numbers from the notebook output, and what it means for the audit (e.g. a fairness risk, a data-quality issue, a missing-data pattern linked to poverty)
- **Main body or appendix**: the full per-feature table goes in the appendix

End the file with a suggested order for Section 2, and a short list of figures and tables to include, with a rough page estimate.

## Rules
- Do not modify any existing file. Create only the two new files.
- Use only numbers that come from running the notebook. If something could not be computed, say so and leave a clear TODO. Do not estimate or invent values.
- Base every statement on the files listed above. Where the docs don't say how the data was collected, write that it is not documented. Do not guess.
- Keep the scope to Section 2. No fairness metrics, no model training, nothing from later phases.Task: build the Phase 3 (Input and Output) profiling notebook and a draft-content guide for our Responsible AI audit

## Read first, fully
1. `docs/PROJECT_PLAN.md`: Phase P3 "Input and Output analysis (data profiling and data quality)". Its "What to do" list (2a, 2b, 2c) is the to-do list for this task. Also read the "From the labs" field and any paper-derived items in P3 with their Priority lines.
2. `will_solution_reproduced.ipynb`: our reproduced copy of the author's notebook, with outputs. Read every data profiling and feature engineering part: label fixing, missing values, imputation, engineered features, household aggregation, correlation analysis and plots. Note what he did, why, and what his outputs show.
3. `docs/P1_REPRODUCTION_LOG.md`: the changes we made to get it running.
4. The labs that P3 refers to: `labs/lab_4.ipynb` (data cleaning and profiling, `test_dependency`), `labs/lab_1.ipynb` (group distributions, crosstabs), `labs/lab_2.ipynb` (target by group, correlation heatmap), and `labs/lab_5.ipynb` (optional, base rates by group). Follow their code structure and libraries wherever they fit.
5. `docs/project_instructions.pdf` (Section 2 requirements), `docs/dataset_description.txt`, `docs/kaggle_overview.txt`, `data/codebook.csv`.

## Step 1: Analyse the author's work (in chat)
Before writing anything, give a short summary in chat:
- each profiling and feature-engineering step the author did, with cell numbers
- for each step: keep it as is, adapt it, or skip it for our draft, and why
- which P3 to-dos the author's work does NOT cover, so we have to add them

## Step 2: Create the profiling notebook
Create `p3_input_output_profiling.ipynb` in the repo root. Requirements:
- It must run top to bottom in Google Colab. Put a setup cell at the top that loads `train.csv` and `test.csv`, with an easy-to-edit data path.
- Structure it step by step with markdown headers that follow the report: 2a Data description, 2b Feature profiling (types, missing values, distributions, correlations, data-quality checks, sensitive and proxy attributes by Target), 2c Output.
- Each section starts with a markdown cell saying what we check and why, and ends with a short markdown cell on what the output shows.
- Copy relevant code from the author's notebook where it fits. Mark copied cells with "Adapted from Koehrsen original work”.
- Where a lab covers the technique, use that lab's approach and libraries. (do not note the lab in a comment).
- Cover every P3 to-do. That includes the household-level checks (household variables constant within `idhogar`, label conflicts within a household, households without a head, redundant size columns, `edjefe`/`edjefa` vs the head's `escolari`), the missing-value analysis for `v2a1`, `v18q1`, `rez_esc` and `meaneduc`, and distributions of head's sex, head's age, urban/rural, region, household size and disability by Target.
- 2c should describe the output (class label 1–4 from the argmax of averaged fold probabilities, and the default prediction of 4 for households without a head) from the code. Do not train the model in this notebook.
- Keep plots informative and readable, with titles, axis labels and class names rather than only 1–4.
- Run the notebook locally (the repo has a `venv`) so it has outputs, and fix any errors.

## Step 3: Create the draft-content guide
Create `docs/P3_DRAFT_CONTENT.md`. For each item we should put in Section 2 of the draft, give:
- **Report subsection** (2a, 2b or 2c)
- **What to include**: a figure, table or number, with the exact notebook cell or section it comes from
- **Why we did it**: which requirement or audit question it answers
- **What it shows**: the actual finding, using real numbers from the notebook output, and what it means for the audit (e.g. a fairness risk, a data-quality issue, a missing-data pattern linked to poverty)
- **Main body or appendix**: the full per-feature table goes in the appendix

End the file with a suggested order for Section 2, and a short list of figures and tables to include, with a rough page estimate.

## Rules
- Do not modify any existing file. Create only the two new files.
- Use only numbers that come from running the notebook. If something could not be computed, say so and leave a clear TODO. Do not estimate or invent values.
- Base every statement on the files listed above. Where the docs don't say how the data was collected, write that it is not documented. Do not guess.
- Keep the scope to Section 2. No fairness metrics, no model training, nothing from later phases.Task: build the Phase 3 (Input and Output) profiling notebook and a draft-content guide for our Responsible AI audit

## Read first, fully
1. `docs/PROJECT_PLAN.md`: Phase P3 "Input and Output analysis (data profiling and data quality)". Its "What to do" list (2a, 2b, 2c) is the to-do list for this task. Also read the "From the labs" field and any paper-derived items in P3 with their Priority lines.
2. `will_solution_reproduced.ipynb`: our reproduced copy of the author's notebook, with outputs. Read every data profiling and feature engineering part: label fixing, missing values, imputation, engineered features, household aggregation, correlation analysis and plots. Note what he did, why, and what his outputs show.
3. `docs/P1_REPRODUCTION_LOG.md`: the changes we made to get it running.
4. The labs that P3 refers to: `labs/lab_4.ipynb` (data cleaning and profiling, `test_dependency`), `labs/lab_1.ipynb` (group distributions, crosstabs), `labs/lab_2.ipynb` (target by group, correlation heatmap), and `labs/lab_5.ipynb` (optional, base rates by group). Follow their code structure and libraries wherever they fit.
5. `docs/project_instructions.pdf` (Section 2 requirements), `docs/dataset_description.txt`, `docs/kaggle_overview.txt`, `data/codebook.csv`.

## Step 1: Analyse the author's work (in chat)
Before writing anything, give a short summary in chat:
- each profiling and feature-engineering step the author did, with cell numbers
- for each step: keep it as is, adapt it, or skip it for our draft, and why
- which P3 to-dos the author's work does NOT cover, so we have to add them

## Step 2: Create the profiling notebook
Create `p3_input_output_profiling.ipynb` in the repo root. Requirements:
- It must run top to bottom in Google Colab. Put a setup cell at the top that loads `train.csv` and `test.csv`, with an easy-to-edit data path.
- Structure it step by step with markdown headers that follow the report: 2a Data description, 2b Feature profiling (types, missing values, distributions, correlations, data-quality checks, sensitive and proxy attributes by Target), 2c Output.
- Each section starts with a markdown cell saying what we check and why, and ends with a short markdown cell on what the output shows.
- Copy relevant code from the author's notebook where it fits. Mark copied cells with "Adapted from Koehrsen original work”.
- Where a lab covers the technique, use that lab's approach and libraries. (do not note the lab in a comment).
- Cover every P3 to-do. That includes the household-level checks (household variables constant within `idhogar`, label conflicts within a household, households without a head, redundant size columns, `edjefe`/`edjefa` vs the head's `escolari`), the missing-value analysis for `v2a1`, `v18q1`, `rez_esc` and `meaneduc`, and distributions of head's sex, head's age, urban/rural, region, household size and disability by Target.
- 2c should describe the output (class label 1–4 from the argmax of averaged fold probabilities, and the default prediction of 4 for households without a head) from the code. Do not train the model in this notebook.
- Keep plots informative and readable, with titles, axis labels and class names rather than only 1–4.
- Run the notebook locally (the repo has a `venv`) so it has outputs, and fix any errors.

## Step 3: Create the draft-content guide
Create `docs/P3_DRAFT_CONTENT.md`. For each item we should put in Section 2 of the draft, give:
- **Report subsection** (2a, 2b or 2c)
- **What to include**: a figure, table or number, with the exact notebook cell or section it comes from
- **Why we did it**: which requirement or audit question it answers
- **What it shows**: the actual finding, using real numbers from the notebook output, and what it means for the audit (e.g. a fairness risk, a data-quality issue, a missing-data pattern linked to poverty)
- **Main body or appendix**: the full per-feature table goes in the appendix

End the file with a suggested order for Section 2, and a short list of figures and tables to include, with a rough page estimate.

## Rules
- Do not modify any existing file. Create only the two new files.
- Use only numbers that come from running the notebook. If something could not be computed, say so and leave a clear TODO. Do not estimate or invent values.
- Base every statement on the files listed above. Where the docs don't say how the data was collected, write that it is not documented. Do not guess.
- Keep the scope to Section 2. No fairness metrics, no model training, nothing from later phases.Task: build the Phase 3 (Input and Output) profiling notebook and a draft-content guide for our Responsible AI audit

## Read first, fully
1. `docs/PROJECT_PLAN.md`: Phase P3 "Input and Output analysis (data profiling and data quality)". Its "What to do" list (2a, 2b, 2c) is the to-do list for this task. Also read the "From the labs" field and any paper-derived items in P3 with their Priority lines.
2. `will_solution_reproduced.ipynb`: our reproduced copy of the author's notebook, with outputs. Read every data profiling and feature engineering part: label fixing, missing values, imputation, engineered features, household aggregation, correlation analysis and plots. Note what he did, why, and what his outputs show.
3. `docs/P1_REPRODUCTION_LOG.md`: the changes we made to get it running.
4. The labs that P3 refers to: `labs/lab_4.ipynb` (data cleaning and profiling, `test_dependency`), `labs/lab_1.ipynb` (group distributions, crosstabs), `labs/lab_2.ipynb` (target by group, correlation heatmap), and `labs/lab_5.ipynb` (optional, base rates by group). Follow their code structure and libraries wherever they fit.
5. `docs/project_instructions.pdf` (Section 2 requirements), `docs/dataset_description.txt`, `docs/kaggle_overview.txt`, `data/codebook.csv`.

## Step 1: Analyse the author's work (in chat)
Before writing anything, give a short summary in chat:
- each profiling and feature-engineering step the author did, with cell numbers
- for each step: keep it as is, adapt it, or skip it for our draft, and why
- which P3 to-dos the author's work does NOT cover, so we have to add them

## Step 2: Create the profiling notebook
Create `p3_input_output_profiling.ipynb` in the repo root. Requirements:
- It must run top to bottom in Google Colab. Put a setup cell at the top that loads `train.csv` and `test.csv`, with an easy-to-edit data path.
- Structure it step by step with markdown headers that follow the report: 2a Data description, 2b Feature profiling (types, missing values, distributions, correlations, data-quality checks, sensitive and proxy attributes by Target), 2c Output.
- Each section starts with a markdown cell saying what we check and why, and ends with a short markdown cell on what the output shows.
- Copy relevant code from the author's notebook where it fits. Mark copied cells with "Adapted from Koehrsen original work”.
- Where a lab covers the technique, use that lab's approach and libraries. (do not note the lab in a comment).
- Cover every P3 to-do. That includes the household-level checks (household variables constant within `idhogar`, label conflicts within a household, households without a head, redundant size columns, `edjefe`/`edjefa` vs the head's `escolari`), the missing-value analysis for `v2a1`, `v18q1`, `rez_esc` and `meaneduc`, and distributions of head's sex, head's age, urban/rural, region, household size and disability by Target.
- 2c should describe the output (class label 1–4 from the argmax of averaged fold probabilities, and the default prediction of 4 for households without a head) from the code. Do not train the model in this notebook.
- Keep plots informative and readable, with titles, axis labels and class names rather than only 1–4.
- Run the notebook locally (the repo has a `venv`) so it has outputs, and fix any errors.

## Step 3: Create the draft-content guide
Create `docs/P3_DRAFT_CONTENT.md`. For each item we should put in Section 2 of the draft, give:
- **Report subsection** (2a, 2b or 2c)
- **What to include**: a figure, table or number, with the exact notebook cell or section it comes from
- **Why we did it**: which requirement or audit question it answers
- **What it shows**: the actual finding, using real numbers from the notebook output, and what it means for the audit (e.g. a fairness risk, a data-quality issue, a missing-data pattern linked to poverty)
- **Main body or appendix**: the full per-feature table goes in the appendix

End the file with a suggested order for Section 2, and a short list of figures and tables to include, with a rough page estimate.

## Rules
- Do not modify any existing file. Create only the two new files.
- Use only numbers that come from running the notebook. If something could not be computed, say so and leave a clear TODO. Do not estimate or invent values.
- Base every statement on the files listed above. Where the docs don't say how the data was collected, write that it is not documented. Do not guess.
- Keep the scope to Section 2. No fairness metrics, no model training, nothing from later phases.
This file covers what goes into Section 1 of the draft report (due Nov 24): the points to make, where each one comes from, and draft text you can adapt for LaTeX. It is based on P2 in [`PROJECT_PLAN.md`](PROJECT_PLAN.md).

**What the instructions ask** (`project_instructions.pdf`, report structure):
- **1a.** What is the purpose of this ADS? What are its stated goals?
- **1b.** If the ADS has multiple goals, explain any trade-offs that these goals may introduce.

**Requirement covered:** R3. **Target length:** about 1 page (half a page for 1a, half for 1b).

**Sources used** (nothing else is assumed):
- `kaggle_overview.txt`: the IDB's stated goals and the metric
- `project_proposal.tex`: our framing and references [1]–[5]
- `will_solution.ipynb`, cell 23: the author's remark on macro F1
- `will_solution_stats.txt`: the leaderboard score
- Paper 1 (Dietrich, Malerba & Gassmann 2024) and Paper 2 (Goodman et al. 2025), read in full
- Labs 1 and 3, for the error-cost and trade-off framing

---

## 1a. Purpose and stated goals

### Points to make

| # | Point | Source |
|---|---|---|
| 1 | **The problem.** Social programmes find it hard to make sure the right people get enough aid, especially when they target the poorest. The poorest households usually can't provide the income and expense records needed to prove they qualify. | `kaggle_overview.txt`, "Description" |
| 2 | **The existing tool is the Proxy Means Test (PMT).** It is used across Latin America. Instead of measuring income, it predicts a household's level of need from attributes you can observe: wall and ceiling materials, assets in the home, and so on. | `kaggle_overview.txt` |
| 3 | **Why the IDB ran the competition.** "Accuracy remains a problem as the region's population grows and poverty declines." The IDB, the largest source of development financing for Latin America and the Caribbean, hoped that "new methods beyond traditional econometrics" would improve PMT performance. | `kaggle_overview.txt` (quote directly) |
| 4 | **Stated goals:** (G1) identify which households most need social welfare assistance; (G2) improve the PMT's accuracy beyond current econometric methods; (G3) produce a method that "could be implemented in other countries around the world". | `kaggle_overview.txt` (subtitle and last paragraph) |
| 5 | **The task as set.** Classify each household into 1 = extreme poverty, 2 = moderate poverty, 3 = vulnerable, 4 = non-vulnerable. Only heads of household are scored. Submissions are ranked by **macro F1**. | `kaggle_overview.txt`, `dataset_description.txt` |
| 6 | **The ADS we audit.** Will Koehrsen's kernel "A Complete Introduction and Walkthrough". It cleans the survey data, aggregates individual rows to household level, removes highly correlated features, selects features by recursive elimination, and trains LightGBM with balanced class weights under stratified cross-validation. Its private leaderboard score is 0.42736 macro F1. | proposal; `will_solution_stats.txt` |
| 7 | **Why it matters (stakes).** The output decides which households are flagged for aid. A missed poor household can lose financial support. | proposal, para. 3 |
| 8 | **What the ADS does not do.** The solution reports a single overall macro F1 and never looks at results by group. That gap is the reason for our audit. | proposal, para. 3 |

### Things not to claim in 1a
- **Which classes actually receive aid.** The Kaggle docs don't say whether eligibility means {1, 2} or {1, 2, 3} (Open Question 2). Say that the competition doesn't define it.
- **How the data was collected** (survey, year, sampling). This isn't documented in our sources. It belongs in 2a, flagged as a gap (see `P3_DRAFT_CONTENT.md`, 2a-2).
- **That the model is deployed.** Nothing in our sources says the IDB or Costa Rica adopted any competition solution. Write "could be used to" or "is intended to", not "is used to".

### Draft text (adapt freely)

> The Inter-American Development Bank (IDB) hosted the Kaggle competition *Costa Rican Household Poverty Level Prediction* [1] to improve the Proxy Means Test (PMT), a targeting method used across Latin America to decide which households qualify for social assistance. The poorest families typically cannot provide the income and expense records needed to prove they qualify, so the PMT instead predicts a household's level of need from observable attributes such as the materials of its walls, floor and roof, the assets in the home, education and household composition. According to the IDB, "accuracy remains a problem as the region's population grows and poverty declines", and it hoped that methods "beyond traditional econometrics" could improve on it. The competition therefore has three stated goals: to identify the households with the highest need for assistance, to improve the PMT's predictive accuracy, and to produce a method that "could be implemented in other countries around the world".
>
> Participants classify each household into one of four ordered levels (extreme poverty, moderate poverty, vulnerable, non-vulnerable), and submissions are scored on heads of household only, using macro F1. We audit Will Koehrsen's solution, "A Complete Introduction and Walkthrough" [2], which reached a private leaderboard score of 0.42736. His pipeline cleans the survey data, aggregates individual records to the household level, removes highly correlated features, selects features by recursive feature elimination and trains a LightGBM classifier with balanced class weights under stratified cross-validation. Because the predicted class determines which households would be flagged for aid, errors have direct consequences for families, yet the solution reports only one overall score and never examines how it performs for different kinds of households.

---

## 1b. Trade-offs between the goals

Each trade-off below has the point, the evidence for it, and the later section where the audit tests it. **Use 3–4 of them in the draft.** T1, T2 and T4 are the strongest, because they set up our metric choices. Mark the others optional.

### T1. Accuracy on the leaderboard metric vs good targeting (G1 vs G2)
- **Point.** Macro F1 gives the four classes equal weight and treats every misclassification as equally bad. For aid targeting, the errors are not equal. Predicting "vulnerable" for an extremely poor household is worse than confusing "vulnerable" with "non-vulnerable", and the classes are ordered, which macro F1 ignores. A model can therefore win on the metric and still target badly.
- **Evidence.**
  - The classes are imbalanced: most households are non-vulnerable and extreme poverty is the smallest class. The author himself finds it "intriguing why the contest organizers choose the *macro* F1 score as the metric instead of *weighted* F1" (`will_solution.ipynb`, cell 23).
  - Paper 1 shows that "identical prediction accuracy can lead to varying welfare losses, depending on where in the welfare distribution errors occur". In its Malawi case, xgboost classified poor households slightly better than a linear model but still caused **larger** welfare losses.
- **Tested later in:** 4a (per-class recall and confusion matrices, P7) and 4b (P8).

### T2. Exclusion error vs inclusion error (who gets missed vs who gets aid wrongly)
- **Point.** Any targeting rule trades off two kinds of error. **Exclusion error** means poor households that are missed and lose support. **Inclusion error** means better-off households flagged as poor, which uses up a limited budget. Lowering one usually raises the other. The competition picks no balance between them, because macro F1 doesn't distinguish them.
- **Evidence.**
  - Paper 1 defines both and reports them for real PMTs. Malawi: about 7% exclusion and 13% inclusion. Tanzania: 11% exclusion and 15% inclusion.
  - Lab 1 (COMPAS) frames false positives and false negatives as harms that fall on different people. The same logic applies here, with exclusion as the false negative for "poor".
- **Tested later in:** 4b, using exclusion and inclusion error by group on a binarized poor/not-poor view (P8).

### T3. Accuracy vs transparency and accountability (G2 vs public legitimacy)
- **Point.** The IDB asks for methods "beyond traditional econometrics", which in practice means complex models. Koehrsen's model is a boosted ensemble on aggregated, scaled and RFE-selected features. A traditional PMT is a weighted score whose weights can at least in principle be published and checked. More accuracy may cost the ability to explain to a household why it was rejected. There is a tension the other way too: published weights can be gamed, and Paper 1 notes that PMT weights "are deliberately not disclosed for valid reasons".
- **Evidence.** Paper 1 reviewed 10 public cash transfer programmes using PMTs in East Africa. Only about half shared information on their targeting methodology, and only one published its full PMT weights. The authors argue that opacity combined with a purely data-driven approach "might mask discriminatory practices".
- **Tested later in:** 4c (SHAP and LIME explanations, P10) and 5c (would we deploy it?).

### T4. Overall accuracy vs equal accuracy across groups (G2 vs fairness)
- **Point.** Optimizing one overall score does not ensure the model works equally well for every kind of household. Groups that are small in the training data, or whose poverty looks different in the observed features, can get worse predictions even when the overall score is high.
- **Evidence.**
  - Paper 2: poverty models trained on female-headed households were less accurate than those trained on male-headed households (R² 0.75 vs 0.85). Roughly half the gap came from the smaller number of female-headed households in the sample; they were about one third of households.
  - Paper 1: reporting bias and unstable PMT weights made **smaller households** "disproportionately more likely to be inaccurately classified as non-poor". Their welfare losses were underestimated by about 40%, more than double the figure for larger households.
  - Lab 3 shows the same tension directly: in Fairlearn's GridSearch, the models with smaller group disparities had lower overall accuracy.
- **Tested later in:** 4a and 4b by head's sex, age, urban/rural, region, household size and disability (P7, P8). Stability for small groups goes in 4c (P9).

### T5. Portability to other countries vs fit to Costa Rica (G3 vs G2) — optional
- **Point.** The IDB hopes the method can be reused elsewhere (G3), but a model tuned hard to one Costa Rican dataset learns that country's housing materials, regions and survey quirks. The IDB itself says accuracy is a problem "as the region's population grows and poverty declines", which describes a population that changes over time. A highly tuned model may not hold up when it does.
- **Evidence.** The quotes are in `kaggle_overview.txt`. We can't test other countries, so present this only as a limitation, not a finding.
- **Tested later in:** partly in 4c (stability across seeds and folds, P9); otherwise it's a limitation for 5a.

### Draft text for 1b (adapt freely; uses T1, T2, T4 and a short T3)

> These goals pull in different directions. First, the competition's metric, macro F1, weights the four classes equally and treats all misclassifications alike, whereas for targeting aid the errors are not equal: labelling an extremely poor household as vulnerable is more harmful than confusing the two least-poor classes, and the classes are ordered. The solution's author himself questions the choice of macro F1 for such an imbalanced problem. Dietrich et al. [3] show that two models with almost identical accuracy can cause very different welfare losses depending on which households they misclassify. Second, any targeting rule trades exclusion error (poor households that are missed) against inclusion error (better-off households that are flagged as poor); macro F1 does not distinguish between the two, so the competition leaves this balance undefined. Third, maximising a single overall score does not guarantee equal performance across groups. Goodman et al. [4] find that poverty models perform worse for female-headed households, largely because they are a smaller share of the training data, and Dietrich et al. [3] find that smaller households are more likely to be wrongly classified as non-poor. Finally, the IDB's interest in methods "beyond traditional econometrics" favours complex models such as gradient boosting over simple scoring rules, at some cost to transparency: Dietrich et al. report that of ten PMT-based cash transfer programmes they reviewed in East Africa, only one published its full PMT weights. Our audit therefore looks beyond the overall score, at the type of error, who experiences it, and how explainable the decisions are.

---

## Citations for Section 1

Use the proposal's numbering so the draft stays consistent with it:

- [1] Kaggle, *Costa Rican Household Poverty Level Prediction*. https://www.kaggle.com/c/costa-rican-household-poverty-prediction
- [2] W. Koehrsen, *A Complete Introduction and Walkthrough* (Kaggle kernel). https://www.kaggle.com/code/willkoehrsen/a-complete-introduction-and-walkthrough
- [3] S. Dietrich, D. Malerba, F. Gassmann (2024). Predicting social assistance beneficiaries: On the social welfare damage of data biases. *Data & Policy* 6:e3. https://doi.org/10.1017/dap.2023.38
- [4] S. Goodman et al. (2025). Equitable AI: Exploring the role of gender in poverty estimation models using geospatial data. *PLoS One* 20(9):e0332193. https://doi.org/10.1371/journal.pone.0332193
- [5] Kaggle competition data. https://www.kaggle.com/competitions/costa-rican-household-poverty-prediction/data

Optional, from the course reading list: Raji et al. (2020), "Closing the AI accountability gap", ACM FAccT. Cite it only if you use its framing, e.g. for T3.

---

## Figures and tables

Section 1 doesn't need a figure. An optional small table can save space in 1b:

| Goal | Pulls against | What we check later |
|---|---|---|
| G2: higher macro F1 | G1: good targeting (T1, T2) | per-class recall, exclusion and inclusion error (4a, 4b) |
| G2: higher macro F1 | fairness across groups (T4) | metrics by group (4a, 4b) |
| G2: complex models | transparency (T3) | SHAP and LIME (4c), deployment (5c) |
| G3: reuse elsewhere | fit to Costa Rica (T5) | stability (4c), limitations (5a) |

---

## Checklist before it goes into the draft

- [ ] The ADS is named explicitly (Koehrsen's kernel, with link [2]) and the competition and data are cited ([1], [5]).
- [ ] Direct quotes from the Kaggle overview are in quotation marks.
- [ ] The text doesn't say which classes receive aid or how the data was collected. Both are flagged as undocumented.
- [ ] Paper 1's transparency figure reads "10 programmes, about half shared their methodology, one published full weights" (main text, p. 3). **Note:** `PROJECT_PLAN.md` P2 says "11 programmes, only 2 published their weights", which doesn't match the paper's main text. Paper 1's Annex A gives a slightly different summary ("less than two-fifths made their PMT variable weights public"). Use the main-text figure.
- [ ] Section 1 fits in about 1 page.
- [ ] Each trade-off you keep points forward to the section where you test it, which also feeds the "plan for the remaining sections" part of the draft.
