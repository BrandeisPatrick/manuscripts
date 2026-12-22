# Reading the figures

Except where marked, intervals are pointwise 95% percentile intervals from 20,000 paired bootstrap draws. The unit of resampling is a situation within topic. The release comparison uses responses under a 512-token ceiling. Figures 4 and 9 include a second budget. Figure 11 uses shorter open-model responses. Figure 2 uses a discrete convolution. Figure 3 uses 200,000 draws. Some estimates also appear in the original study figures with 20,000 draws, so their 95% percentile endpoints can differ slightly. The samples and point estimates are identical in those comparisons.

## Figure 1. The same replies, scored by block position

Opus 4.8 minus Opus 5, in percentage points. A positive number means more successes at 4.8. A success requires an accepted function in the selected complete Python or unlabeled block. Each release has 384 responses to the same 96 problems. These replies used the opposite placement of each instruction. Each interval uses 20,000 paired whole-problem bootstrap draws with tail area 0.025/3.

| Block | Opus 4.8 | Opus 5 | Difference [98.33% interval] |
|---|---:|---:|---:|
| First | 352 | 160 | 50.00 [42.97, 57.03] |
| Last | 98 | 143 | −11.72 [−21.61, −1.82] |
| First minus last | 254 | 17 | 61.72 [54.43, 69.01] |

[Counts](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/stress_counts.csv)


[Paired intervals](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/stress_intervals.csv)


[Three decisions](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/stress_decision.json)

## Figure 2. When the selection rule reverses the ranking

On the matched problems with opposite positions, positive values favor 4.8. Each gap is 4.8 minus 5 in percentage points. The final column is the first-block gap minus the last-block gap. The first group allows unlabeled blocks. The next requires explicit Python labels. The pooled estimate uses 384 replies per release and individual instructions 192 each. These are post hoc, pointwise 95% intervals computed by convolution, distinct from the adjusted intervals in Figure 1.

| Eligible blocks | Instruction | First gap | Last gap | Difference |
|---|---|---:|---:|---:|
| Python or unlabeled | Both | 50.00 [44.01, 55.99] | −11.72 [−20.05, −3.39] | 61.72 [55.73, 67.71] |
| Python or unlabeled | Code 1 | 35.94 [27.60, 44.27] | −25.00 [−36.46, −13.54] | 60.94 [52.60, 68.75] |
| Python or unlabeled | Code 2 | 64.06 [56.77, 71.35] | 1.56 [−7.29, 10.94] | 62.50 [54.69, 70.31] |
| Python tag required | Both | 50.00 [44.01, 55.99] | 15.36 [6.51, 23.96] | 34.64 [28.91, 40.36] |
| Python tag required | Code 1 | 36.46 [28.13, 44.79] | −9.38 [−20.83, 2.08] | 45.83 [37.50, 54.17] |
| Python tag required | Code 2 | 63.54 [56.25, 70.83] | 40.10 [30.21, 50.00] | 23.44 [16.67, 30.73] |

[Discrete bootstrap checks](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/scope_intervals.csv)


[Individual instructions and labels](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/scope_counts.csv)

## Figure 3. How the reported 4.8-to-5 gap changes with the reader

Each cell gives the percentage point gap (4.8 minus 5) with a pointwise 95% interval. All three panels use standard requests at 512 tokens. Each release contributed 384, 96 and 384 coding replies, respectively. The final column uses the assigned positions. These intervals use 200,000 draws. Figures 5, 7 and 9 use the original 20,000 draws, which can change a percentile endpoint without changing the estimate. The last two rows change only the selection within an identical list of eligible complete blocks.

| Rule | Initial | Transfer | Matched, assigned |
|---|---:|---:|---:|
| Function | 15.89 [11.46, 20.57] | 3.13 [0.00, 8.33] | 15.10 [10.42, 20.05] |
| Any complete | 47.40 [40.63, 54.17] | 18.75 [9.38, 28.13] | 46.35 [38.54, 53.91] |
| CommonMark | 36.98 [30.73, 43.23] | 17.71 [9.38, 26.04] | 35.16 [28.39, 41.93] |
| Last pair | −5.21 [−12.24, 2.08] | −12.50 [−25.00, 0.00] | −9.90 [−17.97, −1.82] |
| First complete | 47.14 [40.36, 53.91] | 18.75 [9.38, 28.13] | 46.09 [38.28, 53.65] |
| Last complete | −9.64 [−17.71, −1.30] | −12.50 [−26.04, 1.04] | −9.90 [−18.49, −1.30] |

[Six rules and 15 paired differences per panel](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/selection_contrasts.csv)


[Counts by release](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/selection_counts.csv)

## Figure 4. Block selection when the request or the cap changes

Transfer study, 48 problems, 96 replies per release in each condition. The counts are replies with multiple eligible complete blocks. The final column subtracts the last-block gap from the first-block gap in percentage points with a pointwise 95% interval.

| Cap | Request | Multiple, 4.8 | Multiple, 5 | Difference of gaps |
|---|---|---:|---:|---:|
| 512 | Standard | 47 | 17 | 31.25 [19.79, 41.67] |
| 512 | Code first | 3 | 0 | 3.13 [0.00, 6.25] |
| 1,536 | Standard | 43 | 31 | 11.46 [−2.08, 23.96] |
| 1,536 | Code first | 4 | 1 | 3.13 [−1.04, 7.29] |

Code first minus standard at each cap, paired within problem. Negative differences mean less separation between the two release gaps.

| Cap | Change in H (pp) with 95% interval |
|---|---:|
| 512 | −28.13 [−38.54, −16.67] |
| 1,536 | −8.33 [−21.88, 7.29] |

[Reader gaps and paired prompt comparisons](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/stress_intervals.csv)


[Counts under each condition](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/stress_counts.csv)

## Figure 5. Coding replies on the 96 new problems

Matched replication at 512 tokens, assigned positions. Each release contributed 384 coding replies. Measure A compares the first 128 normalized characters using scaled squared MMD. B and C give percentage point losses for a standalone function and a function in a complete parseable code block. Both use the full reply. The final update provides context for the two planned comparisons. Bars show pointwise 95% intervals.

| Opus update | A. Opening distance | B. Function loss | C. Strict loss |
|---|---:|---:|---:|
| 4.7 to 4.8 | 46.73 [43.32, 50.23] | 2.60 [0.26, 5.21] | 6.25 [1.30, 11.72] |
| 4.8 to 5 | 24.54 [21.83, 27.29] | 15.10 [10.68, 20.05] | 46.35 [38.54, 53.91] |
| 5 to 5.5 | 26.56 [24.21, 29.00] | 23.70 [16.67, 30.99] | 9.64 [2.86, 16.41] |

[Single-step intervals and paired comparisons](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/intervals.csv)

## Figure 6. Does moving the instructions change which update stands out?

Compare 4.8 to 5 with 4.7 to 4.8 on 96 fresh problems. Both columns subtract the earlier step from the middle step. A negative number favors a larger change on the earlier step. The first column is the negative of D. The second is L. The first five rows use 384 coding replies per release with a 512-token cap.

The assigned row uses each problem’s original pair of positions and 98.75% intervals. The next four rows place each of Code 1 and Code 2 before or after the problem on every problem. They share replies and have pointwise 95% intervals.

| Code 1 / Code 2 | A. Opening distance difference (MMD² × 50) | B. Extraction loss difference (percentage points) |
|---|---:|---:|
| Assigned mix | −22.19 [−27.67, −16.58] | 12.50 [4.95, 20.05] |
| Before / before | −20.37 [−24.73, −16.06] | 16.41 [11.20, 21.88] |
| Before / after | −13.42 [−17.54, −9.37] | 13.28 [8.07, 18.23] |
| After / before | −29.32 [−33.89, −24.54] | 11.20 [5.99, 16.67] |
| After / after | −22.37 [−26.84, −17.88] | 8.07 [1.82, 14.06] |

The four single-instruction rows below use the same replies, 192 per release in each row. These post hoc estimates use pointwise 95% intervals.

| Individual instruction | A. Opening distance difference | B. Extraction loss difference |
|---|---:|---:|
| Code 1 before | −9.00 [−15.02, −3.14] | 14.06 [8.85, 19.79] |
| Code 1 after | −26.90 [−32.96, −20.59] | 3.65 [−2.60, 9.38] |
| Code 2 before | −31.74 [−37.02, −26.32] | 18.75 [10.42, 27.08] |
| Code 2 after | −17.83 [−23.65, −11.95] | 12.50 [3.13, 21.35] |

[Breakdown by individual instruction](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/wording.csv)


[Paired intervals by placement](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/intervals.csv)


[Counts by version](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/levels.csv)

## Figure 7. Opening change and loss of extractable functions in the first study

Panel A shows task-centered similarity of changes across two specifications. Panel B shows a second opening distance on coding prompts alone (scaled squared MMD). Panel C gives earlier minus later extraction, in percentage points. Diamonds mark the preselected 4.8 to 5 step. Compare only within columns. The extraction check is exploratory. Each release has 96 situations and 384 code replies. The 4.5 to 4.6 step also changes thinking mode.

| Opus update | Opening change J | Coding distance | Extraction loss |
|---|---:|---:|---:|
| 4.5 → 4.6 | 4.48 [3.72, 5.26] | 18.62 [16.63, 20.67] | 0.00 [0.00, 0.00] |
| 4.6 → 4.7 | 5.25 [4.36, 6.17] | 31.18 [28.01, 34.36] | 0.52 [0.00, 1.30] |
| 4.7 → 4.8 | 9.53 [8.29, 10.80] | 39.74 [36.29, 43.25] | 1.04 [−0.52, 2.60] |
| 4.8 → 5 | 3.36 [2.82, 3.93] | 26.89 [23.91, 29.90] | 15.89 [11.20, 20.57] |
| 5 → 5.5 | 3.64 [3.08, 4.22] | 28.56 [26.01, 31.20] | 11.20 [5.21, 17.19] |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/delivery/results/transition_checks.csv)

## Figure 8. What the code budget leaves visible

Each of the three disjoint categories counts replies out of 384. A capped reply may already contain a parseable function. Missing includes all replies without an extracted function, regardless of stop reason.

| Opus | Extracted, normal stop | Extracted, capped | Missing |
|---|---:|---:|---:|
| 4.5 | 384 | 0 | 0 |
| 4.6 | 384 | 0 | 0 |
| 4.7 | 323 | 59 | 2 |
| 4.8 | 232 | 146 | 6 |
| 5 | 98 | 219 | 67 |
| 5.5 | 79 | 195 | 110 |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/delivery/results/discovery_items.csv)

## Figure 9. Release gaps and changes within Opus 5

A. Each gap is the 4.8 rate minus the 5 rate in percentage points at 512 tokens with the standard request. The first study has 384 replies per release, the follow-up 96. Each release answered 96 problems initially and 48 on transfer. The primary transfer test failed. Intervals are pointwise 95% except the held-out function estimate, which uses the planned 98.33% interval.

| Measure | First study | Held out |
|---|---:|---:|
| Early definition | 26.30 [19.53, 33.07] | 39.58 [31.25, 47.92] |
| Function | 15.89 [11.20, 20.57] | 3.125 [0, 9.375] |
| Strict extraction | 47.40 [40.36, 54.17] | 18.75 [10.42, 28.13] |

[First study and panel differences](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/delivery/results/comparison_panels.csv)


[Follow-up contrasts and interval adjustments](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/delivery/results/heldout_gaps.csv)

B. Within Opus 5 each cell counts occurrences per 96 replies to the same 48 problems. The first measure counts a definition marker within 128 characters. The second counts a parseable function with an argument and a return expression. The third also requires a closed, parseable block. These outcomes can overlap.

| Tokens | Request | Early definition | Function | Strict extraction |
|---:|---|---:|---:|---:|
| 512 | Standard | 28 | 93 | 75 |
| 512 | Code first | 96 | 96 | 93 |
| 1,536 | Standard | 30 | 96 | 96 |
| 1,536 | Code first | 96 | 96 | 96 |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/delivery/results/heldout_levels.csv)

## Figure 10. Repeatability of openings

C is the mean similarity of two rewrite openings minus that for solving and programming, averaged over both specifications and 96 situations. The right column of the figure compares individual tasks between 4.8 and 5. All quantities use a 100-point similarity scale.

| Opus | C | Solve | Code | Rewrite |
|---|---:|---:|---:|---:|
| 4.5 | 0.88 [−1.31, 3.09] | 83.79 | 95.54 | 90.54 |
| 4.6 | 3.36 [1.78, 5.03] | 92.07 | 97.33 | 98.06 |
| 4.7 | 5.59 [2.48, 8.71] | 81.54 | 87.34 | 90.03 |
| 4.8 | 16.45 [13.96, 18.97] | 74.33 | 69.49 | 88.36 |
| 5 | 1.50 [−1.48, 4.43] | 81.90 | 73.32 | 79.11 |
| 5.5 | 14.74 [11.69, 17.85] | 69.03 | 63.07 | 80.79 |

5 minus 4.8 in solve, code and rewrite order is 7.57, 3.83, -9.25.

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/shift/results/opus_intervals.csv)

## Figure 11. Open checkpoints with a known switch

Equal means across sizes on 96 situations, except the final unchanged 9B comparison on 48 situations. Hollow circles mark the two controls.

| Comparison | Excess |
|---|---:|
| Parent to student | 0.35 [0.16, 0.53] |
| Mean to Sum (merge) | 0.99 [0.69, 1.30] |
| Mean to student | 0.07 [−0.08, 0.23] |
| Teacher reweighting | 0.05 [−0.10, 0.21] |
| Alternating checkpoints | 0.07 [−0.09, 0.23] |
| Unchanged 9B | −0.32 [−0.70, 0.02] |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/shift/results/open_windows.csv)
