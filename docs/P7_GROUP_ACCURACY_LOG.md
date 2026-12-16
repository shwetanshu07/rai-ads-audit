# P7 log: accuracy across groups (report Section 4a)

Written 2026-12-12. Covers plan phase P7 (`docs/PROJECT_PLAN.md`). The input is the out-of-fold (OOF) predictions from
P6 (`results/oof_predictions.csv`). Nothing is retrained.

---

## 1. What P7 produced

| File | What it is |
|---|---|
| [`audit.ipynb`](../audit.ipynb), section "P7" | Self-contained: reads the OOF table, so it runs without the rest of the notebook (about 1 min). Saved with outputs. |
| `results/p7_group_metrics.csv` | One row per group (plus "All households"). Every metric, its 95% CI, and its gap against all other households with CI. |
| [`docs/figures/fig_accuracy_by_group.pdf`](figures/fig_accuracy_by_group.pdf) | Full width. Macro F1 and recall of classes 1 and 2 by group, with CIs. |
| [`docs/figures/fig_confusion_by_group.pdf`](figures/fig_confusion_by_group.pdf) | Column width. Row-normalised confusion matrices for female/male heads and rural/urban. |
| [`docs/figures/fig_confusion_all_groups.pdf`](figures/fig_confusion_all_groups.pdf) | Full width, for the appendix. Confusion matrices for all 25 groups. |

## 2. Method

- **Unit.** Households, with the head's label, scored on the OOF predictions (one per labelled household, from the fold
  model that did not train on it).
- **Groups** (as in the draft's Section 2):
  - head's sex and age band;
  - urban/rural;
  - region;
  - household size;
  - a disabled member;
  - head's sex × area.

  That makes 25 groups. The smallest is 7+ members, with n = 87; the smallest class count in any group is 13. All
  groups pass the n ≥ 30 rule.
- **Metrics and why:**

  | Metric | Why |
  |---|---|
  | Macro F1 | The system's own goal |
  | Recall per class | A poor household placed in a richer class loses aid. Recall is computed within the true class, so it doesn't depend on a group's class mix |
  | Accuracy and macro F1 next to a majority-class baseline | Is the model better than always predicting the group's most common class? |
  | Signed error | Predicted − true class (positive = placed *less poor*): mean for direction, SD for spread. This follows Goodman et al.'s shifted-or-noisier question |

- **Class-weighted signed error.** A group's raw mean signed error depends on its class mix: an extremely poor
  household can only be placed too high, a non-vulnerable one only too low. So the mean and SD are computed within each
  true class and weighted by the overall class shares (7.5 / 14.9 / 11.9 / 65.7%).
- **Intervals.** Percentile bootstrap, 2,000 resamples of households, seed 10. The gap CIs resample the group and the
  rest independently. They hold the predictions fixed; retraining variation is P9's job.
- **Check.** The confusion-matrix metrics are vectorised for speed. Overall macro F1 matches sklearn (0.4398).

## 3. Findings

1. **The model beats a trivial rule on its own goal everywhere, but not on accuracy.**
   - Macro F1 is 0.37–0.48 against a majority-class baseline of 0.16–0.21, in all 25 groups.
   - Accuracy is *below* that baseline in 24 of 25 groups (61.0% against 65.7% overall). The balanced class weights
     trade accuracy on class 4 for recall on the poorer classes.
2. **Head's sex: the gap runs the opposite way to the proposal's hypothesis.**

   | | Female head (n = 1,163) | Male head (n = 1,810) | Gap (95% CI) |
   |---|---|---|---|
   | Macro F1 | 0.469 | 0.406 | +0.063 [+0.020, +0.105] |
   | Recall, extreme poverty | 54% | 24% | +30 pts [+17, +43] |
   | Recall, moderate poverty | 38% | 40% | not significant |
   | Extremely poor placed in class 4 | 10% | 19% | |
   | Class-weighted signed error | −0.25 | −0.11 | −0.14 [−0.21, −0.08] |
   | SD of signed error | 1.01 | 1.01 | +0.00 |

   The model places female-headed households about 0.14 classes poorer than male-headed ones of the same true class.
   The spread is identical, so this is a **shift, not noise**. Goodman et al. found the reverse pattern: estimates for
   female-headed households mis-estimated in both directions, not biased one way.
3. **Head's age.**
   - Extreme-poverty recall is 81% for heads under 30, falling to 19% for heads aged 60 or over.
   - Most of the older heads' misses are one class up: 46% are placed in moderate poverty, which still counts as poor
     if classes 1–2 are eligible. P8's exclusion error is the right measure of who falls out.
4. **Household size.**
   - One-person households (n = 386) have the lowest moderate-poverty recall of any group (22%), and 20% for extreme
     poverty.
   - 30% of their extremely poor households are placed non-vulnerable, the highest share of any group.
   - They are also placed *less* poor than others (signed-error gap +0.12 [+0.03, +0.21]).
   - This is in line with Dietrich et al.: smaller households with the same consumption are less likely to be
     selected by a PMT.
5. **Area and region: similar macro F1, different direction.**
   - Macro F1 is close for rural and urban households: 0.426 against 0.442, gap not significant.
   - Rural households are placed poorer than they are: signed error −0.45 against −0.06 for urban (gap −0.38
     [−0.46, −0.31]). Their errors are also more spread (SD 1.11 against 0.95).
   - Every region outside Central leans the same way (−0.17 to −0.56, against −0.03 for Central).
   - Only 59% of non-vulnerable rural households are predicted non-vulnerable, against 79% of urban ones. This points
     to inclusion errors in rural areas (P8).
   - Pacífico Central has the lowest macro F1 of any group (0.368; gap −0.078 [−0.150, −0.009]), but only just clears
     zero.
6. **Head's sex × area.**
   - Of the four combinations, male/urban has the lowest extreme-poverty recall (20%) and male/rural the lowest macro F1
     (0.389; gap −0.063 [−0.111, −0.016]).
   - Female/rural is placed poorest: signed error −0.59.
7. **Caveat: multiple comparisons.** There are 25 groups × 4 metrics, about 100 interval checks, so around five would
   exclude zero by chance. The findings above are far from zero; borderline ones (Pacífico Central, recall 2 for heads
   aged 30–44) shouldn't be leaned on.

## 4. Decision: skip P7b (sample-size test)

P7b was planned to test whether a *smaller* group doing *worse* is explained by too little training data for it. The
proposal named female-headed households.

**Decided 2026-12-12: P7b is skipped, and the report says why.**
- The smaller group, female-headed households, does *better*.
- The group that does worse, male-headed households, is the larger one.
- So the question P7b answers doesn't arise for head's sex.
- The other weak groups are borderline, or the explanation already points elsewhere:
  - one-person households fit Dietrich et al.'s household-size mechanism;
  - Pacífico Central is barely significant.
- The real open question is *why* extremely poor male-headed and older-headed households are missed. That's what the
  P8 blind model and the P10 SHAP comparison address.

## 5. Notes for P8 and P10

- **Hypothesis for the P8 blind model.** The shift towards poorer classes for female-headed households comes through
  the gender proxies the model uses: `edjefa`/`edjefe`, the `r4h*`/`r4m*` counts and `female-std`. The `female-head`
  column itself isn't among the 88 features. If the blind model removes the shift and narrows the recall gap, the
  model is using sex as a poverty signal.
- **For P8.** Expect higher inclusion error in rural areas and for female-headed households (they're placed poorer),
  and higher exclusion error for male-headed, older-headed and one-person households.
- **For P10.** Compare mean |SHAP| for female- and male-headed and for young- and old-headed households among the
  *extremely poor*, to see which features keep the model from recognising older and male-headed extreme poverty.

## 6. Claims checked in the papers

Checked against the PDFs in `docs/`. The page numbers are PDF pages.
- **Goodman et al. (2025).**
  - R² 0.85 for male-headed against 0.75 for female-headed households; "roughly half" of the gap is driven by the
    smaller number of female-headed households (abstract, p. 1).
  - "Poverty rates may not be uniformly biased upwards or downwards based on gender, there is a greater likelihood
    that women's poverty rates will be mis-estimated (upwards or downwards)" (p. 12).
  - Their unit is a survey cluster's wealth index estimated from geospatial data, not households. Keep the comparison
    loose.
- **Dietrich et al. (2024).** "Smaller households with the same consumption level are less likely to be selected by
  the PMT" (p. 13). This comes from recall bias in consumption measurement in their study, a different mechanism from
  ours.

## 7. Draft text for Section 4a (adapt freely)

Labels assume the final report keeps the draft's `sec:groups` and adds `fig:accuracy-by-group` / `fig:confusion-by-group`. The P7b sentence
assumes we skip P7b (§4).

```latex
\subsection{Accuracy across groups}
We evaluate the out-of-fold predictions for the 2,973 labelled households (Section~3) in the groups of
Section~\ref{sec:groups} and in the four combinations of the head's sex and area. We report macro F1 because it is
the system's stated goal, and the recall of each class because a poor household placed in a richer class loses aid.
Recall is measured within each true class, so unlike macro F1 and accuracy it does not depend on how common each class
is in a group. All intervals are 95\% bootstrap intervals over households.

On its own goal the model beats a trivial rule in every group: its macro F1 of 0.37 to 0.48 is about twice that of
always predicting the group's most common class (0.16 to 0.21). By plain accuracy it does worse than that rule in 24 of
25 groups (61.0\% against 65.7\% overall), because the balanced class weights trade accuracy on the large
non-vulnerable class for recall on the poorer ones.

The largest gaps are in the recall of extreme poverty (Figure~\ref{fig:accuracy-by-group}). It is 54\% for female-headed households
and 24\% for male-headed ones (a gap of 30 points, 95\% CI 17 to 43), and it falls from 81\% for heads under 30 to
19\% for heads aged 60 or over. One in five extremely poor male-headed households is placed in the non-vulnerable
class, against one in ten female-headed ones (Figure~\ref{fig:confusion-by-group}). One-person households have the lowest recall of
moderate poverty (22\%), and 30\% of their extremely poor households are placed in the non-vulnerable class,
more than in any other group. Macro F1 shows the same gap for the head's sex (0.469 against 0.406, CI of the gap 0.020 to
0.105) but differs little by age, area or household size.

To see whether the model is shifted or just less precise for a group, we split the signed class error (predicted minus
true class) into its mean and standard deviation, computed within each true class and weighted by the overall class
shares so that groups with different poverty rates can be compared. For cluster-level wealth estimates from
geospatial data, Goodman et al.~\cite{goodman2025} found that women's poverty was more likely to be mis-estimated in
either direction rather than biased one way. Here the spread is the same for female- and male-headed households (SD
1.01), but female-headed households are placed 0.14 classes poorer than male-headed households of the same true class
(CI 0.08 to 0.21). Rural households are shifted further: 0.45 classes poorer than their true class on average, against
0.06 for urban households, and with more spread (SD 1.11 against 0.95); only 59\% of non-vulnerable rural households
are predicted non-vulnerable, against 79\% of urban ones. One-person households lean the other way and are placed less
poor than other households (by 0.12 classes, CI 0.03 to 0.21), in line with Dietrich et al.~\cite{dietrich2024}, who
found that smaller households with the same consumption are less likely to be selected by a PMT.

The proposal asked whether gaps for female-headed households come from their smaller share of the training data.
Since the smaller group fares better, that explanation does not apply, and we did not run the planned retraining test.
Section~4b asks instead whether the shift comes through the gender proxies the model uses. With about 100 interval
checks, a few would exclude zero by chance; the gaps reported here are well clear of zero. The intervals hold the
predictions fixed, and Section~4c checks how much they move when the model is retrained.
```

Figures:
```latex
\begin{figure*}[t]
  \centering
  \includegraphics[width=\textwidth]{fig_accuracy_by_group.pdf}
  \caption{Macro F1 and recall of the two poorest classes by group (out-of-fold predictions, 95\% bootstrap
  intervals). The dashed line is the value for all households.}
  \label{fig:accuracy-by-group}
\end{figure*}

\begin{figure}[t]
  \centering
  \includegraphics[width=\columnwidth]{fig_confusion_by_group.pdf}
  \caption{Where each class's households end up (row percentages), by head's sex and by area.}
  \label{fig:confusion-by-group}
\end{figure}
```
