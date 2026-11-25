# P3 draft-content guide: Section 2 "Input and Output"

This is what to put in Section 2 of the draft report. Every number comes from the executed notebook [`input_output_profiling_old.ipynb`](../input_output_profiling_old.ipynb).

**How to find the source.** "Cell N" is the cell's 0-based position in the notebook, counting markdown cells (cell 0 is the title). Each section of the notebook also ends with a markdown cell headed **"What the output shows"**, which repeats these findings next to the code.

**Requirements this section answers:**
- **R4**: 2a data and how it was collected; 2b type, missing values and distribution per feature, pairwise correlations and other profiling; 2c output type and how to read it.
- **R17**: plots must be informative and support the analysis.
- The Paper 1 and Paper 2 items come from P3 in `docs/PROJECT_PLAN.md`.

---

## 2a. Data description

### 2a-1. Unit of analysis and dataset size
- **Report subsection:** 2a
- **What to include:** a short paragraph, or a 2-column table (train, test), built from cell 5 (`unit_summary`) and cell 6 (codebook coverage).
- **Why we did it:** R4 2a ("describe the data used"). We have to state what one row is before any profiling, because the data is stored per person while the label and the score are per household.
- **What it shows:**
  - One row is one person. Train has 9,557 people in 2,988 households, test 23,856 people in 7,352 households.
  - `Id` is unique. Households have a median of 3 and at most 13 members in the file.
  - 2,973 train households have exactly one head, 15 have none and none has two. In test, 7,334 households have a head and 18 have none.
  - Train has 143 columns, test 142 (no `Target`). The codebook covers every column except `Id` and `Target`.
  - **For the audit:** the scored unit is the *household with a head* (2,973 labelled households). Everything the ADS learns is household-level, even though it reads person rows.
- **Main body or appendix:** main body (2-3 sentences).

### 2a-2. How the data was collected (documentation gap)
- **Report subsection:** 2a
- **What to include:** a paragraph based on the markdown in cell 7.
- **Why we did it:** R4 2a asks "How was this data collected or selected?" We can only answer from the provided documentation (Open Question 4 in the plan).
- **What it shows:**
  - The documentation says only that the data is "a dataset of Costa Rican household characteristics" from the IDB. One row is a person, households are grouped by `idhogar`, only heads are scored, and `Target` is an ordinal income-level group (1-4).
  - **Not documented:** the survey and year, the sampling design and whether it is representative, how income was mapped to the four classes, how train/test were split, the currency/period of `v2a1`, and why some members have a different label from their head.
  - **For the audit:** we cannot judge whether the sample represents the population the PMT would serve. This is a transparency gap to flag, and it links to Paper 1's point that PMTs are often opaque.
  - **TODO (outside this notebook):** if we find an external source (an IDB or Kaggle page), cite it here. Otherwise say plainly that it is undocumented.
- **Main body or appendix:** main body.

### 2a-3. Label (Target) distribution
- **Report subsection:** 2a (or the start of 2b)
- **What to include:** **Figure**, the "Target distribution of labelled households" bar chart, plus its table (cell 8).
- **Why we did it:** R4. The label is part of the data, and its imbalance shapes everything later: the macro F1 objective, small-group sample sizes and base rates.
- **What it shows:**
  - Of 2,973 labelled households: 222 extreme poverty (7.5%), 442 moderate poverty (14.9%), 355 vulnerable (11.9%) and 1,954 non-vulnerable (65.7%).
  - The two classes an aid programme most needs to find are 22.3% (664 households) together, and extreme poverty has only 222 examples.
- **Main body or appendix:** main body. The figure can be small, or replaced by one sentence with the four numbers if space is short.

---

## 2b. Feature profiling

### 2b-1. Feature types and families (summary table)
- **Report subsection:** 2b
- **What to include:** **Table**, one row per feature family (cell 19: number of columns, types, level, columns with missing values). Add the type and level counts printed in the same cell, and the dtype counts from cell 11.
- **Why we did it:** R4 2b asks for each feature's data type. 143 rows are too many for the main body, so we group them into families.
- **What it shows:**
  - Stored types: 130 `int64`, 8 `float64`, 5 `object`.
  - By meaning: 102 binary 0/1 flags, 29 integer counts/ordinals, 5 continuous, 1 money (`v2a1`), 3 mixed text, 2 identifiers and the label.
  - 95 columns describe the household, 36 the person and 9 are squared copies (plus 3 ID/label columns), in 20 families. The largest are household size and composition (17), education (14) and relationship to head (12).
  - Housing is spread over many one-hot families (wall/floor/roof material and condition, water, electricity, toilet, cooking, rubbish).
- **Main body or appendix:** main body (family table). The full table goes in the appendix (item 2b-A1).

### 2b-2. Mixed text columns (`dependency`, `edjefe`, `edjefa`)
- **Report subsection:** 2b
- **What to include:** one or two sentences with the counts from cell 13. The check of the mapping is in cells 62 and 64 (items 2b-11 and 2b-12).
- **Why we did it:** R4 2b data types. These columns are stored as text, and the author's yes→1 / no→0 mapping is supported by the codebook only for `edjefe`/`edjefa`.
- **What it shows:**
  - In train, `dependency` has 2,192 `yes` and 1,747 `no` rows, `edjefe` 123 `yes` and 3,762 `no`, `edjefa` 69 `yes` and 6,230 `no`.
  - The data confirms the mapping for all three (see 2b-11 and 2b-12).
- **Main body or appendix:** main body, short.

### 2b-3. Missing values: overview and mechanism
- **Report subsection:** 2b
- **What to include:**
  - **Table**, missing values in train vs test (cell 22).
  - One sentence per variable on why it is missing: cells 24 (`v18q1`), 26-27 (`v2a1` × tenure, rent values), 29-30 (`rez_esc` by age), 32 (`meaneduc`).
- **Why we did it:** R4 2b asks for information on missing values. P3 asks for a missingness analysis of these four variables. Lab 4's lesson applies: "missing data shouldn't always be imputed".
- **What it shows:**
  - Only 5 columns have missing values, at almost the same rates in train and test: `rez_esc` 82.95% / 82.38%, `v18q1` 76.82% / 75.98%, `v2a1` 71.78% / 72.95%, and `meaneduc` and `SQBmeaned` (5 train / 31 test rows).
  - **`v18q1`:** missing exactly when `v18q` = 0 (2,318 train heads, 5,726 test heads), and the smallest recorded value is 1. Missing means zero tablets.
  - **`v2a1`:**
    - Missing for 100% of paid-off owners (1,856 train heads), precarious (46) and other/assigned (254) households. Reported for all renters (537) and installment payers (280).
    - So missing means "no rent payment". That is a true zero for owners, but the real cost is unknown for the 300 precarious or assigned households.
    - Reported rents: 817, of which 6 are 0. Median 130,000, max 2,353,477. The currency is not documented.
  - **`rez_esc`:**
    - Recorded only for ages 7-17 (1,629 values). Missing for everyone aged 0-6, 18-19 and 20+, and for only 1 person aged 7-17 in train (4 in test).
    - The author's "7 to 19" rule (from a Kaggle discussion we don't have) therefore doesn't match the data.
    - Max 5 in train, but test has one value of 99 (an undocumented code).
  - **`meaneduc`:** every missing row has `hogar_adul` = 0. In train the people concerned are 18-19, so they are adults by the "18+" definition (explained in 2b-13). In test, 2 of the 17 affected households have no member aged 18+.
- **Main body or appendix:** main body, as text (about half a page). Table in the appendix if space is short.

### 2b-4. Missingness linked to poverty level
- **Report subsection:** 2b
- **What to include:** **Figure**, "Missing values by poverty level", plus the table with chi-square tests (cell 34).
- **Why we did it:** P3 asks "whether missingness relates to Target". Missingness tied to the label is a fairness and data-quality issue: it can carry poverty information, and the author turns it into model features (missing flags).
- **What it shows** (classes listed extreme → non-vulnerable):
  - Rent missing: 81.1 / 80.5 / 78.6 / 68.6% (p = 1.6e-9).
  - Rent missing among households that are not paid-off owners: 17.1 / 17.2 / 12.4 / 7.3% (p = 4.4e-12).
  - `v18q1` missing (no tablet): 93.2 / 93.4 / 89.9 / 70.6% (p = 1.8e-39).
  - `rez_esc` missing among people aged 7-19: 8.4 / 14.5 / 15.2 / 21.9% (p = 2.0e-6). This mostly reflects how many 18-19-year-olds each class has.
  - `meaneduc`: only 3 heads are missing, too few to test (smallest expected count 0.2).
  - **For the audit:** the missingness of `v2a1` and `v18q1` encodes home ownership and tablet ownership, which are strongly tied to poverty. Median imputation would erase that signal, while the author's flags keep it as model inputs.
- **Main body or appendix:** main body (one figure).

### 2b-5. Value distributions by poverty level
- **Report subsection:** 2b
- **What to include:**
  - **Figure** (pick one for the main body): "Assets and housing features by poverty level" (cell 40) is the most readable, or the continuous-feature density plots (cell 37).
  - Others for the appendix: count-feature boxplots (cell 38) and "Poverty level by housing material" (cell 39).
- **Why we did it:** R4 2b asks for the value distribution of each input. Showing it by Target tells us which inputs separate the classes.
- **What it shows:**
  - % of households owning each item, extreme → non-vulnerable (cell 40): computer 1.8 / 1.1 / 3.4 / 13.7, tablet 6.8 / 6.6 / 10.1 / 29.4, TV 12.6 / 18.1 / 22.5 / 30.5, ceiling 42.3 / 48.4 / 58.3 / 78.9, refrigerator 87.8 / 92.3 / 95.5 / 96.7.
  - These features mostly separate non-vulnerable households from the rest. They barely separate the three poorer classes, which are the ones that matter for targeting.
  - The density plots show higher `meaneduc` and rent and lower overcrowding/dependency for non-vulnerable households, a peak at 8 in `dependency`, and rent available for only 817 households.
  - Housing materials linked to poverty are rare: waste-material walls 25 households, natural-fibre walls 5, no floor 38, no roof category 19.
- **Main body or appendix:** one figure in the main body, the rest in the appendix.

### 2b-6. Redundant features (author's 0.95 check, reproduced)
- **Report subsection:** 2b
- **What to include:** a short list or small table of the redundant pairs (cell 43), the individual-level result and squared columns (cell 45), and optionally the author's heatmap of the size columns (cell 44).
- **Why we did it:** R4 2b asks for pairwise correlations. P3 says to reuse the author's 0.95 redundancy finding and his heatmap. Redundancy means the same information enters the model several times, including the household size that Paper 1 links to error rates.
- **What it shows:**
  - We get the author's drop list exactly: `coopele`, `area2`, `tamhog`, `hhsize`, `hogar_total`.
  - `area1`/`area2` r = -1.000; `tamhog`, `hhsize` and `hogar_total` are identical; `r4t3` r = 0.998 with them; `public`/`coopele` r = -0.968.
  - Just below 0.95: `sanitario2`/`sanitario3` -0.944, `abastaguadentro`/`abastaguafuera` -0.929, `energcocinar2`/`energcocinar3` -0.906, and `tamviv` vs the size columns 0.909-0.910.
  - `female` = 1 − `male`. All 9 squared columns are their base squared (r 0.879-0.958), and `agesq` is identical to `SQBage`.
- **Main body or appendix:** main body as 2-3 sentences. Size heatmap in the appendix.

### 2b-7. Correlation of raw features with the label
- **Report subsection:** 2b
- **What to include:**
  - **Figure**, "20 raw features most correlated with the poverty level" (cell 47).
  - Top-10 tables from cell 46.
  - The masked Spearman heatmap (cell 48) for the appendix.
- **Why we did it:** R4 2b (pairwise correlations; Lab 2's correlation heatmap). Spearman fits an ordinal label. We use a Bonferroni correction, as the author suggests.
- **What it shows:**
  - 66 of 98 raw features are significant (p < 5.1e-4).
  - Strongest positive (less poor): `meaneduc` 0.380, head's `escolari` 0.356, `v2a1` 0.354 (only n = 817), `cielorazo` 0.301, `eviv3` 0.297, `epared3` 0.283.
  - Strongest negative: `dependency` -0.282 (Pearson -0.126, partly because of the value 8), `hogar_nin` -0.236, `r4t1` -0.219, `eviv1` -0.218, cement floor -0.209, `overcrowding` -0.207.
  - No raw feature exceeds |0.38|, so the label is only weakly linked to any single input. Head's `escolari` and `meaneduc` correlate at 0.81.
- **Main body or appendix:** main body (bar chart). Heatmap in the appendix.

### 2b-8. Household consistency and duplicates
- **Report subsection:** 2b (data-quality checks)
- **What to include:** one sentence each, from cell 51 (duplicates) and cell 52 (`test_dependency` and the full sweep). Put them in the data-quality table suggested in the closing section.
- **Why we did it:** P3 asks us to check that household variables are constant within `idhogar` (Lab 4's functional-dependency test), and to check the level of analysis.
- **What it shows:**
  - All 95 household variables have one value per household in train and test, so household features are consistent.
  - The label is not: `idhogar → Target` fails (3,074 household-label combinations for 2,988 households).
  - 14 train / 68 test rows duplicate another row except `Id`. They are always in the same household and never the head (for example two 5-year-olds), so they may be twins. This is not documented, and the rows are kept.
- **Main body or appendix:** main body, as rows of the data-quality table.

### 2b-9. Label conflicts within households
- **Report subsection:** 2b
- **What to include:** a short paragraph, or a 2-column table "conflict households vs all", from cells 54-55.
- **Why we did it:** P3, plus the Paper 1 framing (Priority: Keep). Conflicting labels within a household are the "inconsistent answers from individuals in the same household" that Paper 1 lists as a source of label bias.
- **What it shows:**
  - 85 train households (2.84%), with 335 people, 140 of whom differ from their head. The gap is 1 class in 83 households and 2 classes in 2. None is headless. Median size is 4 vs 3 overall.
  - Their heads' labels: 23.5% extreme, 35.3% moderate, 30.6% vulnerable, 10.6% non-vulnerable, against 7.5 / 14.9 / 11.9 / 65.7% overall.
  - **For the audit:** the label noise is concentrated in the poor classes, which are the ones aid targets. The author silently resolves it by taking the head's label.
- **Main body or appendix:** main body.

### 2b-10. Households without a head
- **Report subsection:** 2b (links to 2c)
- **What to include:** one or two sentences from cells 57-58.
- **Why we did it:** P3 asks to check households without a head. The ADS drops them from training and gives them a default label (Open Question 12 in the plan).
- **What it shows:**
  - 15 train households (23 people) have no head. Their labels: vulnerable 14, non-vulnerable 1.
  - 10 of them have only 1 member in the file but a recorded `hhsize` of 3-6, so members look missing.
  - In test, 18 households (26 people) have no head and get label 4.
- **Main body or appendix:** main body.

### 2b-11. Redundant household-size columns and `edjefe`/`edjefa`
- **Report subsection:** 2b
- **What to include:** rows in the data-quality table, from cells 60 (size columns) and 62 (`edjefe`/`edjefa` vs the head's `escolari` and sex).
- **Why we did it:** P3 asks to check the redundant size columns and `edjefe`/`edjefa` against the head's `escolari` (Lab 4). The second check also confirms the yes/no mapping.
- **What it shows:**
  - **Size columns:**
    - `hhsize` = `tamhog` = `hogar_total` in every household.
    - `r4t3` > `hhsize` in 22 train and 37 test households. `tamviv` > `hhsize` in 112 and 295 (never smaller).
    - The file has fewer members than `hhsize` in 27 train and 36 test households (never more).
  - **`edjefe`/`edjefa`:**
    - They match the head's `escolari` and sex in 100% of households in both splits, and are never both non-zero.
    - `yes` appears only where `escolari` = 1 (40 + 25 train heads), which confirms yes = 1.
    - **For the audit:** these columns encode the head's sex × education exactly, so they are a **direct gender proxy** (relevant to the blind model in P8).
- **Main body or appendix:** main body (`edjefe`/`edjefa` sentence). Size details in the table.

### 2b-12. `dependency` uses 8 as a stand-in value
- **Report subsection:** 2b
- **What to include:** a row in the data-quality table (cell 64).
- **Why we did it:** R4 2b "other profiling". The codebook defines `dependency` as a ratio but says nothing about `yes`/`no`, so we checked it against its formula.
- **What it shows:**
  - Recomputed from `hogar_nin`, `hogar_mayor` and `hogar_adul`, it matches the stored value in 100% of rows where the formula is defined. yes = 1 (2,192 rows) and no = 0 (1,747).
  - Where no member is aged 19-64 (369 train / 1,028 test rows) the stored value is **8**. This undocumented stand-in for division by zero is also the column's maximum, and it explains why Spearman and Pearson disagree (2b-7).
- **Main body or appendix:** main body (table row).

### 2b-13. `meaneduc` does not follow its documented definition
- **Report subsection:** 2b
- **What to include:** 2-3 sentences, or a table row, from cell 66 (plus the `meaneduc` > 21 count in cell 69).
- **Why we did it:** R4 2b "other profiling". This is the input most correlated with the label (2b-7), so its accuracy matters.
- **What it shows:**
  - Only 84.5% of train rows equal the documented "average years of education for adults (18+)". 333 of 2,988 households differ (test: 86.2%, 762 of 7,352).
  - Sum(`escolari` of members 18+) / `hogar_adul` reproduces 99.8% of rows. So 18-year-olds are counted in the numerator but not in `hogar_adul`.
  - Result: impossible values up to 37 (max `escolari` is 21; `meaneduc` > 21 in 76 train / 157 test rows), and missing values wherever `hogar_adul` = 0.
  - Example (cell 66): household `bb2094100` has a member aged 18 with 12 years and one aged 34 with 11 years, `hogar_adul` = 1 and `meaneduc` = 23.
- **Main body or appendix:** main body. This is one of the most notable data-quality findings.

### 2b-14. One-hot families, constant columns, impossible values
- **Report subsection:** 2b
- **What to include:** rows in the data-quality table, from cells 68 and 69.
- **Why we did it:** P3 / Lab 4 (impossible values; `area1` vs `area2`; generalising the author's `elec-missing` check to every one-hot family).
- **What it shows:**
  - No category recorded: roof in 66 train / 141 test rows, electricity in 15 / 28, education level in 3 / 5.
  - All other families have exactly one flag per row, and `area1` + `area2` = 1 always.
  - `elimbasu5` is 0 for everyone in train.
  - Test has one `rez_esc` > 5 (the value 99). 1 train / 4 test heads are under 18.
  - There are no cases of bedrooms > rooms, `escolari` > age, or zero rooms.
- **Main body or appendix:** main body as table rows. Full output in the appendix.

### 2b-15. Group sizes for the sensitive and proxy attributes
- **Report subsection:** 2b
- **What to include:** the table of group sizes in train vs test (cell 73), or the bar figure (cell 74).
- **Why we did it:** P3 asks for distributions of the candidate sensitive attributes (head's sex, head's age, urban/rural, region, household size, disability). Group sizes decide which subgroup results in Section 4 will be reliable (P4 minimum group size).
- **What it shows** (2,973 labelled households):
  - Female heads 1,163 (39.1%).
  - Head's age: <30 259 (8.7%), 30-44 853, 45-59 989, 60+ 872.
  - Rural 845 (28.4%).
  - Central region 1,757 (59.1%); each other region 196-275.
  - Household size: 1: 386, 2: 682, 3-4: 1,365, 5-6: 453, 7+: 87 (2.9%).
  - Any disabled member 465 (15.6%); disabled head 241 (8.1%).
  - Test shares are close (for example female heads 37.5%, Central 57.7%).
  - No group has fewer than 30 households, but some group × class cells are small: 13 (size 7+ × extreme), 22 (smallest region cells), 28 (disabled head × extreme).
  - The age bands and size bins are our own choice, so say so.
- **Main body or appendix:** main body (compact table or one sentence). Figure in the appendix.

### 2b-16. Poverty level (Target) by group, and base rates
- **Report subsection:** 2b
- **What to include:**
  - **Figure**, "Poverty level by group" (cell 75).
  - **Table**, base rates by group from DuckDB (cell 79): n, share in class 1, classes 1-2, classes 1-3.
  - The chi-square results (cell 77) and the sex × area intersection (cell 80).
- **Why we did it:** P3 asks for sensitive and proxy attributes by Target (Labs 1, 2 and 5). Base rates are the context for every later fairness metric: different base rates mean parity metrics conflict (P8).
- **What it shows:**
  - Share in classes 1-2, against 22.3% overall:
    - female heads 26.9% vs male heads 19.4% (extreme poverty 10.1% vs 5.7%);
    - rural 27.0% vs urban 20.5%;
    - Central 16.9% vs 29.6-33.2% in Brunca, Huetar Atlantica, Huetar Norte and Pacifico Central;
    - size 7+ 35.6% vs single-person households 17.9%;
    - any disabled member 33.1% vs 20.3%; disabled head 36.1% vs 21.1%;
    - heads under 30 have the highest extreme-poverty share (13.9%).
  - All attributes are associated with Target (chi-square p ≤ 3.3e-6).
  - Intersection: female-headed rural households 34.5% in classes 1-2 (extreme 12.9%, n = 264), against 17.4% (4.8%, n = 1,229) for male-headed urban households.
  - Which classes count as "poor" for aid is not documented (Open Question 2), so we show 1, 1-2 and 1-3.
- **Main body or appendix:** main body (figure + base-rate table). Crosstabs with counts (cell 77) in the appendix.

### 2b-17. Gender gaps in assets and housing (Paper 2, Table 1 style)
- **Report subsection:** 2b
- **What to include:** **Figure**, "Gender gaps in assets, housing and tenure" (cell 83), or the table (cell 82). Also mean adult education by head's sex (cell 84).
- **Why we did it:** P3, a Paper 2-derived item (Priority: Optional, likely keep). Features with large gaps by head's sex are candidate gender proxies, which helps target the blind-model check in P8.
- **What it shows:**
  - 10,307 households with a head (3,916 female-headed); 31 features; 7 significant after Bonferroni (p < 1.6e-3).
  - All gaps are at most 3.4 percentage points:
    - tablet 19.8% vs 23.3%;
    - computer 8.6% vs 11.1%;
    - mobile phone 94.9% vs 96.4%;
    - owned, paying installments 8.1% vs 10.7%;
    - socket walls −1.9 pp;
    - cement floor 23.9% vs 21.2%;
    - precarious tenure 2.1% vs 1.3%.
  - Mean adult education is slightly higher in female-headed households (9.24 vs 8.97 years), even though their poverty base rate is higher.
  - **For the audit:** asset gaps are small, so assets are at most weak gender proxies here, much smaller than the "large gender gaps" Paper 2 reports for Ghana. The strong proxies are `edjefe`/`edjefa` (2b-11), and the author's own `female-head` feature uses sex directly.
- **Main body or appendix:** a sentence in the main body. Figure or table in the appendix.

### 2b-A1. Full per-feature profile table
- **Report subsection:** 2b (appendix)
- **What to include:** **Table**, the full profile (cell 18): feature, description, family, level, stored dtype, type, % missing train/test, number of unique values, distribution summary. To export it, set `SAVE_PROFILE_CSV = True` in cell 18 and run it. It is off by default so the notebook writes no files.
- **Why we did it:** R4 2b asks for type, missing values and distribution *for each input feature*. P3 says the full table goes in the appendix.
- **What it shows:** all 143 columns. The main body cites the family summary (2b-1).
- **Main body or appendix:** **appendix**.

---

## 2c. Output

### 2c-1. What the ADS outputs and how to read it
- **Report subsection:** 2c
- **What to include:** a paragraph based on the 2c markdown (cell 86), which quotes the author's `model_gbm` (original cell 259) and `submit` (original cell 234).
- **Why we did it:** R4 2c (output type and how to interpret it).
- **What it shows:**
  - The output is a **class label 1-4 per household**: the argmax of the LightGBM class probabilities averaged over the CV folds.
  - A per-class probability and a `confidence` (the largest probability) exist inside the pipeline, but only the label is submitted. Calibration is not checked in this phase.
  - Each person gets their household's label, and only heads are scored with macro F1.
  - The classes are ordered but treated as unordered, so missing by 1 or by 3 classes counts the same.
  - `class_weight='balanced'` shifts predictions towards the smaller classes.
- **Main body or appendix:** main body.

### 2c-2. Default label for households without a head
- **Report subsection:** 2c
- **What to include:** one sentence with the numbers from cell 87, plus the train comparison from 2b-10.
- **Why we did it:** P3 asks what happens to households without a head (filled with 4, original cells 234 and 259). In a real programme the default decides eligibility.
- **What it shows:**
  - In test, 7,334 of 7,352 households are predicted by the model. 18 households (26 people), all rural, get **label 4 (non-vulnerable)** by default.
  - In train, the 15 headless households were labelled vulnerable (14) or non-vulnerable (1). The numbers are small, but the default is not neutral: in deployment it would exclude these households from aid.
- **Main body or appendix:** main body.

---

## Suggested order for Section 2
1. **2a Data** (about 0.5 page):
   - unit of analysis and size (2a-1);
   - collection: what is and isn't documented (2a-2);
   - label distribution (2a-3).
2. **2b Feature profiling** (about 2 pages):
   1. types and families: family table (2b-1); mixed text columns (2b-2);
   2. missing values: mechanism (2b-3) and link to poverty, with the figure (2b-4);
   3. distributions: one figure (2b-5);
   4. correlations: redundancy (2b-6) and with the label, with the figure (2b-7);
   5. data-quality checks: one table covering 2b-8 to 2b-14, with short text on label conflicts (2b-9), headless households (2b-10) and `meaneduc` (2b-13);
   6. sensitive and proxy attributes: group sizes (2b-15); Target by group with the figure and base-rate table (2b-16); gender gaps in one sentence (2b-17).
3. **2c Output** (about 0.3 page): output type and how to read it (2c-1); default for headless households (2c-2).

## Figures and tables to include

**Main body:**

| # | Item | Notebook cell | Notes |
|---|---|---|---|
| F1 | Target distribution of labelled households | 8 | Small; can be replaced by text |
| F2 | Missing values by poverty level | 34 | |
| F3 | Assets and housing features by poverty level | 40 | Or the density plots, cell 37 |
| F4 | 20 raw features most correlated with Target | 47 | |
| F5 | Poverty level by group (7 attributes) | 75 | The key figure for the audit |
| T1 | Feature families summary | 19 | |
| T2 | Data-quality issues (one row per check) | 51, 52, 55, 58, 60, 62, 64, 66, 68, 69 | Compiled by hand from these outputs |
| T3 | Base rates by group (n, share in class 1 / 1-2 / 1-3) | 79 | Add the sex × area rows from cell 80 |

**Appendix:**
- A1: full per-feature profile table (cell 18)
- A2: missing-value table, train vs test (cell 22)
- A3: continuous-feature density plots (cell 37) and count boxplots (cell 38)
- A4: poverty level by housing material (cell 39)
- A5: size-column heatmap (cell 44) and Spearman heatmap (cell 48)
- A6: group sizes, train vs test (cell 73), and crosstabs with chi-square tests (cell 77)
- A7: gender-gap table and figure (cells 82-83)

**Rough page estimate:** 2.5-3 pages of main body (about 1.5 pages of text plus 4-5 figures at half-column or third-page size and 3 tables). This matches P3's target of 2-3 pages. The appendix adds about 3-4 pages, depending on how much of A1 (143 rows) is printed.
