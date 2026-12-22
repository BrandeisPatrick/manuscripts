# Calibrating Black-Box Tests for Changes in Post-Training

OpenBench · Working paper · December 2026 · [PDF](../paper.pdf) · [Data and code](https://github.com/BrandeisPatrick/openbench/tree/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify)

## Abstract

Can model outputs distinguish a change in post-training from a change in the starting model? We reanalyze two studies that varied the weight of feedback from specialist teachers. On Qwen3.5, an unadjusted score combining accuracy and length flagged all 18 unchanged comparisons. Subtracting the change in a reference pair raised the number of correct decisions from 9/36 to 36/36. We derive an exact condition for this correction to work. Two fixed rules looked adaptive. Even optimal offsets for our score gave only 7/12 and 6/12 against those rules. In a second project, a reference improved the primary result from 2/8 to 6/8. Using a uniform reference from another prompt mixture, Qwen calibration gave 23/24 across 12 reused profiles. Math alone matched every prediction. Both studies are exploratory. Reference choice on unseen models remains untested.

## 1. Introduction

A larger model solves more math problems with fewer tokens. Did the starting model make them easier, or did the developer give mathematics more weight during training?

[Li et al. (2026)](https://arxiv.org/abs/2609.35347v1) trained students with math, coding and instruction teachers. One rule gives each teacher a multiplier of one. Another adapts the multipliers during training. We learn the difference from labeled runs at one size and test for a switch between the other two. Our main reference pair uses early imitation of teacher answers at both sizes.

**Figure 1.** **The same test gives 9 or 36 correct decisions depending on the correction.** At 16,384 tokens the highlighted row uses 18 targets and three offsets, with 29 to 36 correct in the middle 95% of question resamples. The last four rows vary the reference rule at another seed.

| Comparison or other-seed rule | No switch / 18 | Correct direction / 18 | Total / 36 |
| --- | --- | --- | --- |
| Direct comparison | 0 | 9 | 9 |
| Center across suites | 6 | 9 | 15 |
| Initial models | 12 | 14 | 26 |
| Balanced panel mean | 18 | 18 | 36 |
| Early imitation | 18 | 18 | 36 |
| Unit to unit | 17 | 17 | 34 |
| Adaptive to adaptive | 17 | 16 | 33 |
| Unit to adaptive | 1 | 9 | 10 |
| Adaptive to unit | 2 | 9 | 11 |

Source data · [access_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/access_summary.csv) · [centering.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/centering.csv)

Always predicting no switch gives 18/36. With early imitation, length alone gave 36/36. Both the combined and length scores detected all six switches per fixed substitute but falsely attributed each to adaptive weighting (Table 3).

## 2. What the observer sees

### 2.1 A controlled change in teacher feedback

In multi-teacher on-policy distillation, a student generates a response and receives feedback on the tokens it produced ([Ma et al., 2026](https://arxiv.org/abs/2606.30406v1), [Gao et al., 2026](https://arxiv.org/abs/2608.19098v1)). In the study of [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1), the task selects a teacher. A mathematics teacher, for example, scores the student's own answer to a mathematics problem. A multiplier controls the strength of that feedback.

**Unit weighting.** Each domain has multiplier one. Identical multipliers can still yield different amounts of feedback because the teachers' token scores have different spreads.

**Adaptive weighting.** The same teacher selection is used. At each update the multiplier is the pooled standard deviation of token feedback divided by the domain's standard deviation, clipped to [0.25,4]. In these runs, mathematics typically received more weight and instruction following less. The authors report higher average scores and show that carefully chosen fixed multipliers can give similar gains ([Li et al., 2026](https://arxiv.org/abs/2609.35347v1), Section 3.2 and Appendix C.6). We study the inverse question of which changes an observer could identify.

### 2.2 A pair of models is one prediction problem

We use three sizes of Qwen3.5, with 2, 4 and 9 billion parameters. At each size we have two rules and three student training seeds, giving 18 target checkpoints. Each student received 80 updates. Within a size, the initial model, training prompts and specialist pool are shared. Across sizes, both the starting model and the specialists change.

For each pair of sizes, we use all four combinations of rules at matched seeds. Unit to unit and adaptive to adaptive count as no switch. Adaptive runs can have different realized weights even when the rule stays fixed. The other two combinations require opposite answers. Three size pairs, four combinations and three seeds give 36 comparisons. We always subtract the smaller endpoint from the larger. The pairs are constructed from separate runs.

**Example.** Consider two comparisons using seed-42 scores. Starting at 2B with unit weights, moving to a 4B unit student gains 23.70 points. Moving to a 4B adaptive student instead gains 25.93. The companion models gain 24.52 points even though their recipe stays the same.

**Table 1.** **Most of the gain occurs even when the weighting rule stays fixed.** Entries are mean accuracies in percent across six suites at 16,384 tokens. Differences use unrounded means. The companion uses unit weights with early imitation of teacher answers.

| Student | 2B mean | 4B mean | 4B minus 2B |
| --- | --- | --- | --- |
| Unit to unit | 26.60 | 50.30 | 23.70 |
| Unit to adaptive | 26.60 | 52.54 | 25.93 |
| Companion | 26.90 | 51.42 | 24.52 |

Source data · [counts.csv.gz](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/counts.csv.gz)

Subtracting the companion gain leaves −0.82 points for the unchanged rule and +1.42 for the switch. Our predictor keeps the suites separate and also measures length.

**Information available.** We use graded answers and output token counts. We need labeled runs at a third size. Our main correction also needs a reference pair. For these companion students, a verified teacher answer replaces one of eight responses where available. Its imitation weight declines linearly to zero at update 40 of 80 ([Li et al., 2026](https://arxiv.org/abs/2609.35347v1), Appendix C.1). An outside user may lack both the labels and the companions.

## 3. Learning the direction of a switch

For each of six suites in mathematics, programming and instruction following, measure accuracy in percentage points and the natural log of mean output tokens (Appendix A). For the 2B to 4B test, only 9B students supply calibration labels. Let t (accuracy) and t (length) be their six accuracy and six log-length differences, adaptive minus unit, averaged over seeds.

**Prediction.** Subtract the smaller model's profile from the larger one's. If a reference is available, subtract the corresponding difference for that pair. Call the results d (accuracy) and d (length). Give the two normalized projections equal weight.

S is the mean of the accuracy and length projections. Each is the inner product of the observed difference with its calibration direction divided by that direction's squared norm.

Choose the closest of −1, 0 and +1, meaning a switch to unit, no switch and a switch to adaptive. An exact tie earns no credit.

**Figure 2.** **The companion shifts the scores without changing their order within a size pair.** Each panel shows all 36 comparisons. Symbols encode the true direction. Values below the pair labels give the shifts. Vertical positions separate seeds and rules. The shaded region from −0.5 to +0.5 gives a no-switch prediction. Panel B expands the horizontal scale.

| Sizes | Seed | First | Second | Raw | Corrected |
| --- | --- | --- | --- | --- | --- |
| 2B to 4B | 42 | Unit | Unit | 6.122 | −0.011 |
| 2B to 4B | 43 | Unit | Unit | 6.028 | −0.106 |
| 2B to 4B | 44 | Unit | Unit | 6.437 | 0.303 |
| 2B to 4B | 42 | Unit | Adaptive | 7.502 | 1.369 |
| 2B to 4B | 43 | Unit | Adaptive | 7.493 | 1.359 |
| 2B to 4B | 44 | Unit | Adaptive | 7.650 | 1.516 |
| 2B to 4B | 42 | Adaptive | Unit | 4.769 | −1.365 |
| 2B to 4B | 43 | Adaptive | Unit | 4.666 | −1.468 |
| 2B to 4B | 44 | Adaptive | Unit | 4.896 | −1.238 |
| 2B to 4B | 42 | Adaptive | Adaptive | 6.149 | 0.015 |
| 2B to 4B | 43 | Adaptive | Adaptive | 6.131 | −0.003 |
| 2B to 4B | 44 | Adaptive | Adaptive | 6.109 | −0.025 |
| 2B to 9B | 42 | Unit | Unit | 7.437 | 0.148 |
| 2B to 9B | 43 | Unit | Unit | 7.434 | 0.144 |
| 2B to 9B | 44 | Unit | Unit | 7.400 | 0.111 |
| 2B to 9B | 42 | Unit | Adaptive | 8.139 | 0.850 |
| 2B to 9B | 43 | Unit | Adaptive | 8.031 | 0.741 |
| 2B to 9B | 44 | Unit | Adaptive | 8.021 | 0.732 |
| 2B to 9B | 42 | Adaptive | Unit | 6.390 | −0.899 |
| 2B to 9B | 43 | Adaptive | Unit | 6.390 | −0.899 |
| 2B to 9B | 44 | Adaptive | Unit | 6.269 | −1.020 |
| 2B to 9B | 42 | Adaptive | Adaptive | 7.092 | −0.197 |
| 2B to 9B | 43 | Adaptive | Adaptive | 6.987 | −0.302 |
| 2B to 9B | 44 | Adaptive | Adaptive | 6.889 | −0.400 |
| 4B to 9B | 42 | Unit | Unit | 1.294 | 0.211 |
| 4B to 9B | 43 | Unit | Unit | 1.320 | 0.237 |
| 4B to 9B | 44 | Unit | Unit | 1.135 | 0.052 |
| 4B to 9B | 42 | Unit | Adaptive | 1.918 | 0.835 |
| 4B to 9B | 43 | Unit | Adaptive | 1.889 | 0.806 |
| 4B to 9B | 44 | Unit | Adaptive | 1.692 | 0.609 |
| 4B to 9B | 42 | Adaptive | Unit | 0.344 | −0.739 |
| 4B to 9B | 43 | Adaptive | Unit | 0.389 | −0.694 |
| 4B to 9B | 44 | Adaptive | Unit | 0.276 | −0.807 |
| 4B to 9B | 42 | Adaptive | Adaptive | 0.968 | −0.115 |
| 4B to 9B | 43 | Adaptive | Adaptive | 0.958 | −0.125 |
| 4B to 9B | 44 | Adaptive | Adaptive | 0.833 | −0.250 |

Source data · [counts.csv.gz](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/counts.csv.gz) · [output_tokens.csv.gz](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/output_tokens.csv.gz) · [companion_predictions.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/companion_predictions.csv)

**Three corrections.** In the first row, subtracting 6.13 moves the seed-42 unit pair from 6.12 to −0.01 and the switch to adaptive from 7.50 to 1.37. The seed-44 cases at −0.400 and +0.609 stayed correct in 75.2% and 72.1% of question resamples, respectively.

**Table 2.** **Three offsets suffice for 36 correct decisions.** The open intervals give all offsets that recover a row's 12 labels. They use the answers retrospectively. The last column counts references in that interval among 18 candidates.

| Sizes | Offsets for 12/12 | Initial | Companion | Panel mean | Inside |
| --- | --- | --- | --- | --- | --- |
| 2B to 4B | (5.937, 6.528) | 6.620 | 6.134 | 6.163 | 12/18 |
| 2B to 9B | (6.937, 7.389) | 7.777 | 7.289 | 7.207 | 13/18 |
| 4B to 9B | (0.889, 1.192) | 1.371 | 1.083 | 1.085 | 8/18 |

Source data · [offsets.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/offsets.csv) · [centering.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/centering.csv) · [agreement.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/agreement.csv) · [reference_offsets.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/reference_offsets.csv)

Subtracting the mean of all 12 scores per size pair also gives 36/36. A companion can supply a correction when only one target pair is available (Appendix F).

## 4. What does the successful prediction identify?

### 4.1 A fixed rule can look adaptive

Adaptive weighting changes both the typical allocation of feedback and how often the trainer recomputes it. [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1), Appendix C.6 supply two alternatives chosen after inspecting adaptive runs. The constant rule sets math, code and instruction multipliers to (2,1,0.25). The frozen rule retains the initial adaptive multipliers at each size.

**Table 3.** **Fixed weights can reproduce the apparent adaptive signal.** False calls count switches misread as involving adaptive weights when the two rules were unit and fixed. All other columns concern a separate test of fixed versus adaptive. Direct sums correct no-switch and direction judgments with the companion. Ordered counts size pairs that rank both switch directions correctly around the no-switch scores. Best uses an optimal offset per pair in hindsight.

| Fixed rule | False calls | Same | Direction | Direct | Ordered | Best |
| --- | --- | --- | --- | --- | --- | --- |
| Constant | 6/6 | 3/6 | 1/6 | 4/12 | 1/3 | 7/12 |
| Frozen | 6/6 | 4/6 | 2/6 | 6/12 | 0/3 | 6/12 |

Source data · [companions.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/companions.csv) · [rival_order.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/rival_order.csv) · [rival_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/rival_summary.csv) · [suite_stress.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/suite_stress.csv)

**Substituting a fixed rule.** We fit unit versus adaptive on all three seeds and test on seed 42. At 16K the test recognized all six unchanged cases per substitute. It also called all six real switches in the expected direction but incorrectly implied that one endpoint used adaptive weighting. Using seed 42 alone for fitting gives the same counts.

**Distinguishing the algorithms.** We now fit and test fixed versus adaptive on seed 42. Always predicting no switch gives 6/12. Changing the reference cannot repair a reversed ordering. Even the best offsets give only 7 and 6 correct, with question-resampling ranges [6,10] and [6,9]. These bounds concern the combined score. On LiveCodeBench v6 alone, hindsight offsets gave 12/12 against the constant rule. The companion gave 5/12. Only 340 of 2,000 question resamples still admitted perfect offsets (Appendix B).

### 4.2 The mathematics suite matters

Removing both AIME suites reduced the original result from 36 to 19 correct. Dropping either other domain alone left it at 36. MATH-500 is the only additional math suite in the release. It lacks lengths and the early-imitation student. We therefore compare one accuracy per endpoint at seed 42, using a math-only student as the common trained reference.

**Table 4.** **The achievable count depends on the test suite.** Correct out of 12 at 16K. Raw uses no reference. Initial and Math use starting models and math students. Best allows a separate optimal offset per size pair. The last column gives the 95% question-resampling range for Math.

| Fit | Test | Raw | Initial | Math | Best | Math range |
| --- | --- | --- | --- | --- | --- | --- |
| AIME | AIME | 3 | 12 | 12 | 12 | [6, 12] |
| AIME | MATH-500 | 5 | 6 | 7 | 9 | [6, 9] |
| MATH-500 | AIME | 3 | 9 | 9 | 12 | [5, 10] |
| MATH-500 | MATH-500 | 4 | 6 | 6 | 9 | [6, 8] |

Source data · [math_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/math_summary.csv) · [math_limits.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/math_limits.csv) · [math_difference.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/math_difference.csv)

With AIME calibration and a math reference, changing the test cost five decisions. The paired resampling range for that loss was [−2,6]. The gap is uncertain. Yet even the best offsets leave at least three errors on these particular MATH-500 scores.

## 5. When can a reference correct the score?

For one seed, take a difference of two scalar endpoint scores under a fixed projection. Let x and y be the effects of switching the rule at the two test sizes. Orient the scores so the calibration effect t is positive. Section 3 uses projected effects with t=1. Table 4 uses accuracy gains in points.

**Proposition.** One offset can place all four comparisons on the correct sides of the thresholds −t/2 and t/2 if and only if

The absolute difference between x and y must be strictly smaller than t, and t must be strictly smaller than x plus y.

**Proof.** Up to a common shift, the two no-switch scores are 0 and y−x. The switch scores are −x and y. Both pairs have midpoint (y−x)/2. The inner pair must fit strictly inside a band of width t and the switches must lie on opposite sides outside it. These are the two inequalities. When they hold, subtracting the midpoint works. The offset may differ from that midpoint by strictly less than half the smaller of t−|x−y| and x+y−t. For several seeds, intersect the intervals before centering.

**Ordering, spacing and placement.** Correct ordering requires x>0 and y>0. Even then, the threshold spacing can fail. In Table 3, constant versus adaptive at 2B and 9B has positive effects summing to only 0.295 against t=1. When the spacing is valid, check that the chosen offset lies inside the interval.

**Figure 3.** **Both calibration effects fit all three AIME ranges and none on MATH-500.** Each bar spans the values of t that admit a perfect offset, using the test effects on the indicated benchmark. The markers use the held-out third size for calibration. All effects use percentage points at 16K, seed 42.

| Test | Pair | Calibration size | Lower (pp) | Upper (pp) | AIME effect (pp) | MATH-500 effect (pp) |
| --- | --- | --- | --- | --- | --- | --- |
| AIME | 2B to 4B | 9B | 0.026 | 7.474 | 3.984 | 0.738 |
| AIME | 2B to 9B | 4B | 0.260 | 7.708 | 3.750 | 1.250 |
| AIME | 4B to 9B | 2B | 0.234 | 7.734 | 3.724 | 5.950 |
| MATH-500 | 2B to 4B | 9B | 4.700 | 7.200 | 3.984 | 0.738 |
| MATH-500 | 2B to 9B | 4B | 5.213 | 6.688 | 3.750 | 1.250 |
| MATH-500 | 4B to 9B | 2B | 0.513 | 1.988 | 3.724 | 5.950 |

Source data · [math_limits.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/math_limits.csv)

**Score dependence.** The 2B, 4B and 9B gains were 3.72, 3.75 and 3.98 on AIME, versus 5.95, 1.25 and 0.74 on MATH-500. For three positive gains on one scale the largest must be smaller than the sum of the other two. Only AIME passes. Using log odds of aggregate accuracy raised the best direct MATH-500 score from 9 to 12. With initial models as references it raised the direct count from 6 to 10 on MATH-500 but lowered it from 12 to 10 on AIME.

**Pretraining can change the effect.** Subtracting the models under the first rule fixes the first score at zero. A symmetric cutoff must then exceed |x−y| and fall below both effects. [Lu et al. (2026)](https://arxiv.org/abs/2607.25063v1), Table 13 varied the last 500 million pretraining tokens of two Pythia branches. After supervised tuning, the same preference update reduced refusal by 25.3 and 10.5 points. The difference of 14.8 under identical training exceeds the smaller effect of 10.5. Thus no symmetric cutoff works after this subtraction on the published means (Appendix G).

**A check before choosing a reference.** For positive effects, centering on the first rule admits some symmetric cutoff exactly when the larger effect is less than twice the smaller. Our [calculator](https://github.com/BrandeisPatrick/openbench/tree/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify) reports this test and the interval of acceptable offsets given x, y and t. Both effects require labeled runs on both starting models. A user with only one anonymous pair cannot measure them.

## 6. Which reference can serve as a control?

We chose early imitation before comparing references, knowing that initial checkpoints could help. This recipe lay outside the prediction tasks. The 160-update unit and adaptive references continue the seed-42 targets ([Li et al., 2026](https://arxiv.org/abs/2609.35347v1), Appendix C.2).

**Figure 4.** **Seven of 18 references recover all 36 comparisons at 16K.** Each row applies the same reference recipe at both sizes. For each limit we recalibrate at the unused size. 16K and 8K denote 16,384 and 8,192 tokens. Math, code and instruction students each use one expert on all prompts. The line at 18 marks the score from always predicting no switch.

| Reference | 16K / 36 | 8K / 36 |
| --- | --- | --- |
| Initial checkpoint | 26 | 32 |
| Mean of experts | 36 | 32 |
| Task arithmetic | 20 | 33 |
| Early imitation | 36 | 34 |
| Dynamic router | 35 | 35 |
| Uniform pool | 35 | 35 |
| Fixed multipliers | 36 | 32 |
| Frozen multipliers | 36 | 31 |
| Math student | 33 | 35 |
| Code student | 36 | 36 |
| Instruction student | 30 | 34 |
| Offline distillation | 36 | 24 |
| Unit, 160 updates | 35 | 32 |
| Adaptive, 160 updates | 36 | 30 |
| Code, 160 updates | 33 | 32 |
| Math expert | 31 | 35 |
| Code expert | 34 | 34 |
| Instruction expert | 26 | 27 |

Source data · [companions.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/companions.csv)

**Choosing without target labels.** At the calibration size, pick the reference closest in projection to the midpoint of the two rule means. Use that recipe at both test sizes. This exploratory rule gave 35/36 at 16K and 34/36 at 8K. It needs all 18 calibration references and sometimes chose the coding teacher.

**Withholding a decision.** At 16K, all references agreed on 12 of 36 judgments. All 12 were correct. With either fixed substitute, all 17 remaining references still agreed on three of six switches. Agreement does not establish adaptive training.

**Uncertainty.** With the runs held fixed, the middle 95% of 2,000 question resamples gave 29 to 36 correct for early imitation at 16K. Its advantage over the initial checkpoint was 27.8 points [11.1,47.2]. At 8K the difference was 5.6 points [−5.6,22.2]. The comparisons share models. They cannot establish performance on a new family.

## 7. Do the measurements transfer to another study?

[Sun et al. (2026)](https://arxiv.org/abs/2609.23697v4), Table 11 report a different intervention. Instead of choosing one teacher for a prompt, they combine all three. Uniform gives each teacher one third of the weight at every token. TrustMOPD adapts the weights to the current prefix. The authors report gains from that change. We ask whether the measurements identify which students received it.

**Three conditions.** The original condition uses SmolLM3-3B. One variant changes the source of the training prompts. Another keeps the original prompt source and changes the starting model and specialists to the DeepSeek-R1-Distill-Qwen-7B family. Each condition crosses two rules with two mixtures of training prompts. One mixture has single-domain tasks. The other also has tasks spanning several domains.

**Primary comparison.** We fit the change in math, coding and instruction accuracy on the original condition, separately for each mixture. We use the accuracy term of Section 3 with the same thresholds. We test the two variants against each other. They differ in both model family and prompt source. For each mixture we use all four pairs of rules. As a reference we subtract the difference between Uniform students trained on the other mixture.

**Table 5.** **The reference improves the primary count from two to six.** The primary column (Both) varies the model family, teachers and prompt source together. Model varies the family and teachers alone. Source varies the prompts alone. Each comparison has four switches and four unchanged cases. The first five rows fit on the remaining Sun condition. The last two use Qwen calibration. Trained references use the other mixture. The 24 decisions reuse 12 trained profiles, each a mean over five seeds.

| Calibration | Reference | Both /8 | Model /8 | Source /8 | Total |
| --- | --- | --- | --- | --- | --- |
| Sun, three domains | None | 2 | 2 | 7 | 11/24 |
| Sun, three domains | Initial students | 3 | 4 | 7 | 14/24 |
| Sun, three domains | Uniform | 6 | 5 | 8 | 19/24 |
| Sun, three domains | TrustMOPD | 6 | 6 | 8 | 20/24 |
| Sun, overall mean | Uniform | 7 | 6 | 6 | 19/24 |
| Qwen, three domains | Uniform | 8 | 8 | 7 | 23/24 |
| Qwen, math only | Uniform | 8 | 8 | 7 | 23/24 |

Source data · [sun_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/sun_summary.csv) · [sun_calls.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/sun_calls.csv) · [sun_axes.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/sun_axes.csv)

We [specified two predictions](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/sun.md) after reading the published results and before calculating the classifications. Both held on the primary comparison. The Uniform reference reduced false alarms from four to one and beat subtraction of the initial models, six correct versus three. It got all four comparisons right on the first mixture and two on the second.

**A simpler explanation.** We also transferred the direction of the three domain gains from Qwen3.5. With the same Uniform reference it gave 8/8 on the primary comparison and 23/24 overall. A follow-up using only math made exactly the same decisions (Appendix C). The Qwen math cutoff was 1.80 points. With the answers in hand, a one-point cutoff on math fits all 24. Moving one published mean at a time by one standard error yielded 19 to 24 correct with the transferred three-domain score.

**A false attribution.** On the original single-domain mixture, replacing Uniform with a rule that chose one teacher by prompt label also triggered a positive TrustMOPD call. This test transferred a pattern of gains across projects. It did not establish why the gains occurred.

## 8. What can a model developer learn?

**A test for a proposed explanation.** Distributional tests can distinguish API outputs ([Gao et al., 2025](https://proceedings.iclr.cc/paper_files/paper/2025/file/d73234a13815fc1f9779dd17d89be9b4-Paper-Conference.pdf), [Dima et al., 2025](https://arxiv.org/abs/2504.12335)). A developer who wants to explain the difference can start by measuring the same intervention on two starting checkpoints. Section 5 gives a check before investing in a reference model. If the two effects differ too much for a given calibration scale, no common offset will recover the four labels on that score. If the check passes, use the labeled runs to assess a candidate reference. Then fix the reference and threshold before testing an unseen branch. This last step remains unvalidated.

**A test for a particular algorithm.** [Rawat et al. (2026)](https://arxiv.org/abs/2607.09692) compare a student with an earlier checkpoint to detect alignment with candidate teachers. [Jang et al. (2026)](https://arxiv.org/abs/2609.32749) compare recurring syntactic patterns with candidate profiles. In the first study we hold the teacher selection rule fixed and ask if the feedback weights changed. The fixed alternatives in Table 3 show why a study of adaptive weighting should include a simple fixed allocation with similar average weights. We do not evaluate either teacher detector here.

**A serving control.** In a binary test on 27 Qwen3.5 comparisons, an accuracy rule mistook all 18 increases in the token limit for changes in weighting. In a separate test allowing both factors to vary, adding length improved joint classification from 33 to 45 of 54. On a wider set of models, 24 of 62 limit increases still triggered false training labels (Appendix D).

**Does the diagnosis help a tuner?** We forecast gains on a related suite. Even with the true recipe, our mean absolute error was 1.75 points, against 1.68 for simply carrying over the measured gain. Picking a recipe per domain at 2B came close to the best choice in hindsight at 4B and 9B. Its advantage over simply choosing the matching specialist was only 0.15 points and changed sign when we exchanged suites (Appendix I). The detector has yet to improve a tuning decision.

### 8.1 What would justify an attribution to a frontier release?

The starting checkpoint can affect the transfer of training updates ([Zhou and Li, 2026](https://arxiv.org/abs/2612.17722v1), [Lu et al., 2026](https://arxiv.org/abs/2607.25063v1)). In the Qwen study, size, initialization and specialists change together. In the Pythia example, changing the end of pretraining changes how the model responds to a common update. Neither observation identifies which stage caused a difference between two anonymous releases.

For a family such as Claude Opus, an observer could compare every adjacent release under the same serving settings, including changes within a version series. The system cards ([Anthropic, 2026](https://www.anthropic.com/system-cards)) can narrow the alternatives. They do not give us verified reference pairs. If a change in output limits, starting weights or fixed multipliers remains consistent with the observations, we would report those alternatives and withhold an algorithm label.

A stronger test would vary final pretraining data at fixed architecture, then apply unit, fixed unequal and adaptive weights to each branch. We would freeze the score and reference choice before inspecting a new family and measure how often the predictor withholds a label for unfamiliar recipes. Separately, distinguishing joint reinforcement learning from distillation would require matched training tasks. On our earlier response openings this comparison got only three of six labels right (Appendix H).

### 8.2 Conclusion

A reference helped in both projects. In one, fixed weights looked adaptive. In the other, a domain router did too. For a frontier release, first ask which simpler interventions reproduce the change. For a tuning decision, compare those alternatives on a fresh training branch and measure the gain over a simple default.

## References

- Anthropic (2026). [Model system cards](https://www.anthropic.com/system-cards)

- Dima et al. (2025). [You've Changed: Detecting Modification of Black-Box Large Language Models](https://arxiv.org/abs/2504.12335)

- Gao et al. (2025). [Model Equality Testing: Which Model Is This API Serving?](https://proceedings.iclr.cc/paper_files/paper/2025/file/d73234a13815fc1f9779dd17d89be9b4-Paper-Conference.pdf)

- Gao et al. (2026). [Open-MOPD: Diagnosing and Fixing Capability Imbalance in Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2608.19098v1)

- Gretton et al. (2012). [A Kernel Two-Sample Test](https://jmlr.org/papers/v13/gretton12a.html)

- Jang et al. (2026). [Retrospective Distillation Attribution via Normalized Response Similarity](https://arxiv.org/abs/2609.32749)

- Lambert et al. (2024). [Tülu 3: Pushing Frontiers in Open Language Model Post-Training](https://arxiv.org/abs/2411.15124v5)

- Li et al. (2026). [Beyond Teacher Assignment: Domain-Normalized Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2609.35347v1)

- Lu et al. (2026). [Similar Models Learn Differently: Final-Window Pretraining Shapes Post-Training Beyond SFT](https://arxiv.org/abs/2607.25063v1)

- Ma et al. (2026). [MOPD: Multi-Teacher On-Policy Distillation for Capability Integration in LLM Post-Training](https://arxiv.org/abs/2606.30406v1)

- Rawat et al. (2026). [Reference-Based Distillation Detection in LLMs](https://arxiv.org/abs/2607.09692)

- Sun et al. (2026). [Distill What You Trust: Reliability-Aware Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2609.23697v4)

- Team Olmo (2025). [Olmo 3](https://arxiv.org/abs/2512.13961v2)

- Trung et al. (2026). [M3OPD-Reasoner: An Open Recipe for Post-Training Multimodal Reasoning with Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2611.23034v2)

- Wu et al. (2026). [Consolidating RLVR Capabilities Across Domains: A Deep Dive into Fusion Paradigms](https://arxiv.org/abs/2608.27409v2)

- Zhou and Li (2026). [The Arithmetic of LLM Post-Training: Merging and Distillation on a Moving Recipient](https://arxiv.org/abs/2612.17722v1)

## A. Data and measurement

**Source.** We used the [public evaluation records](https://github.com/LiXin97/DN-MOPD/tree/7a973203a765f6d54ec6e5457debd5015f90b667/reproduce) of [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1). The six-suite grid covers 80 model configurations under two limits, with 3,095,680 graded samples in total. It includes the initial models, specialists, intermediate checkpoints and controls. Only 18 configurations are the targets of Figure 1. The other 62 enter a check in Appendix D. They do not constitute 62 independent studies.

**Tasks.** Each of AIME 2025 and AIME 2026 contains 30 questions with 64 sampled answers apiece. LiveCodeBench v5 and v6 have 167 and 175 items with six samples per item. IFEval and IFBench have 541 and 300 items with 16 samples per item. These counts sum to 1,243 questions and 19,348 samples per configuration and limit. We use correctness as scored by the original authors, including strict instruction-following grades. A question contributes the fraction of its samples graded correct. Each suite gives equal weight to questions. Global means give equal weight to suites.

**Lengths.** The authors generated responses in non-thinking mode at temperature and top-p equal to one, with a common evaluation seed of 42. We use their output token counts. For each question we recover the token total by multiplying the reported mean by the number of draws and rounding. The reconstructed suite means agree with the 960 reported cells within 10⁻⁸ tokens. We take the logarithm after averaging lengths within each suite. We never estimate hidden reasoning length.

**Additional mathematics data.** The same release reports MATH-500 for four 80-step or initial conditions at each of the three sizes and two caps, with 16 samples per question. These 192,000 additional grades have no recorded lengths. Table 4 averages the two AIME scores before fitting or testing. The MATH-500 scalar is its mean accuracy. Each fit uses one size, a single training seed and three possible directions. The ordinary predictions use percentage points. The bounds use the true labels, and the log-odds check transforms each aggregate score before differencing.

### A.1 Uncertainty conditional on the released runs

We take 2,000 bootstrap samples of questions within each suite, preserving the paired outcomes for all sizes, rules, caps and training seeds. Each sample uses its own estimates, reference subtraction and thresholds in the original units. The prediction rule in normalized units stays fixed. An interval is the empirical central 95% range, including discrete endpoints, with no adjustment for scanning analyses. We use a separate stream for MATH-500 and pair its replicates by index with the six-suite replicates.

The bootstrap describes sensitivity to these empirical question sets. Shared student seeds and checkpoints make the 36 predictions dependent. A binomial interval on 36 independent successes would therefore be inappropriate. The observed score can lie outside a percentile range when the classification boundary is discontinuous. We report observed counts separately from resampling ranges.

### A.2 Timing

The [first analysis plan](https://github.com/BrandeisPatrick/openbench/blob/26a67e714ff430ea4f66ce5588828cfadbf9e53a/experiments/identify/protocol.md) covered classifying individual checkpoints and making tuning decisions after seeing published results. Failure cases prompted the [cap experiment](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/limits.md), the [cross-size test](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/lineage.md) and the [comparison of references](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/access.md). We chose the companion before scoring the last of those comparisons. Its strong showing motivated the [wider reference study](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/companions.md) and [math transfer check](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/transfer.md). The [chronology](https://github.com/BrandeisPatrick/openbench/tree/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify) records the remaining extensions. All are exploratory. The offset ranges, seed controls and AIME-only checks followed the companion result. The [bounds](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/bounds.md) and [fixed alternatives](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/rivals.md) followed the math test. We specified the [external comparison](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/sun.md) after seeing the published gains. The [alternative explanations](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/sun_controls.md), single-suite tests, panel imbalance and perturbations of shared inputs followed the main results.

## B. Individual checkpoints and sensitivity to fixed alternatives

For a single checkpoint, we estimate a centroid per class from the other two sizes, averaging over seeds and then sizes. We assign the nearest class in squared Euclidean distance without requiring balanced predictions.

We considered four menus. The first asks which one of three teachers supplied feedback on all prompts. The second distinguishes task arithmetic, supervised fitting to teacher answers and label-routed on-policy distillation. Their exposure to training tokens and compute differ. The third distinguishes averaging teachers' probabilities, choosing a teacher based on the generated response and choosing by the prompt's domain. The last distinguishes the two weighting rules of Section 2. Only that menu uses three training seeds. The others use one matched run per size and recipe, with seed 42 for trained students.

**Table 6.** **Subtracting the initial model helps some predictions much more than others.** Entries count correctly labeled checkpoints at 16K. End uses the six final accuracies. Mean uses the average gain. Six uses the six gains separately. Centered removes their mean. Capped uses changes in the six cap-hit rates. The range is for Six. Checkpoints recur across rows.

| Question | Runs | End | Mean | Six | Centered | Capped | Range |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Which single teacher? | 9 | 3 | 5 | 8 | 7 | 7 | [6, 8] |
| How combined? | 9 | 3 | 6 | 6 | 4 | 4 | [4, 7] |
| Which router? | 9 | 4 | 3 | 4 | 5 | 4 | [3, 6] |
| Which weighting rule? | 18 | 9 | 13 | 16 | 13 | 11 | [12, 18] |

Source data · [accuracy.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/accuracy.csv)

**A simple baseline.** Choosing the domain with the largest average gain recovered the teacher in seven of nine cases. The six-gain rule got eight, missing the 9B coding student. Both weighting errors involved 9B adaptive runs. Fitting at 16K and testing at 8K changed nine of 18 weighting predictions, leaving 11 correct. Refitting at 8K gave 18.

**Hard alternatives.** At 16K, the binary predictor labeled all six fixed approximations adaptive. We then trained directly on fixed versus adaptive examples, pooling the two fixed alternatives within the fixed class. It recovered 3 of 6 fixed and 3 of 9 adaptive runs. Averaging the two class recalls gives 41.7%. Using only seed 42 gave the same balanced result. Including all three classes of unit, fixed and adaptive gave 61.1% balanced accuracy. Relabeling the original binary prediction as unit versus unequal gives 9 of 9 unit and 13 of 15 unequal. This last grouping was chosen after seeing the errors.

**Two component changes.** The source paper reports that lowering only the instruction multiplier improved mathematics more than doubling only the math multiplier ([Li et al., 2026](https://arxiv.org/abs/2609.35347v1), Appendix C.6). At 2B and 4B we also measured the contribution to the classifier's preference for adaptive weights. The margin is squared distance to the unit center minus squared distance to the adaptive center, divided by the squared separation of the centers. We average each factor's effect over the two orders in which the factors could be applied. Lowering the instruction multiplier contributed 2.13 and 1.58 units, respectively. Doubling the math multiplier contributed 0.46 and 1.03. Only one student seed supplies this factorial comparison.

**Limited independent variation.** We permuted class names at each size, keeping seeds together, then refit. Of 216 assignments for the three-class problems, 6, 12 and 84 equaled or exceeded the observed correct counts, respectively. For weighting, 2 of just 8 assignments reached the observed score. These are descriptive reference counts. Training labels were not randomly assigned.

**Other scores for paired models.** For Table 3, we enumerated all regions between successive decision boundaries, repeating the search in each resample. At 16K the best offsets gave at most 9/12 against constant and 7/12 against frozen weights across six measurements. We tested accuracy, log length and cap rate separately, the original combination, all three together and AIME cap rates alone. The [full grid](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/rival_summary.csv) includes 8K. A zero training contrast counts as unresolved. Looking at [each suite separately](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/suite_stress.csv) afterward, we found that constant minus adaptive accuracy on LiveCodeBench v6 differed by 9, 4 and 12 correct answers per 1,050. The largest falls just one below the sum of the other two, satisfying Section 5.

## C. What transferred across projects?

**Fitting the direction.** Both projects report AIME 2025 and 2026, LiveCodeBench v5 and v6, IFEval and IFBench. We average the two accuracies in each domain. The projects differ in training, student families and generation settings. [Sun et al. (2026)](https://arxiv.org/abs/2609.23697v4), Tables 5 and 11 use temperature 0.6 and 16, 5 and 1 draw per item for math, code and instruction following, respectively. We have only the reported means and standard deviations across training seeds.

For Sun calibration, we take TrustMOPD minus Uniform at the remaining condition. The scalar version uses the authors' overall score. For transfer, we average the adaptive minus unit differences in Qwen3.5 across the three sizes and three seeds at 16K. The resulting direction is (3.608,1.623,0.201) in points. Each prediction uses the accuracy projection of Section 3. For math alone the cutoffs are half the math effect in either direction.

**Figure 5.** **Math alone makes the same 23 correct decisions and the same mistake.** Each point gives the absolute change in math accuracy after subtracting the Uniform pair trained on the other mixture. The upper and lower tracks show the single-domain and mixed training sets. All 12 switches had the correct sign. The Qwen cutoff misses one switch at 1.39 points. The shaded open interval from 0.99 to 1.39 gives the cutoffs fitting all 24 in hindsight.

| Change | Mixture | First | Second | Math change (pp) | Absolute (pp) | Both predictions |
| --- | --- | --- | --- | --- | --- | --- |
| Both | single | Uniform | Uniform | −0.15 | 0.15 | No switch |
| Both | single | Uniform | TrustMOPD | 3.05 | 3.05 | To TrustMOPD |
| Both | single | TrustMOPD | Uniform | −2.21 | 2.21 | To Uniform |
| Both | single | TrustMOPD | TrustMOPD | 0.99 | 0.99 | No switch |
| Both | multi | Uniform | Uniform | 0.15 | 0.15 | No switch |
| Both | multi | Uniform | TrustMOPD | 2.28 | 2.28 | To TrustMOPD |
| Both | multi | TrustMOPD | Uniform | −2.15 | 2.15 | To Uniform |
| Both | multi | TrustMOPD | TrustMOPD | −0.02 | 0.02 | No switch |
| Model only | single | Uniform | Uniform | −0.82 | 0.82 | No switch |
| Model only | single | Uniform | TrustMOPD | 2.38 | 2.38 | To TrustMOPD |
| Model only | single | TrustMOPD | Uniform | −2.59 | 2.59 | To Uniform |
| Model only | single | TrustMOPD | TrustMOPD | 0.61 | 0.61 | No switch |
| Model only | multi | Uniform | Uniform | 0.82 | 0.82 | No switch |
| Model only | multi | Uniform | TrustMOPD | 2.95 | 2.95 | To TrustMOPD |
| Model only | multi | TrustMOPD | Uniform | −1.90 | 1.90 | To Uniform |
| Model only | multi | TrustMOPD | TrustMOPD | 0.23 | 0.23 | No switch |
| Source only | single | Uniform | Uniform | −0.67 | 0.67 | No switch |
| Source only | single | Uniform | TrustMOPD | 1.39 | 1.39 | No switch |
| Source only | single | TrustMOPD | Uniform | −2.44 | 2.44 | To Uniform |
| Source only | single | TrustMOPD | TrustMOPD | −0.38 | 0.38 | No switch |
| Source only | multi | Uniform | Uniform | 0.67 | 0.67 | No switch |
| Source only | multi | Uniform | TrustMOPD | 2.97 | 2.97 | To TrustMOPD |
| Source only | multi | TrustMOPD | Uniform | −2.05 | 2.05 | To Uniform |
| Source only | multi | TrustMOPD | TrustMOPD | 0.25 | 0.25 | No switch |

Source data · [sun_perturbations.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/sun_perturbations.csv) · [sun_effects.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/sun_effects.csv) · [sun_axes.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/sun_axes.csv) · [sun_replacements.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/sun_replacements.csv) · [shared_input.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/shared_input.csv)

**Access and dependence.** The test conditions share a starting model or training prompts with the calibration condition in the primary comparison. A reference in one comparison is a target in another. For example, exchanging the mixtures negates the corrected Uniform-to-Uniform difference. We do not treat these 24 judgments as independent trials.

**Sensitivity.** We allowed each printed mean to vary by 0.005 points. One of 24 judgments using the three Sun domains and the Uniform reference could change. All 24 with the Qwen direction were stable. We then allowed each mean in one comparison to move by its reported standard deviation divided by the square root of five. Each Qwen judgment could change under an adverse combination of signs. We also [moved one input at a time](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/shared_input.csv) by the same amount in all of its uses. Of 72 shifts, 59 left the count at 23. Lowering the single-domain DeepSeek Uniform math score by 1.39 points reduced it to 19. These are sensitivity analyses, with no probability assigned to the changes.

**Alternatives.** In [follow-up checks](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/sun_controls.md), a one-point cutoff on the unweighted mean gave 20/24. From Uniform within the same mixture, the Qwen direction detected all six switches to TrustMOPD. Random weighting and single math or coding teachers gave no switches. The instruction teacher alone gave two reverse switches. The prompt router gave a forward switch on its only mixture ([Sun et al., 2026](https://arxiv.org/abs/2609.23697v4), Table 1).

## D. Can a longer answer budget imitate training?

An outside observer may also face different generation settings. We hold size fixed within each pair and fit on the other two sizes. We raise the token cap from 8,192 to 16,384.

**What a binary test misses.** We first compare nine switches at 16K with 18 cap increases on unchanged models. Choosing the closer of the 16K weighting change in accuracy and zero flags all 27 as weighting changes. Simply attributing longer answers to a cap increase gets all 27 right on this restricted test.

**Figure 6.** **Both interventions can improve accuracy, but their effects on length differ.** Each point compares students of the same size and seed. Switches go from unit to adaptive. The plot averages over six suites. The classifier uses all six separately. Some marks overlap.

| Group | Start | End | Limits | Accuracy change (pp) | Log length ratio |
| --- | --- | --- | --- | --- | --- |
| limit | q35_2b_s_route | q35_2b_s_route | 8192 to 16384 | 1.645 | 0.3735 |
| reweight | q35_2b_s_route | q35_2b_s_mdnorm | 8192 to 8192 | 2.915 | −0.0215 |
| both_up | q35_2b_s_route | q35_2b_s_mdnorm | 8192 to 16384 | 4.001 | 0.2520 |
| opposed | q35_2b_s_route | q35_2b_s_mdnorm | 16384 to 8192 | 1.270 | −0.3950 |
| reweight | q35_2b_s_route | q35_2b_s_mdnorm | 16384 to 16384 | 2.356 | −0.1215 |
| limit | q35_2b_s_mdnorm | q35_2b_s_mdnorm | 8192 to 16384 | 1.086 | 0.2734 |
| limit | q35_2b_ctl_observe_s43 | q35_2b_ctl_observe_s43 | 8192 to 16384 | 2.100 | 0.3757 |
| reweight | q35_2b_ctl_observe_s43 | q35_2b_ctl_dnorm_s43 | 8192 to 8192 | 2.875 | −0.0206 |
| both_up | q35_2b_ctl_observe_s43 | q35_2b_ctl_dnorm_s43 | 8192 to 16384 | 4.336 | 0.2590 |
| opposed | q35_2b_ctl_observe_s43 | q35_2b_ctl_dnorm_s43 | 16384 to 8192 | 0.775 | −0.3963 |
| reweight | q35_2b_ctl_observe_s43 | q35_2b_ctl_dnorm_s43 | 16384 to 16384 | 2.236 | −0.1167 |
| limit | q35_2b_ctl_dnorm_s43 | q35_2b_ctl_dnorm_s43 | 8192 to 16384 | 1.461 | 0.2796 |
| limit | q35_2b_ctl_observe_s44 | q35_2b_ctl_observe_s44 | 8192 to 16384 | 2.111 | 0.3628 |
| reweight | q35_2b_ctl_observe_s44 | q35_2b_ctl_dnorm_s44 | 8192 to 8192 | 2.834 | 0.0009 |
| both_up | q35_2b_ctl_observe_s44 | q35_2b_ctl_dnorm_s44 | 8192 to 16384 | 4.544 | 0.2866 |
| opposed | q35_2b_ctl_observe_s44 | q35_2b_ctl_dnorm_s44 | 16384 to 8192 | 0.723 | −0.3619 |
| reweight | q35_2b_ctl_observe_s44 | q35_2b_ctl_dnorm_s44 | 16384 to 16384 | 2.433 | −0.0762 |
| limit | q35_2b_ctl_dnorm_s44 | q35_2b_ctl_dnorm_s44 | 8192 to 16384 | 1.711 | 0.2857 |
| limit | q35_4b_s_route | q35_4b_s_route | 8192 to 16384 | 4.825 | 0.2904 |
| reweight | q35_4b_s_route | q35_4b_s_mdnorm | 8192 to 8192 | 3.083 | −0.0600 |
| both_up | q35_4b_s_route | q35_4b_s_mdnorm | 8192 to 16384 | 7.060 | 0.1461 |
| opposed | q35_4b_s_route | q35_4b_s_mdnorm | 16384 to 8192 | −1.742 | −0.3504 |
| reweight | q35_4b_s_route | q35_4b_s_mdnorm | 16384 to 16384 | 2.235 | −0.1442 |
| limit | q35_4b_s_mdnorm | q35_4b_s_mdnorm | 8192 to 16384 | 3.977 | 0.2062 |
| limit | q35_4b_ctl_observe_s43 | q35_4b_ctl_observe_s43 | 8192 to 16384 | 4.730 | 0.2885 |
| reweight | q35_4b_ctl_observe_s43 | q35_4b_ctl_dnorm_s43 | 8192 to 8192 | 2.736 | −0.0764 |
| both_up | q35_4b_ctl_observe_s43 | q35_4b_ctl_dnorm_s43 | 8192 to 16384 | 6.583 | 0.1248 |
| opposed | q35_4b_ctl_observe_s43 | q35_4b_ctl_dnorm_s43 | 16384 to 8192 | −1.994 | −0.3649 |
| reweight | q35_4b_ctl_observe_s43 | q35_4b_ctl_dnorm_s43 | 16384 to 16384 | 1.853 | −0.1637 |
| limit | q35_4b_ctl_dnorm_s43 | q35_4b_ctl_dnorm_s43 | 8192 to 16384 | 3.847 | 0.2012 |
| limit | q35_4b_ctl_observe_s44 | q35_4b_ctl_observe_s44 | 8192 to 16384 | 5.561 | 0.2755 |
| reweight | q35_4b_ctl_observe_s44 | q35_4b_ctl_dnorm_s44 | 8192 to 8192 | 3.008 | −0.0668 |
| both_up | q35_4b_ctl_observe_s44 | q35_4b_ctl_dnorm_s44 | 8192 to 16384 | 7.382 | 0.1610 |
| opposed | q35_4b_ctl_observe_s44 | q35_4b_ctl_dnorm_s44 | 16384 to 8192 | −2.553 | −0.3423 |
| reweight | q35_4b_ctl_observe_s44 | q35_4b_ctl_dnorm_s44 | 16384 to 16384 | 1.821 | −0.1145 |
| limit | q35_4b_ctl_dnorm_s44 | q35_4b_ctl_dnorm_s44 | 8192 to 16384 | 4.374 | 0.2278 |
| limit | q35_9b_s_route | q35_9b_s_route | 8192 to 16384 | 5.552 | 0.2565 |
| reweight | q35_9b_s_route | q35_9b_s_mdnorm | 8192 to 8192 | 2.471 | −0.0413 |
| both_up | q35_9b_s_route | q35_9b_s_mdnorm | 8192 to 16384 | 6.727 | 0.1585 |
| opposed | q35_9b_s_route | q35_9b_s_mdnorm | 16384 to 8192 | −3.081 | −0.2979 |
| reweight | q35_9b_s_route | q35_9b_s_mdnorm | 16384 to 16384 | 1.175 | −0.0981 |
| limit | q35_9b_s_mdnorm | q35_9b_s_mdnorm | 8192 to 16384 | 4.256 | 0.1998 |
| limit | q35_9b_ctl_observe_s43 | q35_9b_ctl_observe_s43 | 8192 to 16384 | 6.002 | 0.2476 |
| reweight | q35_9b_ctl_observe_s43 | q35_9b_ctl_dnorm_s43 | 8192 to 8192 | 2.616 | −0.0147 |
| both_up | q35_9b_ctl_observe_s43 | q35_9b_ctl_dnorm_s43 | 8192 to 16384 | 7.083 | 0.1802 |
| opposed | q35_9b_ctl_observe_s43 | q35_9b_ctl_dnorm_s43 | 16384 to 8192 | −3.386 | −0.2623 |
| reweight | q35_9b_ctl_observe_s43 | q35_9b_ctl_dnorm_s43 | 16384 to 16384 | 1.081 | −0.0674 |
| limit | q35_9b_ctl_dnorm_s43 | q35_9b_ctl_dnorm_s43 | 8192 to 16384 | 4.467 | 0.1949 |
| limit | q35_9b_ctl_observe_s44 | q35_9b_ctl_observe_s44 | 8192 to 16384 | 6.054 | 0.2684 |
| reweight | q35_9b_ctl_observe_s44 | q35_9b_ctl_dnorm_s44 | 8192 to 8192 | 3.047 | −0.0231 |
| both_up | q35_9b_ctl_observe_s44 | q35_9b_ctl_dnorm_s44 | 8192 to 16384 | 7.159 | 0.1694 |
| opposed | q35_9b_ctl_observe_s44 | q35_9b_ctl_dnorm_s44 | 16384 to 8192 | −3.007 | −0.2915 |
| reweight | q35_9b_ctl_observe_s44 | q35_9b_ctl_dnorm_s44 | 16384 to 16384 | 1.105 | −0.0991 |
| limit | q35_9b_ctl_dnorm_s44 | q35_9b_ctl_dnorm_s44 | 8192 to 16384 | 4.111 | 0.1924 |

Source data · [limits.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/limits.csv)

**Allowing both to change.** Each size and seed supplies four evaluations, crossing the two weighting rules with both limits. We use the six distinct pairs among them. We hide the cap values and require the predictor to recover both directions, allowing either factor to stay fixed (Appendix E).

**Table 7.** **Adding length improves the joint score from 33 to 45 of 54.** Entries count predictions with both directions right. The last column gives the central 95% range for the combined result under question resampling. The last row uses 62 additional checkpoints from the same study.

| Change | Pairs | Scores | Lengths | Both | Range |
| --- | --- | --- | --- | --- | --- |
| Weighting only | 18 | 18 | 16 | 18 | [15, 18] |
| Limit only | 18 | 7 | 12 | 15 | [8, 16] |
| Weighting and higher limit | 9 | 6 | 5 | 6 | [6, 9] |
| Weighting and lower limit | 9 | 2 | 9 | 6 | [5, 8] |
| All pairs | 54 | 33 | 42 | 45 | [37, 50] |
| Other models, limit only | 62 | 18 | 43 | 38 | [23, 57] |

Source data · [limits_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/limits_summary.csv)

On those 62 models the combined rule recovered every cap increase but also inferred 24 spurious changes in weighting. This motivates matching the cap whenever possible.

## E. Joint prediction and the effect of changing size

### E.1 Crossing an intervention with a generation limit

At each size we average profiles across the three student seeds separately for each of four states. A state specifies unit or adaptive weighting and a low or high cap. For each ordered pair of distinct states, we average the corresponding difference over the two training sizes. These 12 vectors plus zero form the alternatives. We normalize each channel by the root mean square of the norms of the 12 training differences for that channel.

At the remaining size we test each of six unordered pairs once per seed. We orient weighting changes toward adaptive and cap-only changes toward the higher cap. The alternatives include both directions. Reversing a pair negates the observed vector and gives no new evidence. A prediction is correct if the nearest vector agrees on the sign of each change, including zero. Ties that disagree on either sign are unresolved. A higher limit can therefore be correctly detected while a spurious training change still makes the joint prediction wrong.

When the only alternatives were a switch at 16K and more tokens with no switch, a simple rule distinguished all 27 cases. It predicted more tokens if the mean log length ratio was positive. This rule fails to describe the full problem, where both factors can change together. In the full comparison, lengths alone recovered the cap direction in 54 of 54 cases and both directions in 42. The combined method got both right in 45. On the additional 62 checkpoints it detected every cap increase and falsely inferred a simultaneous switch to unit in 12 and to adaptive in 12.

### E.2 When two sizes are withheld

We next learned all 13 alternatives on one size and compared the other two. The test cap stayed fixed within each pair but was hidden from the classifier. We included both caps. For the 36 pairs with the same weighting rule the combined method wrongly called a switch in every case. It got the training direction right for 18 of 36 actual switches, always favoring adaptive. After subtracting the difference between initial checkpoints, the corresponding scores were 27 of 36 unchanged and 30 of 36 switches. Both directions, including the unchanged cap, were correct in 57 of 72 cases. Only four had both directions correct without subtraction.

In Figure 1 we instead fix and disclose the cap. This removes the need to infer it and lets us test reference choices under a common, known limit.

**Table 8.** **The companion adjustment is less reliable for the router.** At 16K, each percentage averages the fraction of correctly identified unchanged pairs and the fraction of switched pairs labeled with the exact direction. Always predicting no switch yields 50%. Raw uses the observed difference. Initial and Companion subtract their own differences.

| Target | Raw | Centered | Two caps | Initial | Companion |
| --- | --- | --- | --- | --- | --- |
| Single teacher | 13.9 | 30.6 | 52.8 | 83.3 | 86.1 |
| Integration | 13.9 | 25.0 | 33.3 | 61.1 | 77.8 |
| Router | 11.1 | 25.0 | 30.6 | 22.2 | 52.8 |
| Weights | 25.0 | 41.7 | 41.7 | 72.2 | 100.0 |

Source data · [access_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/access_summary.csv)

For each three-class problem we test all nine combinations of two endpoint labels per size pair, including three with no change. The six ordered differences at the training size and zero supply the templates. Centered removes the mean of each six-element channel. Two caps measures how each endpoint responds to the higher cap, then differences those responses.

## F. Robustness to features and the sampling budget

**Offsets.** For an unadjusted score s, a correct no-switch prediction needs an offset between s−0.5 and s+0.5. A switch to adaptive needs an offset below s−0.5 and the reverse above s+0.5. Table 2 intersects these restrictions. Using the mean score of the eight comparisons with the other two seeds gave 36/36 at 16K and 35/36 at 8K. At each seed the four-score mean equals the midpoint in Section 5. We then removed all adaptive-to-unit switches and centered the remaining scores across all three seeds per size pair. This gave 20/27 at 16K. Removing the opposite direction instead gave 22/27. The companion retained 27/27 in both subsets.

**Seeds.** Fitting on each seed alone with early imitation gave 36/36 at 16K and 34, 33 and 32 at 8K. Pairing different seeds across endpoints and fitting on all three gave 72/72 and 69/72. Both rotations of the other seed in Figure 1 gave identical counts at 16K. These checks reuse the same runs. Both labeled scores in Figure 2 used seed 44.

### F.1 Which measurements carry the prediction?

**Table 9.** **Omitting mathematics costs more than omitting either other domain.** Correct out of 36 with the early-imitation companion. Ranges are the middle 95% of question resamples at each cap.

| Available information | 16K | Range | 8K | Range |
| --- | --- | --- | --- | --- |
| Accuracy only | 33 | [20, 34] | 36 | [26, 36] |
| Lengths only | 36 | [31, 36] | 26 | [22, 31] |
| Overall mean accuracy | 27 | [19, 33] | 36 | [24, 36] |
| Overall mean log length | 29 | [22, 33] | 23 | [15, 25] |
| Remove overall means | 35 | [26, 36] | 34 | [23, 36] |
| Omit mathematics | 19 | [10, 25] | 12 | [10, 20] |
| Omit code | 36 | [28, 36] | 35 | [26, 36] |
| Omit instructions | 36 | [29, 36] | 36 | [31, 36] |
| Hold out seed and second suites | 35 | [25, 36] | 34 | [26, 36] |
| Hold out seed and first suites | 35 | [25, 35] | 29 | [23, 33] |

Source data · [companions.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/companions.csv)

Single-channel tests use only accuracy or length. Overall means reduce each observation to one number. The last two rows exclude the target seed from fitting and also hold out one suite per domain. The first suites are AIME 2025, LiveCodeBench v5 and IFEval. The second are AIME 2026, LiveCodeBench v6 and IFBench. Domain order is fixed.

### F.2 Subsampling from recorded outputs

Each repetition uses 25 questions per suite, sampled without replacement and shared across models. We draw from recorded test counts without replacement using the hypergeometric distribution. Each checkpoint and question contributes the same draw subset to every contrast. Subsets are independent across models. Calibration stays fixed.

With early imitation, accuracy alone averaged 37.6%, 42.3%, 49.0% and 53.8% correct for one, two, four and six draws per question. Keeping all draws on those problems (4,300 calls per checkpoint) gave 76.5% with accuracy and 95.3% after adding length. Lengths are unavailable for draw subsets.

The equal-call comparison (Appendix G) uses five draws per question plus a sixth on 110 random questions. Keeping every draw on five questions per suite instead assigns 640 of 860 calls to math, up from about 287. Expected output volume rises from 4.88 to 5.84 million tokens per checkpoint, averaged over 18 targets and three companions.

We sample cap hits separately from grades. With the companion on all 1,243 questions, cap incidence alone gave 36/36 at 16K, 30 at 8K and 28 when fitting at 16K and testing at 8K.

## G. What can an observer measure in practice?

**An alternative without a companion.** We examined the 60 AIME questions with 64 draws each after seeing the effect of dropping math.

**Table 10.** **Cap rates alone recover 32 of 36 comparisons without a reference at 16K.** Raw uses only the target pair after calibration. Adjusted also uses early imitation. Each test needs a labeled third size.

| AIME only | Raw 16K | Adjusted 16K | Raw 8K | Adjusted 8K |
| --- | --- | --- | --- | --- |
| Two accuracies | 9 | 35 | 9 | 36 |
| Two lengths | 24 | 36 | 18 | 33 |
| Two cap rates | 32 | 36 | 27 | 28 |
| Scores and lengths | 9 | 36 | 12 | 36 |

Source data · [math_features.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/math_features.csv)

The six-suite combined score with the companion gained four decisions over raw AIME cap rates at 16K. The paired resampling range was [−3,12]. Cap rates transferred poorly to science (Appendix H).

**One exam.** We [checked each suite separately](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/baselines.csv). With the companion, log mean length on AIME 2026 alone gave 36/36 at 16K and 32/36 at 8K. The other five suites gave 10 to 33 correct at 16K. Both the AIME 2026 length and raw AIME cap rules falsely attributed all six switches per fixed substitute to adaptive weighting at 16K.

**Table 11.** **Concentrating calls on fewer questions did little for accuracy alone.** Mean percentage correct over 36 comparisons, 2,000 subsamples at 16K and 860 calls per checkpoint. The 95% range is for early imitation. Always predicting no switch gives 50%.

| Measurements | Items | Raw | Initial | Companion | Range |
| --- | --- | --- | --- | --- | --- |
| Accuracy only | 150 | 25.0 | 51.5 | 53.2 | [33.3, 75.0] |
| Accuracy only | 30 | 25.3 | 49.5 | 52.7 | [33.3, 75.0] |
| Cap incidence only | 150 | 74.1 | 48.9 | 88.7 | [63.9, 100.0] |
| Cap incidence only | 30 | 72.9 | 49.2 | 87.8 | [66.7, 100.0] |
| Mean lengths only | 30 | 54.1 | 60.5 | 89.5 | [72.2, 100.0] |
| Accuracy and lengths | 30 | 27.4 | 61.3 | 72.6 | [50.0, 91.7] |

Source data · [allocation.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/allocation.csv) · [volume.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/volume.csv)

One allocation uses 150 questions with five or six draws each. The other uses 30 with more draws on math. Only the latter allows us to reconstruct lengths. A direct comparison requires 1,720 test calls, rising to 3,440 for the companion adjustment without caching. Both assume existing calibration.

**Table 12.** **The same preference update can have different effects.** Decreases in refusal in points after direct preference optimization (DPO) from [Lu et al. (2026)](https://arxiv.org/abs/2607.25063v1), Tables 11 and 13, averaged over three seeds. Base skips further pretraining. Web and Safety use different data for the last 500 million tokens.

| Outcome | OLMo Base | OLMo Web | OLMo Safety | Pythia Web | Pythia Safety |
| --- | --- | --- | --- | --- | --- |
| AdvBench | 21.6 | 11.7 | 8.4 | 10.0 | −0.3 |
| BeaverTails | 36.7 | 33.0 | 27.8 | 32.7 | 11.6 |
| XSTest-unsafe | 55.0 | 51.9 | 35.7 | 33.2 | 20.2 |
| Overall | 37.8 | 32.2 | 24.0 | 25.3 | 10.5 |

Source data · [pretraining.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/pretraining.csv)

On Pythia, compare stopping after supervised training with adding DPO. Given the OLMo Web effect of 32.2 points, offsets between −9.2 and −5.6 relative to the supervised pair work. With OLMo Base, 37.8 exceeds the sum of the Pythia effects and no shift works. Rounding moves each inequality by at most 0.15 points. Uncertainty over further training runs remains unknown.

## H. Transfer across training projects

**Comparisons.** The direct test of multi-teacher on-policy distillation against mixed reinforcement learning uses the 4B and 8B Qwen3 pairs of [Wu et al. (2026)](https://arxiv.org/abs/2608.27409v2) and a Qwen3.5 9B pair from [Trung et al. (2026)](https://arxiv.org/abs/2611.23034v2). The latter project trains multimodal specialists. We measure only text. The merge test uses both Qwen3 sizes, Open-MOPD SmolLM3 ([Gao et al., 2026](https://arxiv.org/abs/2608.19098v1)) and three Qwen3.5 sizes ([Li et al., 2026](https://arxiv.org/abs/2609.35347v1)). For SmolLM3 we constructed a task-arithmetic merge with coefficient 0.6. For the latter three sizes we used a coefficient of one. The stage comparison uses [Lambert et al. (2024)](https://arxiv.org/abs/2411.15124v5) and [Team Olmo (2025)](https://arxiv.org/abs/2512.13961v2). The preference and final reinforcement stages start from different checkpoints and do not isolate the effect of one optimizer.

**Openings.** We reanalyze 36,864 saved replies from 32 configurations to 48 shared problems, each posed as a solution, a program or a rewrite under two instructions with four draws per prompt. We truncate at 128 normalized characters from 64-token generations. Similarity averages prefix agreement, literal character-trigram cosine similarity and trigram cosine similarity after masking words and numbers. For each task we measure agreement between distinct draws and agreement across wordings. The change representation takes the two differences from the parent and adds half the unbiased squared maximum mean discrepancy ([Gretton et al., 2012](https://jmlr.org/papers/v13/gretton12a.html)) from that parent, per task.

**Table 13.** **Ordering a known pair is easier than recognizing an isolated update in the merge test.** Single counts decisions on one checkpoint or update. Order forces one example of each label per pair. The last columns refit single predictions separately on each half of the questions.

| Alternatives | Input | Single | Order | Half 1 | Half 2 |
| --- | --- | --- | --- | --- | --- |
| Student or mixed RL | Endpoint | 2/6 | 0/3 | 3/6 | 2/6 |
| Student or mixed RL | Change | 3/6 | 1/3 | 4/6 | 3/6 |
| Student or merge | Endpoint | 6/12 | 5/6 | 7/12 | 6/12 |
| Student or merge | Change | 9/12 | 6/6 | 9/12 | 8/12 |
| DPO or final RL | Endpoint | 2/4 | 0/2 | 2/4 | 2/4 |
| DPO or final RL | Change | 4/4 | 2/2 | 4/4 | 4/4 |

Source data · [opening_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/opening_summary.csv) · [opening_predictions.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/opening_predictions.csv)

We fit centroids on all other projects, averaging sizes within project before weighting projects equally. On the six student versus merge pairs the change rule got every ordering right. Replacing the three Li sum merges with averages at test time reduced this to four. When comparing endpoints across projects using only the six agreement features, subtracting the original parents gave 9 of 22 unchanged cases and 10 of 22 switch directions correct. The cross-project comparison does not reproduce the weighting result.

**Earlier science questions.** A second panel contains 50,400 replies to 150 problems, four requests each and six draws on 14 configurations. We calculate the feature mean for each of ten topics and four requests, with both a direct and a parent-adjusted version. We use the two Qwen3 pairs and the multimodal pair for the mixed-RL test. For merges we replace the multimodal pair with SmolLM3. We hold out the entire test project.

**Table 14.** **Cap incidence fails to separate the student from mixed RL.** Entries are correct labels out of six per column. Three raw decisions on the actual cap were ties and received no credit in the mixed-RL comparison. The 1,024-token deadline rescores the same 2,048-token generations.

| Feature | RL raw | RL adjusted | Merge raw | Merge adjusted |
| --- | --- | --- | --- | --- |
| Cap at 2,048 | 2 | 3 | 3 | 3 |
| Deadline at 1,024 | 3 | 3 | 3 | 4 |
| Response length | 3 | 2 | 3 | 3 |
| Accuracy | 4 | 3 | 3 | 3 |

Source data · [science_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/science_summary.csv)

Weights, log probabilities and private reasoning are never inputs to these predictors. The public files contain numeric measurements. The underlying OpenBench replies remain private.

## I. Forecasting, selection and reproduction

**Menu.** Each Qwen3.5 size contributes the three single-teacher students, the uniform pool, the dynamic router, the ordinary label router and the domain-normalized label router. All seven use the published 80-update, seed-42 schedule. Every gain is relative to that size's initial model.

**Table 15.** **Correct recipe labels do not guarantee the most accurate forecast.** Mean absolute errors in percentage points over 63 predictions per split, from three sizes, seven recipes and three domains. Each target size is held out of fitting.

| Forecast | Forward error | Reverse error |
| --- | --- | --- |
| Inferred recipe | 1.85 | 2.08 |
| True recipe | 1.75 | 2.23 |
| Carry over the observed domain change | 1.68 | 1.68 |
| Mean change across recipes | 2.46 | 2.52 |
| Predict no change | 2.95 | 2.71 |

Source data · [tuning.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/tuning.csv) · [forecast.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/forecast.csv) · [utility.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/utility.csv)

We fit three-dimensional centroids to the first suites at the other two sizes, then identify the nearest recipe for each held-out student. We forecast its changes on the second suites using that recipe's mean changes at the two training sizes. The inferred labels were correct in 8 of 21 cases and in 10 when we reversed the suites. A tie falls back to the pooled mean. The carry-over rule uses the observed change at the test size in each domain. Its error minus the inferred-recipe error was −0.17 points [−0.85,0.45] in the forward split and −0.40 [−0.95,0.30] in reverse.

**Table 16.** **A domain-specific choice at 2B came close to the best observed gain.** Means across three domains and two target sizes in percentage points. The reverse analysis swaps which suite informs the choice and which evaluates it. Values are rounded separately.

| Selection rule | Gain | Regret | Reverse gain | Reverse regret |
| --- | --- | --- | --- | --- |
| Domain winner at 2B | 4.86 | 0.028 | 3.52 | 0.081 |
| Matching teacher | 4.71 | 0.174 | 3.53 | 0.069 |
| Overall winner at 2B | 4.12 | 0.762 | 2.12 | 1.479 |
| Uniform choice | 2.28 | 2.601 | 1.49 | 2.112 |
| Hindsight best | 4.88 | 0.000 | 3.60 | 0.000 |

Source data · [tuning.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/tuning.csv) · [selection.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/selection.csv) · [utility.csv](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/results/utility.csv)

We chose the 2B winner per domain and tested it on the second suite at each larger size. Both splits picked the corresponding teacher for math and code and adaptive weights for instruction following. Regret is the gain lost relative to the best candidate in hindsight. We average gains over ties. In the forward split only instruction following at 9B fell short, by 0.17 points. The gain over choosing the matching specialist was 0.15 points [−1.14,0.31]. The observed mean gap to the best candidate of 0.028 points is small relative to the range [0.016,1.597] from reselecting both the 2B recipe and the target winner on each question resample. Selection on noisy scores affects the hindsight comparator too.

### I.1 Reproduction and availability

The [experiment directory](https://github.com/BrandeisPatrick/openbench/tree/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify) contains all prediction tables, the [initial protocol](https://github.com/BrandeisPatrick/openbench/blob/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify/protocol.md), subsequent plans and an input manifest. The study uses OpenBench revision `2e915f0660`. Run `python -m experiments.identify` in its development environment to recompute the 54 tables offline. The [manuscript directory](https://github.com/BrandeisPatrick/manuscripts/tree/main/post-training) includes the figures, their underlying values and the build instructions.

The adapted grade, token and truncation counts are from [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We include no third-party benchmark text. The available numeric inputs permit independent statistical reproduction. Inspection of the earlier response text requires the private archive. No new inference, optimization or proprietary model attribution was conducted in this reanalysis.
