# Reading the figures

Except where marked, intervals are pointwise 95% percentile intervals from 20,000 paired bootstrap draws. The unit of resampling is a situation within topic. The release comparison uses responses under a 512-token ceiling. Figure 4 includes a second budget and Figure 5 uses shorter open-model responses.

## Figure 1. Opening change and loss of extractable functions

Panel A shows task-centered similarity of changes across two specifications. Panel B shows a second opening distance on coding prompts alone (scaled squared MMD). Panel C gives earlier minus later extraction, in percentage points. Diamonds mark the preselected 4.8 to 5 step. Compare only within columns. The extraction check is exploratory. Each release has 96 situations and 384 code replies. The 4.5 to 4.6 step also changes thinking mode.

| Opus update | Opening change J | Coding distance | Extraction loss |
|---|---:|---:|---:|
| 4.5 → 4.6 | 4.48 [3.72, 5.26] | 18.62 [16.63, 20.67] | 0.00 [0.00, 0.00] |
| 4.6 → 4.7 | 5.25 [4.36, 6.17] | 31.18 [28.01, 34.36] | 0.52 [0.00, 1.30] |
| 4.7 → 4.8 | 9.53 [8.29, 10.80] | 39.74 [36.29, 43.25] | 1.04 [−0.52, 2.60] |
| 4.8 → 5 | 3.36 [2.82, 3.93] | 26.89 [23.91, 29.90] | 15.89 [11.20, 20.57] |
| 5 → 5.5 | 3.64 [3.08, 4.22] | 28.56 [26.01, 31.20] | 11.20 [5.21, 17.19] |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/delivery/results/transition_checks.csv)

## Figure 2. Repeatability of openings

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

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/shift/results/opus_intervals.csv)

## Figure 3. What the code budget leaves visible

Each of the three disjoint categories counts replies out of 384. A capped reply may already contain a parseable function. Missing includes all replies without an extracted function, regardless of stop reason.

| Opus | Extracted, normal stop | Extracted, capped | Missing |
|---|---:|---:|---:|
| 4.5 | 384 | 0 | 0 |
| 4.6 | 384 | 0 | 0 |
| 4.7 | 323 | 59 | 2 |
| 4.8 | 232 | 146 | 6 |
| 5 | 98 | 219 | 67 |
| 5.5 | 79 | 195 | 110 |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/delivery/results/discovery_items.csv)

## Figure 4. Release gaps and changes within Opus 5

A. Each gap is the 4.8 rate minus the 5 rate in percentage points at 512 tokens with the standard request. The first study has 384 replies per release, the follow-up 96. Each release answered 96 problems initially and 48 on transfer. The primary transfer test failed. Intervals are pointwise 95% except the held-out function estimate, which uses the planned 98.33% interval.

| Measure | First study | Held out |
|---|---:|---:|
| Early definition | 26.30 [19.53, 33.07] | 39.58 [31.25, 47.92] |
| Function | 15.89 [11.20, 20.57] | 3.125 [0, 9.375] |
| Strict extraction | 47.40 [40.36, 54.17] | 18.75 [10.42, 28.13] |

[First study and panel differences](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/delivery/results/comparison_panels.csv)


[Follow-up contrasts and interval adjustments](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/delivery/results/heldout_gaps.csv)

B. Within Opus 5 each cell counts occurrences per 96 replies to the same 48 problems. The first measure counts a definition marker within 128 characters. The second counts a parseable function with an argument and a return expression. The third also requires a closed, parseable block. These outcomes can overlap.

| Tokens | Request | Early definition | Function | Strict extraction |
|---:|---|---:|---:|---:|
| 512 | Standard | 28 | 93 | 75 |
| 512 | Code first | 96 | 96 | 93 |
| 1,536 | Standard | 30 | 96 | 96 |
| 1,536 | Code first | 96 | 96 | 96 |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/delivery/results/heldout_levels.csv)

## Figure 5. Open checkpoints with a known switch

Equal means across sizes on 96 situations, except the final unchanged 9B comparison on 48 situations. Hollow circles mark the two controls.

| Comparison | Excess |
|---|---:|
| Parent to student | 0.35 [0.16, 0.53] |
| Mean to Sum (merge) | 0.99 [0.69, 1.30] |
| Mean to student | 0.07 [−0.08, 0.23] |
| Teacher reweighting | 0.05 [−0.10, 0.21] |
| Alternating checkpoints | 0.07 [−0.09, 0.23] |
| Unchanged 9B | −0.32 [−0.70, 0.02] |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/shift/results/open_windows.csv)
