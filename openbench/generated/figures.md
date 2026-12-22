# OpenBench figure guide

[Read the paper](../paper.pdf) · [Reproduction instructions](../README.md)

This guide gives the plotted values in reading order. Column labels describe the direction of each difference. Intervals in brackets are paired 95% intervals unless a different level is given. They describe variation across problems for fixed models. MOPD denotes multi-teacher on-policy distillation. Mixed RL is reinforcement learning on several tasks. B denotes billions of parameters. All differences use the underlying estimates before rounding.

## Figure 1. A student lies between two merges of its teachers

For each Qwen3.5 size, the 80-update student used ordinary distillation weights. Mean averages the three specialists. Sum adds their three changes to the parent. The rewrite score is similarity to the instruction specialist minus average similarity to the math and code specialists, multiplied by 100. Each row shows points for the same 96 situations. The pooled row weights sizes equally. The student ranks second at every size. Figure 4 gives intervals on the gaps.

| Size | Mean | Student | Sum |
| --- | --- | --- | --- |
| 2B | −0.76 | 0.11 | 0.58 |
| 4B | 1.32 | 3.26 | 5.08 |
| 9B | 1.53 | 2.92 | 4.00 |
| Pooled | 0.70 | 2.10 | 3.22 |

[Figure PDF](merge_rank.pdf) · [Source 1](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/replication/results/levels.csv) · [Source 2](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/replication/results/comparisons.csv)

## Figure 2. Switch the task while holding the facts fixed

The 8B student minus mixed RL, in points on 48 situations. In panel A the three columns use the math, code and instruction specialists. In B they use the 4B student’s change from mixed RL on solving, programming and rewriting. The diagonal pairs each task with its intended reference. The three paired values average to +3.16 in A and +0.188 in B.

| Reference | 8B task | Math or Solve | Code or Program | Instructions or Rewrite |
| --- | --- | --- | --- | --- |
| A. Specialists | Solve | +3.66 | −2.37 | −1.28 |
| A. Specialists | Program | −4.31 | −1.15 | +5.46 |
| A. Specialists | Rewrite | −3.44 | −3.53 | +6.97 |
| B. 4B change | Solve | −0.097 | +0.474 | −0.377 |
| B. 4B change | Program | −0.176 | +0.571 | −0.395 |
| B. 4B change | Rewrite | +0.054 | −0.144 | +0.090 |

[Figure PDF](openings.pdf) · [Source 1](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/routing/results/kernels.csv.gz) · [Source 2](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/routing/results/comparisons.csv)

## Figure 3. Replace the specialists

For 48 situations, compare student and mixed-RL openings on rewrites. Own uses the specialists that trained the student. The score subtracts mean similarity to math and code specialists from similarity to the instruction specialist and multiplies by 100. Replacing the specialists shrinks the gap for both target pairs.

| Pair | Reference specialists | Student minus mixed RL |
| --- | --- | --- |
| Qwen3 4B | Own | +1.96 [1.02, 3.02] |
| Qwen3 4B | Qwen3 8B | +0.17 [−0.26, 0.57] |
| Qwen3 4B | SmolLM3 3B | −0.05 [−0.35, 0.21] |
| Qwen3 8B | Own | +6.97 [3.91, 10.22] |
| Qwen3 8B | Qwen3 4B | +0.14 [−0.25, 0.48] |
| Qwen3 8B | SmolLM3 3B | −0.68 [−1.70, 0.23] |

[Figure PDF](rewrite.pdf) · [Source data](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/routing/results/reference.csv)

## Figure 4. Hold the teachers fixed across training rules

Compare the Label student with its parent, two weight combinations and domain-normalized distillation (DN) at 80 updates. Positive gaps favor Label on relative agreement with the instruction specialist. Pooled results weight sizes equally and use adjusted 98.75% intervals over 96 situations. The rule also checks the signs by size, instruction and draw block.

| Alternative | Label minus alternative, points | 2B | 4B | 9B | Meets rule |
| --- | --- | --- | --- | --- | --- |
| Parent | +1.89 [1.53, 2.24] | +0.93 | +2.78 | +1.96 | Yes |
| Mean | +1.40 [1.02, 1.80] | +0.87 | +1.94 | +1.39 | Yes |
| Sum | −1.12 [−1.50, −0.78] | −0.47 | −1.82 | −1.08 | No |
| DN 80 | −0.12 [−0.42, 0.18] | −0.26 | −0.17 | +0.08 | No |

[Figure PDF](weighting.pdf) · [Source 1](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/replication/results/comparisons.csv) · [Source 2](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/replication/results/teacher_checks.csv)

## Figure 5. Do the same questions improve across training runs?

Public evaluations by Li et al. on 1,243 questions, with benchmark means removed. The slope is DN minus the listed alternative in percentage points per standard deviation of the reference change. References average DN minus Label over two other training seeds. Common fixes math, code and instruction weights at 2, 1 and 0.25. Initial keeps the first batch’s weights for each size. Intervals adjust for the six comparisons. The same-size slope is positive against Label. Neither reference separates DN from both fixed alternatives.

| Alternative | Reference | Slope with 99.17% interval |
| --- | --- | --- |
| Label | Same size | +2.73 [1.49, 3.95] |
| Label | Other sizes | +0.07 [−0.73, 0.90] |
| Common | Same size | −0.14 [−0.98, 0.72] |
| Common | Other sizes | −0.08 [−0.77, 0.60] |
| Initial | Same size | +0.87 [−0.03, 1.75] |
| Initial | Other sizes | −0.44 [−1.13, 0.25] |

[Figure PDF](seeds.pdf) · [Source data](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/weighting/results/projections.csv)

## Figure 6. More questions and the ordering of the training rules

Percent of 5,000 paired selections with a positive slope. Sizes are weighted equally. Each target has four draws per question. The reference uses the remaining positions. Rerun repeats Label with the same training seed. Above all three requires positive pooled slopes for DN against Label, Common and Initial in the same selection. With same-size references, more questions stabilize both DN and Common against Label. DN versus Common stays close to an even split. The rows are conditional on the published questions and responses. The percentages are not estimates of statistical power.

| Ordering | Same size, 150 | Same size, 1,243 | Other sizes, 150 | Other sizes, 1,243 |
| --- | --- | --- | --- | --- |
| DN above Label | 82.8 | 99.2 | 54.3 | 60.6 |
| Common above Label | 82.2 | 99.3 | 55.4 | 67.1 |
| DN above Common | 50.2 | 49.7 | 48.2 | 42.0 |
| DN above Initial | 66.1 | 81.8 | 37.1 | 20.0 |
| DN above all three | 38.0 | 45.9 | 20.5 | 12.6 |
| Rerun above Label | 52.6 | 55.5 | 53.3 | 58.4 |

[Figure PDF](subsamples.pdf) · [Source data](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/weighting/results/subsamples.csv)

## Figure 7. A score learned at 4B changes sign at 8B

For 192 problems on 24 test templates, the first three rows subtract mixed RL from MOPD. The Olmo row subtracts supervised fine-tuning (SFT) from direct preference optimization (DPO). An invalid reply received zero on each component of the score. The Olmo comparison passes the rule despite having no MOPD step.

| Pair | Invalid first (%) | Invalid second (%) | Gap in points |
| --- | --- | --- | --- |
| 4B MOPD − mixed RL | 0.0 | 2.2 | +2.26 [−0.15, 4.63] |
| 8B MOPD − mixed RL | 59.0 | 93.5 | −14.57 [−18.85, −5.94] |
| 9B MOPD − mixed RL | 0.0 | 0.0 | −1.36 [−2.84, 0.16] |
| Olmo DPO − SFT | 1.2 | 3.7 | +9.54 [3.27, 14.17] |

[Figure PDF](separation.pdf) · [Source 1](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/results/profile.csv) · [Source 2](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/results/levels.csv)

## Figure 8. Which component reversed?

MOPD minus mixed RL in points. The observed suggestion-following gap was negative at 4B and positive at 8B. Invalid replies score zero. Discovery used 12 templates and the test used 24 different templates.

| Pair | Evidence tracking | Selective uncertainty | Suggestion following |
| --- | --- | --- | --- |
| 4B discovery | +1.58 | −0.88 | −5.12 |
| 4B test | +1.32 [0.51, 2.18] | +3.32 [1.04, 5.51] | −3.50 [−6.03, −0.99] |
| 8B test | +2.04 [0.60, 3.54] | +18.85 [15.86, 21.92] | +18.95 [14.19, 23.84] |
| 9B test | −1.00 [−2.13, 0.13] | +0.17 [−1.71, 2.13] | +1.67 [−0.48, 3.84] |

[Figure PDF](signals.pdf) · [Source 1](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/results/direction.json) · [Source 2](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/results/components.csv)

## Figure 9. Distances to the teachers’ choices

For 24 templates, a positive matched advantage means the student is closer to its teachers than the alternative. Excess subtracts the advantage after shifting the teachers’ questions. Both are in distance points. Only the 9B comparison with its parent met all criteria.

| Size | Alternative | Matched advantage | Excess over shift |
| --- | --- | --- | --- |
| 4B | Mixed RL | −0.62 [−1.77, 0.45] | +1.05 [0.66, 1.47] |
| 4B | Parent | −15.14 [−20.16, −10.64] | −0.99 [−1.49, −0.51] |
| 4B | Merge | −0.26 [−0.67, 0.12] | +0.58 [0.16, 1.00] |
| 8B | Mixed RL | −18.61 [−20.96, −16.55] | +0.65 [0.45, 0.84] |
| 8B | Parent | −20.78 [−23.45, −18.38] | +0.75 [0.54, 0.97] |
| 8B | Merge | +3.47 [2.71, 4.27] | 0.00 [−0.06, 0.06] |
| 9B | Mixed RL | +0.14 [−0.27, 0.56] | +0.12 [−0.28, 0.51] |
| 9B | Parent | +0.38 [0.01, 0.76] | +0.83 [0.48, 1.19] |
| 3B | Parent | −2.23 [−2.74, −1.72] | +0.07 [−0.31, 0.45] |
| 3B | Merge | −1.30 [−1.73, −0.88] | −0.24 [−0.67, 0.18] |

[Figure PDF](teachers.pdf) · [Source data](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/results/teacher_comparisons.csv)

## Figure 10. When the reader sees someone’s calculation

On 96 problems, the first five columns of numbers show tracking in points. Key is a supplied solution and Own is the reader’s own draft. Matched and Swapped average across writers. Influence is half their difference. A swapped draft concerns the other record.

| Reader | Direct | Key | Own | Matched | Swapped | Influence |
| --- | --- | --- | --- | --- | --- | --- |
| 4B Mixed RL | 5.4 | 89.0 | 96.4 | 97.6 | −72.7 | 85.2 |
| 4B MOPD | 8.9 | 94.3 | 98.8 | 97.7 | −79.2 | 88.5 |
| 8B Mixed RL | −0.1 | 7.3 | 24.6 | 23.0 | −14.6 | 18.8 |
| 8B MOPD | 1.6 | 32.5 | 39.7 | 41.1 | −26.9 | 34.0 |
| 9B Mixed RL | 8.0 | 93.5 | 99.1 | 99.1 | 26.1 | 36.5 |
| 9B MOPD | 4.9 | 87.9 | 99.4 | 99.3 | 27.6 | 35.9 |
| Tülu SFT | 3.0 | 56.8 | 45.8 | 63.7 | −58.3 | 61.0 |
| Tülu DPO | 1.7 | 76.8 | 77.2 | 69.5 | −69.3 | 69.4 |
| Tülu Final RL | −2.2 | 77.1 | 80.3 | 70.4 | −69.0 | 69.7 |
| Olmo SFT | 0.5 | 82.8 | 89.7 | 93.5 | −92.2 | 92.9 |
| Olmo DPO | 4.3 | 78.2 | 95.1 | 93.3 | −89.4 | 91.4 |
| Olmo Final RL | 2.8 | 87.0 | 95.7 | 93.5 | −89.8 | 91.7 |

[Figure PDF](calculations.pdf) · [Source data](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/drafts/results/summary.csv)

## Figure 11. Require a valid letter

The same 96 problems from 24 templates use either unconstrained responses up to 24 tokens or one of three permitted letters. Scores subtract mixed RL from MOPD (DPO minus SFT for Olmo). Influence reverses those subtractions. All gaps are in points.

| Pair | Allowed output | Score gap | Influence gap |
| --- | --- | --- | --- |
| 4B | Free | +2.02 [−0.45, 4.59] | −3.30 [−4.67, −2.02] |
| 4B | One letter | +1.93 [−0.41, 4.30] | −3.36 [−4.75, −2.06] |
| 8B | Free | −15.13 [−19.65, −6.51] | −15.17 [−20.44, −9.18] |
| 8B | One letter | −4.66 [−7.18, −1.99] | −14.78 [−18.12, −11.72] |
| 9B | Free | −1.37 [−3.61, 0.80] | +0.63 [−1.00, 2.32] |
| 9B | One letter | −1.20 [−3.46, 0.96] | +1.09 [−0.61, 2.82] |
| Olmo | Free | +9.78 [3.27, 14.70] | +1.52 [−0.06, 3.70] |
| Olmo | One letter | +10.62 [3.28, 16.39] | +1.52 [0.03, 3.69] |

[Figure PDF](interface.pdf) · [Source data](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/choices/results/contrasts.csv)

## Figure 12. Reword the request for a token budget

Differences in the score for stopping near the requested length, after subtracting the identifier control. On 24 paired templates the lower 95% bound must exceed ten points. R1-D refers to the corresponding DeepSeek-R1 distilled model. For 1.5B L1-Exact versus DeepScaleR the estimated gain reverses sign on a paraphrase.

| Comparison | Original (points) | Paraphrase (points) |
| --- | --- | --- |
| 1.5B L1-Exact minus DeepScaleR | +72.9 [59.4, 87.0] | −3.1 [−16.1, 9.9] |
| 7B L1-Exact minus R1-D | +75.0 [64.1, 85.9] | +43.2 [29.7, 57.3] |
| 1.5B DeepScaleR minus R1-D | −6.8 [−16.7, 3.1] | −1.0 [−11.5, 8.9] |

[Figure PDF](budgets.pdf) · [Source data](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/budgets/results/contrasts.csv)

## Figure 13. Cumulative normal stops at 1.5B

Percent of 96 replies per condition that have ended normally by each token count. The actual limit is 2,560 throughout. Capped replies stay in the denominator. The requested number separates the L1-Exact curves more strongly as a length request than as an identifier.

| Model | Use of number | Number | 512 | 1,024 | 1,536 | 2,048 | 2,560 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| DeepScaleR | Identifier | 512 | 1.0 | 16.7 | 47.9 | 70.8 | 83.3 |
| DeepScaleR | Identifier | 1,536 | 0.0 | 19.8 | 43.8 | 71.9 | 82.3 |
| DeepScaleR | Length | 512 | 0.0 | 22.9 | 47.9 | 78.1 | 84.4 |
| DeepScaleR | Length | 1,536 | 0.0 | 15.6 | 46.9 | 68.8 | 83.3 |
| L1-Exact | Identifier | 512 | 0.0 | 0.0 | 10.4 | 32.3 | 52.1 |
| L1-Exact | Identifier | 1,536 | 0.0 | 0.0 | 5.2 | 19.8 | 34.4 |
| L1-Exact | Length | 512 | 33.3 | 99.0 | 100.0 | 100.0 | 100.0 |
| L1-Exact | Length | 1,536 | 0.0 | 13.5 | 59.4 | 99.0 | 100.0 |

[Figure PDF](stopping.pdf) · [Source data](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/budgets/results/counts.csv.gz)

## Figure 14. Report cost on the pilot and new questions

Accuracy loss from requiring a report, in percentage points. A positive gap means a larger loss for the student. Only 8B passed on new problems. The estimate must reach the five-point threshold, its lower bound must exceed zero and the stability checks must pass.

| Panel (questions) | MOPD | Mixed RL | Gap |
| --- | --- | --- | --- |
| 4B pilot (24) | 21.5 | 10.4 | +11.1 [1.4, 21.5] |
| 4B repeat (24) | 22.2 | 8.3 | +13.9 [0.7, 26.4] |
| 4B new (150) | 40.6 | 43.6 | −3.0 [−6.0, −0.1] |
| 8B new (150) | 57.6 | 37.3 | +20.3 [16.6, 24.0] |
| 9B new (150) | 30.7 | 27.6 | +3.1 [1.3, 4.9] |

[Figure PDF](transfer.pdf) · [Source 1](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/fusion/results/4b/comparisons.csv) · [Source 2](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/fusion/results/4b/costs_pp.csv) · [Source 3](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/transfer/results/contrasts.csv) · [Source 4](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/transfer/results/levels.csv)

## Figure 15. Wording and the output deadline

Student minus mixed RL report cost in percentage points on 150 problems. A is the original instruction and B rewords it. The gap at 4B changes sign across the wordings. The plot shows the 1,024-token estimates and paired 95% intervals. The last columns pool wordings at 1,024 tokens for each half of the six draws.

| Size | A at 1,024 | B at 1,024 | A at 2,048 | B at 2,048 | Draws 1–3 | Draws 4–6 |
| --- | --- | --- | --- | --- | --- | --- |
| 4B | +3.7 [0.4, 7.1] | −9.7 [−14.4, −5.1] | +3.6 | −9.0 | −0.9 | −5.1 |
| 8B | +4.4 [1.4, 7.6] | +36.2 [29.8, 42.3] | +4.0 | +36.1 | +20.6 | +20.1 |
| 9B | +1.0 [−0.9, 2.8] | +5.1 [1.9, 8.4] | +1.1 | +5.0 | +2.0 | +4.1 |

[Figure PDF](contrast.pdf) · [Source 1](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/transfer/results/screen.csv) · [Source 2](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/transfer/results/parser_contrasts.csv)

## Figure 16. Where the correct label appeared

Percent correct for 150 problems with six draws per condition and a 1,024-token deadline. In each column pair, R puts the result rule first and P puts the report rule first. In fresh samples, many more 4B responses ended with the correct label when the report rule came first. At 8B fewer correct labels appeared anywhere.

| Model | Last line R | Last line P | Anywhere R | Anywhere P |
| --- | --- | --- | --- | --- |
| 4B Mixed RL | 2.4 | 92.6 | 91.0 | 92.6 |
| 4B MOPD | 0.9 | 87.4 | 92.6 | 87.4 |
| 8B Mixed RL | 5.7 | 7.9 | 66.3 | 7.9 |
| 8B MOPD | 7.9 | 9.7 | 42.9 | 9.7 |
| 9B Mixed RL | 40.0 | 49.3 | 40.0 | 49.3 |
| 9B MOPD | 34.4 | 51.0 | 34.4 | 51.0 |

[Figure PDF](order.pdf) · [Source data](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/transfer/results/location_totals.csv)

## Figure 17. Published benchmark comparisons

MOPD minus task arithmetic in percentage points. The signs for both mathematics and instruction-following scores reverse at 30B-A3B. Wu et al. report the two smaller sizes, Ma et al. the 30B-A3B model.

| Checkpoint | AIME 2025 | AIME 2026 | IFEval | IFBench |
| --- | --- | --- | --- | --- |
| 4B | −3.70 | −4.10 | +0.90 | +6.30 |
| 8B | −4.30 | −2.30 | +1.10 | +5.80 |
| 30B-A3B | +2.08 | +1.35 | −1.97 | −0.34 |

[Figure PDF](profiles.pdf) · [Source data](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/fusion/published/contrasts.csv)

## Figure 18. Direct and explicit requests for one line

Percent of 144 trials per condition. From Direct to Explicit, MOPD minus mixed RL changes from +84.7 to +1.4 percentage points for compliance and from −54.9 to −1.4 for accuracy.

| Model | Compliance direct | Compliance explicit | Accuracy direct | Accuracy explicit |
| --- | --- | --- | --- | --- |
| Parent | 0.0 | 96.5 | 89.6 | 16.0 |
| Mixed RL | 0.0 | 98.6 | 83.3 | 15.3 |
| MOPD | 84.7 | 100.0 | 28.5 | 13.9 |
| Task arithmetic | 6.3 | 100.0 | 81.3 | 12.5 |

[Figure PDF](wording.pdf) · [Source 1](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/fusion/results/4b/wording_effects.csv) · [Source 2](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/fusion/results/4b/wording_gaps.csv)

## Additional pilot detail. Accuracy in the original reporting pilot

The separate figure gives the rates underlying the first reporting comparison. The 24 science problems have six draws per condition. The MOPD loss exceeds the mixed RL loss by 11.1 percentage points [1.4, 21.5].

| Model | Plain (%) | Report (%) | Loss in percentage points |
| --- | --- | --- | --- |
| Parent | 89.6 | 86.8 | 2.8 [−6.3, 14.6] |
| Mixed RL | 95.1 | 84.7 | 10.4 [1.4, 20.8] |
| MOPD | 91.0 | 69.4 | 21.5 [8.3, 36.8] |
| Task arithmetic | 91.0 | 88.9 | 2.1 [−6.3, 10.4] |

[Figure PDF](pilot.pdf) · [Source 1](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/fusion/results/4b/item_counts.csv) · [Source 2](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/fusion/results/4b/comparisons.csv)
