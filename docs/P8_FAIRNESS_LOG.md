# P8 log: fairness (report Section 4b)

Written 2026-12-12. Covers plan phase P8 (`docs/PROJECT_PLAN.md`). The inputs are the out-of-fold (OOF) predictions from
P6 (`results/oof_predictions.csv`) and five retrains of the model (two blind models and three reseeded full models).
P8b (welfare-weighted targeting) is not done here.

---

## 1. What P8 produced

| File | What it is |
|---|---|
| [`audit.ipynb`](../audit.ipynb), section "P8" | Needs P6.1–P6.2 (training matrix, `model_gbm_oof`) and P7's setup cells. The five retrains take about 6 min; `RUN_VARIANTS = False` loads them from the CSV. Saved with outputs. |
| `results/p8_fairness_metrics.csv` | One row per group and poverty line (`poor_def` 2 = classes 1–2, 3 = classes 1–3). Base rate, selection rate, over-selection, exclusion error, inclusion error, share of selected that are not poor; each with 95% CI and gap against the rest with CI. |
| `results/p8_variant_oof.csv` | OOF predictions of the five retrains (`variant`: `full, seed 11/12/13`, `gender-blind`, `size-blind`), same folds as P6. Also usable for P9 (seed stability). |
| `results/p8_blind_comparison.csv` | Full vs blind models: point values, change with paired-bootstrap CI, and the range over four seeds of the full model. |
| [`docs/figures/fig_error_rates_by_group.pdf`](figures/fig_error_rates_by_group.pdf) | Full width. Base rate and selection rate, exclusion error and inclusion error by group, with CIs. |
| [`docs/figures/fig_calibration_by_group.pdf`](figures/fig_calibration_by_group.pdf) | Full width, short. Share truly poor against the poverty score, by score quintile, for head's sex, area and one-person households. Appendix candidate. |

Other changes to `audit.ipynb`:
- `model_gbm_oof` has a new argument `model_seed` (default 10, the author's `random_state`), tagged `[AUDIT-OOF]`. P6's
  results are unchanged.
- The ENV cell pins `fairlearn==0.15.0` (installed in Colab with the other pins; it doesn't change any other pin).

## 2. Method

- **Binary view.** Classes 1–2 are *poor* (eligible); the model *selects* a household when it predicts class 1 or 2.
  Classes 1–3 is the sensitivity check.
- **Metrics and who they matter to:**

  | Metric | Definition | Fairness criterion if equal across groups | Who it matters to |
  |---|---|---|---|
  | Exclusion error | poor not selected / poor (FNR) | equalized odds (with the next row) | households: a poor family screened out loses aid |
  | Inclusion error | non-poor selected / non-poor (FPR) | equalized odds | non-poor households compared with each other |
  | Not poor among selected | non-poor selected / selected (1 − PPV) | predictive parity | the funder (IDB, government) and taxpayers: aid that leaks |
  | Selection rate, next to base rate | selected / all; truly poor / all | demographic parity | reported, but not a goal: base rates differ |
  | Calibration of the score P(1) + P(2) | share poor at a given score, per group | calibration within groups | anyone who ranks or thresholds the score |

  Dietrich et al. use "inclusion error" for both FPR (p. 10) and 1 − PPV (p. 2), so we report both and name them apart.
- **Groups.** The same 25 as P7.
- **Uncertainty.** 95% percentile bootstrap (2,000 resamples of households, seed 10); gaps against the rest resample the
  group and the rest independently, as in P7.
- **Cross-check.** Fairlearn's `MetricFrame` reproduces the group table's point estimates for every group and both
  poverty lines (asserted in the notebook). Fairlearn's `demographic_parity_difference/ratio` and
  `equalized_odds_difference` give the attribute summary.
- **Calibration.** Five equal-count bins of the score, shared by all groups. The stratified gap is the bin-weighted mean
  of the within-bin difference in share poor between two groups, with a bootstrap CI.
- **Blind models.**
  - *Gender-blind:* drops `edjefe`, `edjefa`, `r4h2`, `r4h3`, `r4m1`, `r4m2`, `r4m3`, `female-std` (80 features left).
    The author's `female-head` is not among the 88.
  - *Size-blind* (as Dietrich et al., Annex C, Figure A4): drops `tamviv`, `hhsize`, `hogar_nin`, `hogar_adul`,
    `overcrowding`, all `r4*` counts and the three per-capita ratios (15 features; 73 left). The `-sum` aggregates
    still scale with size; the probe below measures how much size information is left.
  - Both use the author's settings, the same ten folds, and model seed 10. Removing features changes the random draws
    of the retrain too, so the full model is also retrained with seeds 11, 12 and 13 as a noise reference.
  - Changes are scored with a *paired* bootstrap (both models on the same resampled households).
  - *Probe:* a small LightGBM (200 trees, 5-fold CV) predicts the head's sex and a one-person household from each
    feature set; AUC 0.5 = no information, 1.0 = fully revealed.

## 3. Findings

Numbers are for poor = classes 1–2 unless stated. Gaps are against all other households, with 95% CIs.

1. **Overall.**
   - The model selects 27.4% of households for a poverty rate of 22.3%.
   - Exclusion error 37% [33, 41]; inclusion error 17% [16, 19]; 49% [45, 52] of selected households are not poor.
   - With classes 1–3 eligible: 34.3% poor, 43.8% selected, exclusion error 22%, and 39% of selected not poor.
2. **Most gaps follow the base rates.** Groups with more poverty get lower exclusion error and higher inclusion error:

   | Group | Truly poor | Selected | Exclusion error (gap) | Inclusion error (gap) | Not poor among selected |
   |---|---|---|---|---|---|
   | Female head | 26.9% | 33.3% | 29% (−14 [−22, −7]) | 20% (+4 [0, +7]) | 43% |
   | Male head | 19.4% | 23.6% | 44% (+14 [+7, +22]) | 16% | 54% |
   | Head under 30 | 27.4% | 38.6% | 20% (−19 [−29, −9]) | 23% | 43% |
   | Head 60+ | 22.4% | 25.0% | 46% (+13 [+5, +21]) | 17% | 52% |
   | Rural | 27.0% | 40.1% | 29% (−13 [−21, −6]) | 29% (+15 [+12, +19]) | 52% |
   | Urban | 20.5% | 22.4% | 42% | 13% | 46% |
   | Central region | 16.9% | 19.0% | 46% (+16 [+9, +23]) | 12% (−15 [−18, −11]) | 52% |
   | 1 member | 17.9% | 16.6% | 58% (+23 [+11, +36]) | 11% (−7 [−11, −3]) | 55% |
   | Female / Rural | 34.5% | 49.2% | 19% (−21 [−30, −12]) | 32% (+16 [+10, +24]) | 43% |
   | Male / Urban | 17.4% | 17.8% | 50% (+18 [+10, +26]) | 11% (−11 [−14, −8]) | 51% |

   - Higher-base-rate groups also tend to have higher PPV (female heads: 57% of those selected are poor, against 46% for
     male heads). This is the direction expected when one score is applied to groups with different base rates.
   - **Calibration within groups.** At the same score, groups are poor at about the same rate. The stratified gaps are
     +1.9 points [−0.8, +4.5] (female − male), −2.5 [−5.4, +0.1] (rural − urban) and −0.9 [−5.4, +3.5]
     (one-person − larger). The one visible difference is in the top score bin, where 64% of female-headed and 50% of
     male-headed households are poor.
   - Chouldechova shows that when prevalence differs, equal PPV and equal FPR/FNR can't all hold. Kleinberg et al.
     show that a score calibrated within groups can't also balance the average score of the positive and of the
     negative class unless base rates are equal or prediction is perfect. So equal exclusion errors would need
     different treatment at the same score (e.g. group-specific thresholds). That is a policy choice, not a bug fix.
3. **Two gaps go beyond the base rates.**
   - **Rural over-selection.**
     - Rural households: 40.1% selected for 27.0% poor, i.e. +13 points over-selection against +2 urban (gap +11
       [+7, +15]).
     - Despite more poverty, the share of their selected households that are not poor is no lower: 52% against 46%,
       not significant.
     - Male/rural has the highest such share of any group: 57%, gap +12 [+4, +19].
     - Regions outside Central are all over-selected (+6 to +14 points).
     - This matches P7's rural shift towards poorer classes (signed error −0.45), and the calibration gap leans the
       same way (−2.5, borderline).
   - **One-person households.**
     - They are the only group selected less often than it is poor (−1.3 points; gap −7 [−12, −3]).
     - 58% of their poor households are missed.
     - In the lowest score bin, 9% of them are poor, against 4% of larger households. This is not significant overall.
4. **The eligibility line matters** (classes 1–3 as poor).
   - The sex and area gaps remain: exclusion error −6 [−11, −1] for female heads and −16 [−21, −11] for rural households.
   - The extra exclusion of one-person households (22%, gap +0) and heads aged 60+ (19%, gap −5, n.s.) disappears.
     Most of their missed poor households are placed in class 3: 58% for one-person households and 61% for heads
     aged 60+, against 52% for all households.
   - Heads aged 45–59 now have the highest exclusion error of the groups checked (31%, gap +12 [+6, +17]).
   - Large households (7+) are selected at 75% for 54% poor.
5. **Fairlearn attribute summary** (largest minus smallest group):

   | Attribute | Groups | Base-rate diff. | DP diff. | DP ratio | Equalized-odds diff. | PPV diff. |
   |---|---|---|---|---|---|---|
   | Head's sex | 2 | 0.075 | 0.096 | 0.711 | 0.145 | 0.111 |
   | Head's age | 4 | 0.087 | 0.159 | 0.589 | 0.264 | 0.090 |
   | Urban / rural | 2 | 0.065 | 0.177 | 0.558 | 0.155 | 0.055 |
   | Region | 6 | 0.163 | 0.249 | 0.433 | 0.223 | 0.096 |
   | Household size | 5 | 0.178 | 0.248 | 0.401 | 0.294 | 0.158 |
   | Disabled member | 2 | 0.128 | 0.111 | 0.698 | 0.069 | 0.084 |
   | Head's sex × area | 4 | 0.171 | 0.314 | 0.362 | 0.309 | 0.146 |

   For area, the selection-rate gap (0.177) is almost three times the base-rate gap (0.065), the same over-selection
   as in finding 3.
6. **The score is not a probability.**
   - P(1) + P(2) spans 0.28–0.66, with a mean of 0.46 against a 22.3% poverty rate. This is a side effect of the
     balanced class weights.
   - The share poor rises from about 4% in the lowest score bin to about 57% in the highest.
   - Any use of the score as a probability (e.g. the author's "confidence") or as a ranking under a budget should
     first recalibrate it.
7. **Gender-blind model** (80 features; same folds; seed 10).

   | Metric | Full (range over 4 seeds) | Gender-blind: change [95% CI] | Size-blind: change [95% CI] |
   |---|---|---|---|
   | Macro F1, all | 0.440 (0.434–0.446) | +0.002 [−0.013, +0.018] | −0.011 [−0.029, +0.006] |
   | Exclusion error, female head | 0.294 (0.265–0.307) | −0.010 [−0.046, +0.027] | +0.000 [−0.034, +0.035] |
   | Exclusion error, male head | 0.439 (0.439–0.462) | −0.009 [−0.046, +0.028] | +0.037 [−0.008, +0.080] |
   | Gap in extreme-poverty recall (F − M) | 0.302 (0.256–0.342) | −0.019 [−0.122, +0.086] | −0.042 [−0.160, +0.072] |
   | Gap in signed error (F − M) | −0.143 (−0.149 to −0.103) | +0.044 [+0.003, +0.084] | +0.023 [−0.022, +0.066] |
   | Gap in inclusion error (F − M) | 0.037 (0.027–0.040) | −0.024 [−0.046, −0.001] | +0.005 [−0.020, +0.030] |
   | Exclusion error, one-person | 0.580 (0.565–0.594) | −0.029 [−0.113, +0.050] | +0.000 [−0.083, +0.085] |
   | Gap in signed error (1 vs 2+ members) | 0.116 (0.065–0.116) | −0.095 [−0.168, −0.026] | −0.061 [−0.131, +0.008] |
   | Gap in inclusion error (rural − urban) | 0.155 (0.155–0.163) | −0.014 [−0.042, +0.014] | −0.018 [−0.045, +0.012] |

   - Accuracy is unchanged. Pooled OOF macro F1 is 0.4417; the author-style CV score is 0.4572 against 0.4529.
     **Dropping the gender proxies costs nothing.**
   - The sex gaps in exclusion error and extreme-poverty recall don't move.
   - The sex gaps in signed error and inclusion error shrink a little. Both changes are just outside the seed range and
     their CIs only just exclude zero: **small, at the edge of noise**.
   - The one-person signed-error shift shrinks from +0.116 to +0.020, outside the seed range. The gender-proxy set
     includes the `r4*` age-by-sex counts, which also describe household composition, so this is a size effect as much
     as a sex effect. Their exclusion error doesn't change.
   - **Unawareness fails.** The probe recovers the head's sex from the 80 remaining features with AUC 0.83; the 8
     proxies alone give 0.999.
   - P7's hypothesis is therefore not supported: the sex gap does not come through the named proxies.
8. **Size-blind model** (73 features).
   - Macro F1 0.4287, below the seed range (0.4338–0.4456); the change against the full model is not significant.
   - No gap changes beyond noise.
   - The probe identifies one-person households from the remaining features with AUC 1.00, so size is still fully
     available (e.g. through the `-sum` aggregates). Dietrich et al.'s test can't separate the model's use of size here.
9. **Retraining noise** (four model seeds, same folds).
   - Author-style CV score 0.4448–0.4580; pooled OOF macro F1 0.4338–0.4456.
   - Male-headed extreme-poverty recall 19–27%.
   - Useful for P9.
10. **Multiple comparisons.** The "which gaps exclude zero" table covers 25 groups × 4 metrics, about 100 checks, so
    about five would exclude zero by chance. The findings above are well clear except where marked borderline.

## 4. Interpretation: Dietrich et al.'s four sources of a gap

Dietrich et al. (p. 6) separate four sources of a difference in predictions between groups.

| Source | Can we measure it? | What we found |
|---|---|---|
| Base-rate difference | Yes | Most gaps follow it, and the score is about equally calibrated across groups |
| Label bias | Only hints | 85 households where members disagree with the head's label (draft Section 2), concentrated in poor classes. The label's construction is undocumented |
| Stability over time | No | One survey snapshot |
| Estimation error | Partly | The blind models show the sex gaps don't run through the named proxies. Rural over-selection and one-person exclusion go beyond base rates: candidates for estimation error, for P10 |

## 5. Decision: skip P8b (welfare-weighted targeting)

The plan marks P8b "Cut first".

**Decided 2026-12-12: P8b is skipped.**
- Its cheap part, the ordinal-distance table (poor households placed 2+ classes too high), is already in P7: the
  confusion matrices for all groups and "extremely poor placed in class 4" by sex (10% against 19%) and for one-person
  households (30%).
- The welfare weights would rest on an invented value per class, and we have about three days left.

## 6. Notes for later phases

- **P9.**
  - `results/p8_variant_oof.csv` holds three more model seeds of the full model on the same folds (`full, seed 11/12/13`).
  - Combine them with fold-seed reruns (`model_gbm_oof(..., fold_seed=s)`) for the stability analysis.
  - `model_gbm_oof` now takes `model_seed`.
- **P10 (SHAP).**
  - Which of the 80 non-proxy features still carry the head's sex (probe AUC 0.83)? Check marital status and spouse
    features (`estadocivil*`, `parentesco2-std`); this hasn't been checked yet.
  - Which features drive the rural over-selection? Compare SHAP for non-poor rural and urban households that are
    selected.
  - Which features keep the one-person poor from being selected? Look at the `r4*` counts, given the gender-blind
    result above.
- **P11 / Section 5b, recommendations this supports:**
  - choose the eligibility line knowingly, because it decides who bears the exclusion (older and one-person
    households);
  - monitor exclusion error by household size, head's age and region, not only by sex;
  - check the rural over-selection against a budget;
  - recalibrate the score before treating it as a probability;
  - dropping `edjefe`/`edjefa` costs nothing but doesn't fix any gap, so unawareness isn't a fix.
- **Not done:** the Virny (Lab 6) cross-check. The Fairlearn cross-check already confirms every group metric.

## 7. Claims checked in the papers

- **Dietrich et al. (2024)**, PDF pages of `docs/predicting-social-assistance-beneficiaries.pdf`:
  - inclusion and exclusion errors defined as "the percentage of intended beneficiaries not reached" and "the share of
    beneficiaries that should not benefit" (p. 2);
  - "13% of non-poor households are wrongly tagged as poor (inclusion error)" (p. 10);
  - the four sources (base rate difference, label bias, stability, estimation error) (p. 6);
  - PMTs trained without household size are compared in Annex C, Figure A4 (main text p. 13; figure on p. 26).
- **Chouldechova (2017)**, *Big Data* 5(2):153–163, doi:10.1089/big.2016.0047 (metadata checked on Crossref).
  Checked in arXiv:1703.00056, PDF pages:
  - Definition 2, predictive parity (equal PPV), and Definition 3, error rate balance (equal FPR and FNR) (p. 4);
  - §2.3: "predictive parity is incompatible with error rate balance when prevalence differs across groups" (p. 5).
- **Kleinberg, Mullainathan and Raghavan (2017)**, ITCS 2017, LIPIcs 67, 43:1–43:23, doi:10.4230/LIPIcs.ITCS.2017.43
  (metadata checked on DataCite). Checked in arXiv:1609.05807v2, PDF pages:
  - conditions (A) calibration within groups, (B) balance for the negative class and (C) balance for the positive class
    (p. 4);
  - Theorem 1.1: all three only with perfect prediction or equal base rates (p. 5).

  The page numbers are the arXiv versions'. The published versions paginate differently.

## 8. Draft text for Section 4b (adapt freely)

Assumes the figure label `fig:error-rates-by-group` and table label `tab:p8blind`. Two new references go into the bibliography
(below).

```latex
\subsection{Fairness}
Eligibility for aid is a yes-or-no decision, so we binarise the classes: households in extreme or moderate poverty
are poor, and the model selects a household when it predicts one of these two classes. Each error measure matters to
a different stakeholder. The exclusion error, the share of poor households not selected, is the harm to households: a
poor family that is screened out loses aid. The inclusion error, the share of non-poor households selected, and the
share of selected households that are not poor are costs to the funder and taxpayers; Dietrich
et al.~\cite{dietrich2024} use ``inclusion error'' for both. We also report each group's selection rate next to its
share of poor households. Equal selection rates (demographic parity) are not a sensible goal here, because the groups
differ in how poor they are.

Overall the model selects 27.4\% of households for a poverty rate of 22.3\%. It misses 37\% of poor households, and
49\% of the households it selects are not poor. Most gaps between groups follow the base rates
(Figure~\ref{fig:error-rates-by-group}): groups with more poverty have lower exclusion error and higher inclusion error. Poor
households with a male head are missed more often than those with a female head (44\% against 29\%; the 95\% interval
of the gap is 7 to 22 points), urban ones more often than rural ones (42\% against 29\%), and the rate rises from
20\% for heads under 30 to 46\% for heads aged 60 or over. At the same predicted poverty score, female- and
male-headed, rural and urban, and one-person and larger households are poor at about the same rate (all differences
within 2.5 points, with intervals that include zero). When base rates differ, equal precision cannot coexist with
equal false positive and false negative rates~\cite{chouldechova2017}, and a score calibrated within groups cannot
give the poor, or the non-poor, the same average score in every group~\cite{kleinberg2017}. Equal exclusion errors
would therefore require treating households differently at the same score, which is a policy choice rather than a
fix to the model.

Two gaps go beyond the base rates. Rural households are selected at 40\% for a poverty rate of 27\%, 13 points over
their need against 2 for urban households, and despite their higher poverty the share of selected rural households
that are not poor is no lower. One-person households are the only group selected less often than it is poor, and 58\%
of their poor households are missed (gap 11 to 36 points), in line with Dietrich et al.'s finding that smaller
households are less likely to be selected~\cite{dietrich2024}. Where the eligibility line is drawn decides who bears
these errors: if the vulnerable class is also eligible, the extra exclusion of one-person households and of heads
aged 60 or over disappears, because most of their missed poor households are placed in that class, while the gaps by
sex and area remain. The predicted poverty score is also not a probability: it spans only 0.28 to 0.66, with a mean of
0.46 against a poverty rate of 22\%, a side effect of the balanced class weights.

The model never sees the head's sex, but eight of its features carry information about it, most directly
\var{edjefe} and \var{edjefa}. Retrained without them, the model's macro F1 is unchanged (0.442 against 0.440; four
seeds of the full model give 0.434 to 0.446), and the gaps by sex in exclusion error and in the recall of extreme
poverty do not move (Table~\ref{tab:p8blind}). Removing the features does not make the model blind either: a probe
model still recovers the head's sex from the remaining 80 features with an AUC of 0.83. Following Dietrich
et al.~\cite{dietrich2024}, we also retrained without the 15 household-size features. No gap changes beyond noise,
but the remaining features still identify one-person households perfectly, so this test cannot isolate how the model
uses size. Of the four sources of a gap that Dietrich et al.\ distinguish (a true difference in base rates, label
bias, instability over time and estimation error), our data can measure only the first, and most gaps track it. The
rural over-selection and the exclusion of one-person households go beyond it, and Section~4c looks at which features
drive them.
```

Figure and table:
```latex
\begin{figure*}[t]
  \centering
  \includegraphics[width=\textwidth]{fig_error_rates_by_group.pdf}
  \caption{Poor (classes 1--2) and selected households, exclusion error and inclusion error by group
  (out-of-fold predictions, 95\% bootstrap intervals). Reference lines show the values for all households.}
  \label{fig:error-rates-by-group}
\end{figure*}

\begin{table}[t]
  \centering\small
  \caption{Blind models against the full model. Changes are paired bootstrap estimates with 95\% intervals; the
  range is over four seeds of the full model.}
  \label{tab:p8blind}
  \begin{tabular}{lccc}
    \toprule
    & Full (seed range) & Gender-blind & Size-blind \\
    \midrule
    Macro F1 & 0.440 (0.434--0.446) & $+0.002$ [$-0.013$, $+0.018$] & $-0.011$ [$-0.029$, $+0.006$] \\
    Excl.\ error, female head & 29.4\% (26.5--30.7) & $-1.0$ [$-4.6$, $+2.7$] & $+0.0$ [$-3.4$, $+3.5$] \\
    Excl.\ error, male head & 43.9\% (43.9--46.2) & $-0.9$ [$-4.6$, $+2.8$] & $+3.7$ [$-0.8$, $+8.0$] \\
    Excl.\ error, one-person & 58.0\% (56.5--59.4) & $-2.9$ [$-11.3$, $+5.0$] & $+0.0$ [$-8.3$, $+8.5$] \\
    Signed-error gap, F$-$M & $-0.14$ ($-0.15$ to $-0.10$) & $+0.04$ [$+0.00$, $+0.08$] & $+0.02$ [$-0.02$, $+0.07$] \\
    \bottomrule
  \end{tabular}
\end{table}
```

The calibration figure (`fig_calibration_by_group.pdf`) is an appendix candidate.

Bibliography entries (same style as the draft's):
```latex
\bibitem{chouldechova2017}
A.~Chouldechova.
\newblock Fair prediction with disparate impact: A study of bias in recidivism prediction instruments.
\newblock \emph{Big Data}, 5(2):153--163, 2017.
\newblock \url{https://doi.org/10.1089/big.2016.0047}.

\bibitem{kleinberg2017}
J.~Kleinberg, S.~Mullainathan, and M.~Raghavan.
\newblock Inherent trade-offs in the fair determination of risk scores.
\newblock In \emph{8th Innovations in Theoretical Computer Science Conference (ITCS 2017)}, volume~67 of
\emph{LIPIcs}, pages 43:1--43:23, 2017.
\newblock \url{https://doi.org/10.4230/LIPIcs.ITCS.2017.43}.
```
