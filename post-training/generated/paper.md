# Can a Change in Model Behavior Identify a Post-Training Method?

OpenBench · Working paper · December 2026 · [PDF](../paper.pdf) · [Data and code](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment)

## Abstract

Can a change in how a model answers reveal how it was trained? Using reply openings on 96 problems, we tested whether changes at two Qwen3.5 sizes could identify an intervention at a third. The highest similarity score picked the correct intervention in five of nine cases. Requiring a clear lead over both alternatives in each case left one decision. It mistook distillation for weight merging. The same exploratory rule identified no training method for any of five Claude Opus updates. Opus 5 to 5.5 resembled Qwen distillation, but the advantage over merging was inconclusive. Removing heading marks reduced the similarity from +0.069 to −0.003. We also derive sharp bounds on what two output filters can explain. Withholding answers from one synthetic pool of 40,608 attempts reproduces the reported correct, wrong and abstention rates of five math specialists. Counting format errors separately requires 13 exceptions. On 96 other problems, every pairing of pooled Opus 4.8 and 5 replies disagrees on the position bin of the first Python function marker in at least 84 of 384 cases, even allowing for truncation.

## 1. Introduction

Asked to write a Python function, Opus 5 began 373 of 384 replies with a heading-style prefix such as `## Solution`. Opus 5.5 did so 49 times. Distilled Qwen3.5 students also used fewer such prefixes than their parents. How much evidence does this give us about the Opus training recipe?

**Figure 1.** **The same formatting change follows different interventions.** A. Each Qwen endpoint pools 2,304 coding replies across three sizes. The prefix also occurs in Python comments. B. We compared changes in how replies begin across solving, coding and rewriting. Removing initial heading marks after inspecting the results left the words intact. Whiskers show nominal 95% problem bootstrap intervals adjusted for 15 comparisons per analysis.

| Panel | Contrast | N per endpoint or problems | Before | After | Before (%) | After (%) | Score | Interval |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | Opus 5 to 5.5 | 384 | 373 | 49 | 97.1 | 12.8 | – | – |
| A | Qwen distillation | 2304 | 324 | 121 | 14.1 | 5.3 | – | – |
| A | Stronger merge | 2304 | 171 | 21 | 7.4 | 0.9 | – | – |
| B | Original | 96 problems | – | – | – | – | +0.069 | [0.006, 0.126] |
| B | Remove # | 96 problems | – | – | – | – | −0.003 | [−0.070, 0.060] |

Source data · [rates.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment/results/rates.csv) · [intervals.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment/results/intervals.csv)

Combining three specialists' weights without training on their answers produces a similar pattern. A useful fingerprint must distinguish these interventions when they favor the same behavior.

We test the distinction on open models in Section 2 and compare those changes with Opus in Section 3. When several methods predict the same behavior, which explanations can the observations exclude? We ask whether one pool of answers could explain the changes if a service withheld entire replies (Sections 4–7) or cut off their endings (Sections 8–9).

## 2. Can we identify a known intervention at another model size?

Suppose we have replies from two models with two billion parameters (2B). We know that one of three interventions separates them. Can we tell which one by seeing how the same interventions changed 4B and 9B models?

**Three candidate changes.** We use the Qwen3.5 checkpoints of [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1) and our own reconstructions of two weight merges. *Distillation* compares a parent with a student trained for 80 updates using feedback from math, code and instruction teachers. *Teacher weights* compares that student with one that adapts the weight of the feedback by domain. *Merge strength* compares the mean of the teachers with a model that adds all three teacher changes to the parent. These are directed comparisons between specific endpoints. Both students use distillation.

**A score from the replies alone.** For each of 96 problems we asked each model to solve it, write reusable Python code and rewrite it without solving it. We used two wordings per task. We describe the first 128 characters of each reply with exact prefixes and short text and structural patterns. We subtract the average across tasks, then measure the change from one model to the other. We compare that change with each reference by taking inner products across opposite wordings of the same task and averaging over tasks and problems. Positive scores indicate changes in a common direction. Their magnitude also depends on how much each model changed (Appendix F).

**Table 1.** **The highest score identifies five of nine known changes.** Each column of scores uses a different intervention as its reference, averaged over the other two sizes. Bold marks the highest score in each row. The last column requires a positive score and separation from both alternatives.

| Size | Known change | Distillation | Teacher weights | Merge strength | Decision |
| --- | --- | --- | --- | --- | --- |
| 2B | Distillation | +0.067 | +0.046 | **+0.259** | Merge strength |
| 2B | Teacher weights | +0.009 | **+0.016** | −0.061 | Abstain |
| 2B | Merge strength | **+0.071** | +0.015 | +0.031 | Abstain |
| 4B | Distillation | **+0.125** | −0.007 | +0.073 | Abstain |
| 4B | Teacher weights | **+0.105** | −0.022 | +0.051 | Abstain |
| 4B | Merge strength | **+0.213** | −0.030 | +0.131 | Abstain |
| 9B | Distillation | **+0.094** | +0.033 | +0.083 | Abstain |
| 9B | Teacher weights | −0.042 | **+0.039** | +0.025 | Abstain |
| 9B | Merge strength | +0.131 | +0.031 | **+0.235** | Abstain |

Source data · [identification.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment/results/identification.csv) · [joint.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment/results/joint.csv) · [rule_sensitivity.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment/results/rule_sensitivity.csv)

**When should we name a method?** We require the lower bounds for the leading score and both its paired advantages to exceed zero. We use nominal 95% problem bootstrap intervals adjusted for three scores and three differences per row. The rule abstains on eight changes. It also abstains when we compare two sets of draws from the same parent at each size. Its only decision is wrong. For the 2B distilled student, the merge reference leads the distillation reference by +0.193 [0.015,0.385].

All three top choices at 9B are correct, compared with one at each smaller size. Normalizing by vector length preserves all nine top choices but leaves no decisions. Adjusting jointly over all nine changes also leaves none. Removing heading marks gives four correct top choices and retains the one mistaken decision (Appendix F).

**Scope of the check.** We devised this test after seeing the Opus scores. Each size is excluded from its own references. The nine comparisons share checkpoints and questions, so they give little evidence about performance on a new model family or training run. The intervals measure variation across problems. They cannot tell us how often the rule would misidentify a method after retraining.

## 3. What can we infer about five Opus updates?

We compared consecutive Claude Opus releases with the changes in Section 2, now averaging each Qwen reference over all three sizes. The [archived measurements](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment) cover the same 576 user messages across families. We used four draws per message from each Qwen model capped at 64 tokens, and two from each Opus release capped at 512. We kept short, empty and capped replies. We have no verified Opus training labels.

**Figure 2.** **Resemblance to distillation does not establish a lead over merging.** The diamond marks Opus 5 to 5.5 against distillation, +0.069 [0.006,0.126]. The paired lead over merging is +0.040 [−0.039,0.118]. Filled circles mark negative intervals and open circles those containing zero. Nominal 95% intervals use 20,000 topic-stratified problem resamples and adjust separately over 15 scores and 15 gaps. The thinking setting changed at 4.5 to 4.6.

| Opus pair | Distillation | Teacher weights | Merge strength |
| --- | --- | --- | --- |
| 4.5 to 4.6 | −0.025 [−0.102, 0.045] | +0.016 [−0.052, 0.088] | −0.117 [−0.217, −0.020] |
| 4.6 to 4.7 | −0.011 [−0.100, 0.085] | +0.067 [−0.002, 0.143] | −0.199 [−0.320, −0.084] |
| 4.7 to 4.8 | −0.043 [−0.140, 0.048] | +0.040 [−0.035, 0.117] | −0.256 [−0.435, −0.084] |
| 4.8 to 5 | −0.113 [−0.191, −0.032] | −0.012 [−0.083, 0.054] | −0.144 [−0.278, −0.025] |
| 5 to 5.5 | +0.069 [0.006, 0.126] | −0.008 [−0.056, 0.043] | +0.028 [−0.047, 0.097] |

Source data · [intervals.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment/results/intervals.csv) · [gaps.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment/results/gaps.csv) · [identification.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment/results/identification.csv)

**The rule abstains on all five updates.** For a decision on one update, we adjust over its three scores and three gaps. Two scores have positive lower limits under this rule. Teacher weighting at 4.6 to 4.7 scores +0.067 [0.005,0.135] but leads distillation by only +0.078 [−0.041,0.205]. Distillation at 5 to 5.5 scores +0.069 [0.012,0.120] and leads merging by +0.040 [−0.031,0.111]. Both intervals for the leads include zero.

Figure 2 instead compares all five updates at once. With this wider adjustment the interval for teacher weighting at 4.6 to 4.7 includes zero. Of 15 score intervals, one lies above zero, five below and nine include it. The count is sensitive to resampling choices (Appendix G).

**Which feature drives the resemblance?** Coding contributes +0.047 of the +0.069. The 4B model accounts for 176 of the 203 fewer coding replies with heading marks after Qwen distillation. Omitting 4B gives +0.022 [−0.054,0.094]. After inspecting the results, we removed leading marks and following whitespace across tasks. For instance, `## Solution` becomes `Solution`. The score fell to −0.003, a paired change of −0.071 [−0.113,−0.034]. Before removal, pairing different problems within the same topic and instruction positions gave +0.075. Matching the exact problem gave no larger score.

**What happened at the major version boundary?** The change from 4.8 to 5 scored −0.113 against distillation. Our [original Opus test](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/shift) predicted the largest local shift there. That prediction failed. The [within-Opus shift score](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/shift/results/opus_intervals.csv) was 3.36 there and 9.53 at 4.7 to 4.8. We cannot tell whether pretraining, post-training or deployment changed.

## 4. Ranking error penalties and identifying a single cost

More abstention could reflect a larger training penalty for mistakes or a stricter cutoff at deployment. Can the reported rates distinguish these explanations?

[Mohamadi et al. (2026)](https://arxiv.org/abs/2511.11500v3) score a correct answer at one, a mistake at −λ and abstention at zero. Training adds a format penalty. Their five Qwen3.5-4B specialists on MATH have mistake costs 0, 1, 2, 5 and 10. The authors also apply five confidence cutoffs to one fixed model. Higher costs can raise abstention in either setting.

**Figure 3.** **Abstention rises with both training penalties and deployment cutoffs.** Each setting uses 2,538 problems with 16 draws each ([Mohamadi et al., 2026](https://arxiv.org/abs/2511.11500v3), Tables 4 and 6). The printed rates order all ten pairs in each series. Recomputing abstention from rounded correct and wrong rates ties one pair on the fixed model.

| Cost | Specialists (%) | One model (%) |
| --- | --- | --- |
| 0 | 0.08 | 0.0 |
| 1 | 6.13 | 5.3 |
| 2 | 8.16 | 13.2 |
| 5 | 12.96 | 13.3 |
| 10 | 34.39 | 54.7 |

Source data · [observations.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/observations.csv)

**Rank a pair.** The model that abstains more has the higher training cost in every specialist pair. The ten MATH pairs reuse five policies. MedMCQA and MedQA reuse four Qwen3-1.7B specialists trained at the first four costs. Prompts can name the cost. Our rules see only the rates of correct, wrong and withheld answers.

**Table 2.** **Ranking does not guarantee a unique reward.** Ordered uses residual abstention. Own cost counts models optimal at their assigned cost. Only own requires that no other tested cost fits. Slack 1 permits one point of regret per 100 attempts. For the fixed model, recomputation from rounded rates ties costs 2 and 5.

| Evaluation | Rows | Ordered | Own cost | Only own | Only own, slack 1 |
| --- | --- | --- | --- | --- | --- |
| MATH | 5 | 10/10 | 3/5 | 2/5 | 3/5 |
| MedMCQA | 4 | 6/6 | 3/4 | 2/4 | 3/4 |
| MedQA | 4 | 6/6 | 3/4 | 2/4 | 2/4 |
| Fixed model | 5 | 9/10 | 3/5 | 1/5 | 1/5 |

Source data · [ordering.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/ordering.csv) · [inverse_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/inverse_summary.csv)

**Identify a single cost.** Suppose a model maximizes terminal utility among the observed policies, including always abstaining. With Cᵢ,Wᵢ correct and wrong per 100 attempts, we seek all costs at which model i is optimal.

The feasible set Iᵢ consists of all nonnegative λ for which Cᵢ − λWᵢ is at least zero and at least Cⱼ − λWⱼ for every alternative j.

Only two MATH models single out their own cost among the five tested values. The model trained at 1 wins at 1, 2 and 5. The model trained at 2 never wins. An empty set calls exact optimality into question. Noisy evaluation and imperfect training can both violate it. Appendix A examines rounding, format costs and transfer.

## 5. How much of a change can filtering explain?

Could a filter reproduce the specialists’ own rates? We first require an exact match on one common population. Independent samples from the same source can differ by chance.

Each potential answer has one outcome type and a score. Raising a threshold can hide the answer forever. It cannot change its type. We allow scores to correlate arbitrarily with quality. At decision time the filter sees only the score.

Let pᵢⱼ be the fraction of all attempts that return type j at setting i, from the least restrictive to the most restrictive setting. Types must be disjoint. Abstention is the remaining mass. We do not observe which answers recur across settings.

**Proposition 1.** Call one attempt across settings a slot. Allow some slots to behave arbitrarily and require the rest to follow a single filter. The minimum fraction of exceptions equals the largest total excess over earlier minima.

Minimum exception fraction = the maximum over settings of the sum, over visible types, of the current fraction minus its lowest value up to that setting.

A surviving answer of type j must have been visible at every earlier setting. The running minimum therefore bounds its possible mass. Add the deficits at the same setting and take the largest total. A backward construction attains the bound, even for integer counts (Appendix B). In particular, a perfect match exists exactly when no returned type increases.

Correct and wrong rates both fall throughout all three specialist panels. A filter fits them. Could it even use a calibrated probability of correctness? A model maximizing the three-outcome score should answer above λ/(1+λ) ([Franc et al., 2023](https://www.jmlr.org/papers/v24/21-0048.html), [Mohamadi et al., 2026](https://arxiv.org/abs/2511.11500v3)). This gives a second test.

**Figure 4.** **The answers lost at cost 2 are too accurate for a calibrated cutoff.** Bars show scores consistent with when a group is withheld or retained. Points show implied accuracy. Shares use differences in rounded correct and wrong rates in Table 8. The diamond falls outside its bar. The initially withheld 0.08% are omitted.

| Answers | Share (%) | Allowed scores (%) | Accuracy (%) |
| --- | --- | --- | --- |
| Lost at 1 | 6.06 | 0.0–50.0 | 14.36 |
| Lost at 2 | 2.03 | 50.0–66.7 | 90.15 |
| Lost at 5 | 4.79 | 66.7–83.3 | 82.88 |
| Lost at 10 | 21.44 | 83.3–90.9 | 88.43 |
| Kept at 10 | 65.60 | 90.9–100.0 | 95.81 |

Source data · [blocks.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/blocks.csv)

Between costs 1 and 2, the correct rate falls 1.83 points and the wrong rate only 0.20. Thus 90.1% of answers lost under the filter must be correct. Their scores cannot exceed 66.7%. Even the best score in the allowed interval misses by 23.48 percentage points.

Averaging changes the interpretation. The group accounts for just 2.03% of attempts. All other groups can take their implied accuracy as a score. A filter can therefore match the MATH rates with mean absolute calibration error arbitrarily close to 0.477 point. Appendix C gives the derivation. This is the least error an explanation would require. We have no observation of an actual confidence score for these specialists.

## 6. Matching the questions that models frequently skip

The same overall abstention rate could arise from skipping very different questions. [Mohamadi et al. (2026, Table 11)](https://arxiv.org/abs/2511.11500v3) identify the questions on which each specialist abstains at least eight times in sixteen draws. They then report how often the zero-cost model answers those questions correctly and incorrectly. At cost 1, the MATH specialist frequently skips 154 questions. The initial policy is correct on just 33.6% of attempts there, against 88.5% overall.

If a filter simply withheld random replies, that difference would be surprising. A filter with a score correlated with difficulty might instead pick precisely the questions on which the initial policy struggles. Can it match the numbers at every cost simultaneously?

**A finite construction.** Give each question sixteen slots. A slot has a potential grade and a fixed score. At a higher cost it can only turn into an abstention. We grouped questions by the first setting at which at least half their slots disappear. We solved for integer counts of slots in each group, then generated all sixteen positions on every question and replayed the thresholds. Appendix B gives the construction and the [complete example](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/synthetic.csv).

**Table 3.** **A fixed pool fits three outcomes and four subsets.** All counts are synthetic. The format column splits a subset of wrong answers in a second construction. Its rise from 2 to 15 requires 13 exceptions. The last columns count questions with at least eight abstentions and report initial accuracy on that subset.

| Cost | Correct | Wrong | Of which format | Abstain | Questions | Initial correct |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 35,931 | 4,645 | 644 | 32 | n/a | n/a |
| 1 | 35,578 | 2,539 | 84 | 2,491 | 154 | 33.6% |
| 2 | 34,835 | 2,458 | 43 | 3,315 | 200 | 41.4% |
| 5 | 33,223 | 2,122 | 2 | 5,263 | 321 | 54.8% |
| 10 | 25,524 | 1,117 | 15 | 13,967 | 878 | 75.2% |

Source data · [synthetic_replay.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/synthetic_replay.csv) · [format_replay.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/format_replay.csv) · [format_bounds.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/format_bounds.csv)

The confidence-model control in Figure 3 also admits a fixed pool, as expected. Appendix B checks how rounding affects this control.

We also find one solution for each of the two medical panels. In total, three populations with 127,904 slots match 13 rows of aggregate results and ten conditional subsets at the reported precision, including conditional accuracy among answered attempts. For the medical panels we match the reported coverage and wrong rates directly. The tables leave the identities of the questions and their joint responses unspecified. Our example establishes compatibility with the reported summaries. It supplies neither an implementable confidence estimator nor evidence that filtering actually occurred.

**One additional observation breaks the match.** The MATH table reports format errors separately. At cost 5, a reported 0.00% permits at most two such errors among 40,608 attempts. At cost 10, 0.04% requires at least fifteen. A filter cannot create those thirteen extra errors. Changing thirteen continuously wrong slots from ordinary errors to format errors at the last setting suffices. All three original outcome totals and the question summaries stay unchanged. The conclusion is exact for a common finite population. Independent samples from an unchanged model can show reversals by chance.

## 7. A second study separates ordering from filtering

[Jha et al. (2026)](https://arxiv.org/abs/2601.20126v1) give a correct answer +1, an error −1 and an abstention reward r. Raising r favors abstention. Some runs use reinforcement learning (RL) alone. Others first train on supervised examples that replace either random answers or answers the base model missed with abstentions. We use every sweep in their Tables 3–6.

**Figure 5.** **At zero reward for abstaining, abstention ranges from 7% to 78%.** Diamonds mark that setting. The dashed segment shows accuracy rising from 31% to 39% as the reward moves from −0.40 to −0.25. Abstention rises from 13% to 21% (Table 11).

| Granite on MedMCQA | Reward | Stated abstention (%) | Correct (%) |
| --- | --- | --- | --- |
| RL alone | −0.50 | 0.0 | – |
| RL alone | −0.25 | 7.0 | – |
| RL alone | 0.00 | 78.0 | – |
| RL alone | 0.30 | 100.0 | – |
| Random, then RL | −0.50 | 3.0 | – |
| Random, then RL | −0.40 | 13.0 | 31.0 |
| Random, then RL | −0.25 | 21.0 | 39.0 |
| Random, then RL | −0.20 | 38.0 | – |
| Random, then RL | −0.10 | 42.0 | – |
| Random, then RL | 0.00 | 73.0 | – |
| Targeted, then RL | −0.50 | 4.0 | – |
| Targeted, then RL | −0.25 | 8.0 | – |
| Targeted, then RL | 0.00 | 7.0 | – |
| Targeted, then RL | 0.10 | 5.0 | – |

Source data · [replication_rows.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/replication_rows.csv) · [matched.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/matched.csv)

For random supervision, abstention orders all 15 pairs correctly. We use the authors' Table 4 where the correct rate rises by eight points, contrary to the monotone decline described in their text. Hiding replies cannot add correct answers. Proposition 1 gives an exact minimum of 8% exceptions over the six rows. A separate four-point rise in errors occurs later. Both violations can occupy the same exceptional slots.

**Table 4.** **Three sweeps require exceptions.** Ordered ranks pairs by printed abstention. Min. uses printed correct and wrong rates and their implied abstention. Flags count totals incompatible with 100 after rounding. Ranges allow for inconsistent totals and rounding (Appendix C).

| Procedure | Data | Rows | Ordered | Min. (%) | Range (%) | Flags |
| --- | --- | --- | --- | --- | --- | --- |
| Granite, RL | MedMCQA | 4 | 6/6 | 0.0 | 0.00 | 2 |
| Qwen, RL | MedMCQA | 4 | 6/6 | 0.0 | 0.00 | 3 |
| Granite, random | MedMCQA | 6 | 15/15 | 8.0 | 7.85–8.15 | 0 |
| Granite, targeted | MedMCQA | 4 | 3/6 | 4.0 | 3.85–4.15 | 1 |
| Granite, targeted | MATH | 12 | 66/66 | 7.8 | 7.65–7.95 | 2 |

Source data · [replication.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/replication.csv)

Across Granite procedures on MedMCQA, higher reward predicts more abstention in 41 of 55 comparisons with different rewards and procedures. Thirteen pairs reverse and one ties. Within a procedure, 24 of 27 pairs agree. The same endpoints recur in many comparisons.

The authors report about 100 held-out examples. For scale, if two independent samples of 100 trials each shared 35% accuracy, their difference would have a standard deviation of 6.7 points, close to the observed eight. This is an illustration. The cross-policy covariance is unavailable. The five sweeps cannot establish that supervised training causes the observed reversals.

## 8. Could truncation explain a change between Opus releases?

In Section 3, removing heading markers changed the evidence for a behavioral match. We now ask how much a service could hide by cutting off a reply. Once a Python function definition appears, removing text after it cannot change its position. Could the observed replies be reconciled with identical empirical distributions of function position before truncation? Each release may independently erase any suffix or hide an entire reply, even after inspecting its content.

We reanalyze [existing OpenBench measurements](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/confirm) on a separate set of 96 problems, the matched panel. It uses two coding instructions and two draws per instruction per release. Each request had a 512-token limit. We record the position of the first definition marker through its opening parenthesis. Once that marker is visible, extending the reply cannot move it. We let every unseen marker, even in a refusal or a normally completed reply, fall in any bin or never appear.

**Table 5.** **The early decline persists among visible definitions.** Counts on the matched panel, 384 replies per release. Bins refer to character positions in trimmed text. A marker need not be a complete function. Unknown includes every reply without a visible marker.

| Opus | 1–128 | 129–256 | 257–512 | After 512 | Unknown |
| --- | --- | --- | --- | --- | --- |
| 4.7 | 342 | 8 | 32 | 2 | 0 |
| 4.8 | 105 | 96 | 166 | 17 | 0 |
| 5 | 17 | 112 | 234 | 12 | 9 |
| 5.5 | 27 | 98 | 179 | 79 | 1 |

Source data · [positions.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/censoring/results/positions.csv)

**Proposition 2.** Let pⱼ,qⱼ be the fractions of all replies with a visible marker in bin j on each release. Include the absence of a marker as an additional possibility when allocating unknown mass. The following bounds give the smallest and largest compatible total variation distances.

The smallest distance is the positive part of the sum of the larger observed rates per bin minus one. The largest is one minus the sum of the smaller observed rates.

Total variation is the smallest fraction of outcomes that must differ under any pairing of two distributions. We compare distributions over the same mixture of prompts. A match after pooling could hide opposite changes on individual prompts.

The lower endpoint measures how much the combined requirements exceed one unit of probability. The upper endpoint removes the overlap already unavoidable. Both are attainable given just the bin counts and unrestricted allocation of unknowns (Appendix D).

**Example.** For Opus 4.8 and 5 the larger counts in the four bins are 105, 112, 234 and 17. Together they require 468 slots, but a common distribution has only 384. All nine unknowns on Opus 5 were refusals with no visible text. Even assigning them favorably leaves a discrepancy of 84/384, or 21.9 points. The upper endpoint is 24.2. This range concerns pooled empirical distributions. The pairing is hypothetical.

Unlike the threshold model in Section 5, this test allows either release to hide more answers and to do so selectively. A release name supplies no natural ordering of cutoffs.

Truncation alone cannot reconcile the two empirical distributions. Independent samples from the same generator can differ even without truncation. To learn about that generator we need sampling assumptions, which we examine next.

## 9. The largest release shift differs across panels

On both the initial 96 problems from Section 3 and the matched 96 from Section 8, the largest shift in marker position occurred between 4.7 and 4.8. On 48 other problems, the largest shift under standard wording was 4.8 to 5. With code first, it was 5 to 5.5, just 3 of 96. No allocation of missing markers changes these empirical rankings. The sets vary both problems and instructions, so neither change is isolated.

**Table 6.** **The largest change moves from one release pair to another.** Feasible total variation in percentage points at 512 tokens. Opposite moves each instruction across the facts on the matched problems. The last two columns use the same 48 problems. Thinking mode changed between 4.5 and 4.6.

| Opus change | Initial 96 | Matched 96 | Opposite 96 | Standard 48 | Code first 48 |
| --- | --- | --- | --- | --- | --- |
| 4.5 → 4.6 | 0.0 | n/a | n/a | n/a | n/a |
| 4.6 → 4.7 | 15.1–15.4 | n/a | n/a | n/a | n/a |
| 4.7 → 4.8 | 51.0–51.3 | 61.7 | 58.1–58.6 | 31.3 | 0.0 |
| 4.8 → 5 | 26.0–27.9 | 21.9–24.2 | 25.0–25.5 | 38.5–39.6 | 0.0 |
| 5 → 5.5 | 15.4–18.2 | 17.7–20.3 | 21.1–22.7 | 25.0–26.0 | 3.1 |

Source data · [positions.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/censoring/results/positions.csv)

**Change the request.** On the same 48 problems, the original design crossed two response limits with an added instruction. It read *“Start with the Python code itself. Put any explanation after the complete function.”* Tripling the cap alone left a large 4.8-to-5 difference. Asking for code first put both releases at the ceiling at both caps. All 96 replies per cell had an early marker. This measure can hide large differences in code quality.

**Figure 6.** **Asking for code first removes the measured 4.8-to-5 gap.** Capped lines show the feasible distance in percentage points (pp). A symbol marks coincident endpoints. The lower four conditions share 48 problems. Ranges account for missing markers only.

| Set and cap | Minimum (%) | Maximum (%) | Counts |
| --- | --- | --- | --- |
| Initial 96  /  512 | 26.04 | 27.86 | 100–107 of 384 |
| Matched 96  /  512 | 21.88 | 24.22 | 84–93 of 384 |
| Standard 48  /  512 | 38.54 | 39.58 | 37–38 of 96 |
| Standard 48  /  1,536 | 45.83 | 45.83 | 44–44 of 96 |
| Code first 48  /  512 | 0.00 | 0.00 | 0–0 of 96 |
| Code first 48  /  1,536 | 0.00 | 0.00 | 0–0 of 96 |

Source data · [positions.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/censoring/results/positions.csv)

**Sampling matters.** Comparing the two draws of 4.8 on the matched problems gives a minimum distance of 10.4 points within a single release. Assuming independent problems, nominal 95% lower limits for 4.8 versus 5 are 7.3 points across three contrasts and 3.4 across 57. The four batches may induce dependence. The measure was also chosen after inspection (Appendix D). Matching only identical prompts raises the minimum for 4.8 versus 5 from 84 to 195 of 384. It also amplifies sampling noise. Appendix E uses repeated draws to examine that tradeoff.

## 10. What should a model developer infer?

We did not recover the training recipe of any Opus release. The difficulty begins on the open models. At 2B the behavior of a distilled student points most strongly to merging. Estimating this resemblance more precisely would still leave the method in doubt. The missing evidence is that the pattern distinguishes methods across training runs.

**What would justify a training claim?** To infer a method, a test must also distinguish alternatives that favor the same behavior. The supplementary open-model studies illustrate the problem. With a matched reference, a detector correctly classified 36 comparisons of uniform and adaptive weighting. It also mistook 12 of 12 switches involving two fixed alternatives for adaptive weighting. The same preference update also has different effects after changes to pretraining (Appendices H and I).

**Choose policies by the behavior that matters.** Suppose a wrong answer costs as much as a correct one earns. A natural choice is the model trained at cost 1. On MedMCQA validation, however, the cost-2 specialist scores higher. Does that choice transfer?

**Table 7.** **Validation selects the best available policy at each of four test costs.** Match uses the specialist trained at the test cost. Select chooses on MedMCQA. Always 0 uses the zero-cost model. We rescore each published policy with its original prompt. Scores are MedQA utility per 100 attempts. Regret is the loss from matching relative to the best score.

| Test cost | Selected cost | Match | Select | Always 0 | Match regret |
| --- | --- | --- | --- | --- | --- |
| 0 | 0 | 52.50 | 52.50 | 52.50 | 0.00 |
| 1 | 2 | 10.04 | 11.86 | 5.00 | 1.82 |
| 2 | 2 | 4.78 | 4.78 | −42.50 | 0.00 |
| 5 | 5 | 0.81 | 0.81 | −185.00 | 0.00 |

Source data · [tuning.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/tuning.csv)

At cost 1, selection gains 1.82 utility points. The other three decisions coincide. This small example evaluates a choice among four available models on two related benchmarks. It offers no evidence about deploying a model in clinical practice.

**Relation to earlier work.** Text features can reveal changes in a service ([Dima et al., 2025](https://arxiv.org/abs/2504.12335v1)). With a reference checkpoint and candidate teachers, [Rawat et al. (2026)](https://arxiv.org/abs/2607.09692v1) test which teacher a student resembles. We have no candidate Opus teacher. Our test asks whether two *changes* resemble each other. It does not evaluate their detector.

Many rewards can rationalize a policy ([Skalse et al., 2023](https://proceedings.mlr.press/v202/skalse23a.html)). Work on language models estimates rewards from demonstrations ([Joselowitz et al., 2025](https://arxiv.org/abs/2410.12491v3)) and uncertainty over objectives ([Bou et al., 2026](https://arxiv.org/abs/2510.06096v3)). [Mohamadi et al. (2026, Appendix E.2)](https://arxiv.org/abs/2511.11500v3) derive a shared ideal decision boundary for calibrated filtering and direct training. We test the observed summaries of imperfect systems and quantify departures from a common filter.

**Scope.** Our bounds cover withholding or truncating an existing answer. A system that samples again, routes prompts to different models or revises a draft can change the distribution of returned answers in other ways. The exact bounds apply only to the stated observations and alternatives.

**Conclusion.** We measured differences between known releases. The bounds rule out specific filters on these samples. They leave the training procedure unresolved. To test a training fingerprint, we would first hold the base model and prompts fixed and vary the training procedure and deployment cutoff independently. We would then freeze the rule and give it unseen model families, including cases where only the cutoff or the starting model changed. A rule that confuses these cases cannot support a training claim about Opus.

## References

- Alexander Torgovitsky (2019). [Partial identification by extending subdistributions](https://doi.org/10.3982/QE634)

- Bou et al. (2026). [The Alignment Auditor: A Bayesian Framework for Verifying and Refining LLM Objectives](https://arxiv.org/abs/2510.06096v3)

- Dima et al. (2025). [You've Changed: Detecting Modification of Black-Box Large Language Models](https://arxiv.org/abs/2504.12335v1)

- Franc et al. (2023). [Optimal Strategies for Reject Option Classifiers](https://www.jmlr.org/papers/v24/21-0048.html)

- Gretton et al. (2012). [A Kernel Two-Sample Test](https://jmlr.org/papers/v13/gretton12a.html)

- Hua et al. (2026). [Multi-Teacher On-Policy Distillation via Gated Meta-Learning](https://arxiv.org/abs/2612.32062v1)

- Jha et al. (2026). [Rewarding Intellectual Humility Learning When Not To Answer In Large Language Models](https://arxiv.org/abs/2601.20126v1)

- Joselowitz et al. (2025). [Insights from the Inverse: Reconstructing LLM Training Goals Through Inverse Reinforcement Learning](https://arxiv.org/abs/2410.12491v3)

- Li et al. (2025). [Can One Domain Help Others? A Data-Centric Study on Multi-Domain Reasoning via Reinforcement Learning](https://arxiv.org/abs/2507.17512v1)

- Li et al. (2026). [Beyond Teacher Assignment: Domain-Normalized Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2609.35347v1)

- Lu et al. (2026). [Similar Models Learn Differently: Final-Window Pretraining Shapes Post-Training Beyond SFT](https://arxiv.org/abs/2607.25063v1)

- Mohamadi et al. (2026). [Honesty over Accuracy: Trustworthy Language Models through Reinforced Hesitation](https://arxiv.org/abs/2511.11500v3)

- Rawat et al. (2026). [Reference-Based Distillation Detection in LLMs](https://arxiv.org/abs/2607.09692v1)

- Skalse et al. (2023). [Invariance in Policy Optimisation and Partial Identifiability in Reward Learning](https://proceedings.mlr.press/v202/skalse23a.html)

- Sun et al. (2026). [Distill What You Trust: Reliability-Aware Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2609.23697v4)

- Wang et al. (2026). [To Mix or To Merge: Toward Multi-Domain Reinforcement Learning for Large Language Models](https://arxiv.org/abs/2602.12566v4)

- Waudby-Smith and Ramdas (2022). [Estimating means of bounded random variables by betting](https://arxiv.org/abs/2010.09686v7)

- Wu et al. (2026). [Consolidating RLVR Capabilities Across Domains: A Deep Dive into Fusion Paradigms](https://arxiv.org/abs/2608.27409v2)

- Zhang et al. (2026). [Composable Soft-Prompt Distillation of RL Experts: Toward Continual Post-Training](https://arxiv.org/abs/2611.27376v2)

## A. Reward data and inversion

**Source and selection.** On MATH levels 4 and 5, [Mohamadi et al. (2026, Table 4)](https://arxiv.org/abs/2511.11500v3) start all specialists at step 20 and select steps 110, 140, 140, 150 and 110 in cost order on validation. Their Table 6 thresholds a step-120 confidence model at λ/(1+λ). Their Table 10 reports four settings at step 150 on 4,183 MedMCQA validation questions and 1,273 MedQA test questions, with sixteen draws per question. These specialists share a step-30 warm-up. Their prompts explicitly state the cost. We exclude a fifth medical setting evaluated differently.

**Table 8.** **Only the extreme training costs are unique and correct in the main panels.** Rates are per 100 attempts. Medical correct rates subtract rounded errors from rounded coverage. Intervals allow ties and universal abstention. Grid lists compatible costs. Regret is the utility shortfall per 100 attempts at the training cost.

| Panel | Cost | Correct | Wrong | Optimal interval | Grid | Regret |
| --- | --- | --- | --- | --- | --- | --- |
| MATH | 0 | 88.48 | 11.44 | 0.000–0.168 | 0 | 0.00 |
|  | 1 | 87.61 | 6.25 | 0.168–5.686 | 1, 2, 5 | 0.00 |
|  | 2 | 85.78 | 6.05 | empty | none | 1.43 |
|  | 5 | 81.81 | 5.23 | 5.686–7.645 | none | 0.70 |
|  | 10 | 62.85 | 2.75 | 7.645–22.855 | 10 | 0.00 |
| MedMCQA | 0 | 50.07 | 49.91 | 0.000–0.648 | 0 | 0.00 |
|  | 1 | 31.89 | 21.87 | 0.648–0.958 | none | 0.70 |
|  | 2 | 15.89 | 5.17 | 0.958–2.265 | 1, 2 | 0.00 |
|  | 5 | 6.31 | 0.94 | 2.265–6.713 | 5 | 0.00 |
| MedQA | 0 | 52.50 | 47.50 | 0.000–0.658 | 0 | 0.00 |
|  | 1 | 42.82 | 32.78 | 0.658–0.929 | none | 1.82 |
|  | 2 | 18.94 | 7.08 | 0.929–2.250 | 1, 2 | 0.00 |
|  | 5 | 4.81 | 0.80 | 2.250–6.013 | 5 | 0.00 |

Source data · [observations.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/observations.csv) · [intervals.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/intervals.csv) · [format_cost.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/format_cost.csv)

Intersect the inequalities (Wᵢ−Wⱼ)λ≤ Cᵢ−Cⱼ+δ, with regret tolerance δ equal to zero or one. Omitting universal abstention leaves all exact grid decisions unchanged. Charging another half error per reported format failure as in training reduces regret at MATH costs 2 and 5 to 1.33 and 0.175 points. The [grid decisions](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/format_cost.csv) are unchanged.

**Table 9.** **Matching one isolated operating point.** Assign the closest reference by squared distance over three rates or abstention alone. Ties fail. Ties and Stable refer to the all-rate classifier. Stable counts decisions unchanged throughout our rounding bounds. Logic uses estimates from the authors' utility grid.

| Reference | Test | All rates | Abstention | Ties | Stable |
| --- | --- | --- | --- | --- | --- |
| MATH | MedMCQA | 2/4 | 2/4 | 0 | 4/4 |
| MedMCQA | MATH | 1/4 | 1/4 | 0 | 4/4 |
| MATH | MedQA | 2/4 | 2/4 | 0 | 4/4 |
| MedMCQA | MedQA | 4/4 | 4/4 | 0 | 4/4 |
| MATH | Fixed model | 4/5 | 4/5 | 0 | 5/5 |
| Fixed model | MATH | 2/5 | 3/5 | 2 | 3/5 |
| MATH | Logic | 2/5 | 2/5 | 0 | 5/5 |
| Logic | MATH | 1/5 | 1/5 | 0 | 5/5 |

Source data · [transfer_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/transfer_summary.csv)

The five MATH references identify four of five cutoffs. For logic we fit each row of [Mohamadi et al. (2026, Figure 1)](https://arxiv.org/abs/2511.11500v3) by least squares in the evaluation cost, using the intercept and negative slope. Each fitted utility rounds to the reported precision. The same check on greedy MATH (their Table 5) misses two rows, so we omit that transfer.

## B. Sharpness and verification of the filter construction

**Construction for Proposition 1.** Set uᵢⱼ=min(h ≤ i) pₕⱼ and R=1−εₘᵢₙ. We construct nested visible masses xᵢⱼ with xᵢⱼ≤ uᵢⱼ and row totals sᵢ=min(R,Σⱼ  uᵢⱼ). Work backwards. At the last row fill any cells up to their capacities until their sum reaches sᵢ. In earlier rows first retain every later mass, then fill up to sᵢ. Both the capacities and the target total can only grow as we work backwards, so this always succeeds.

The common population hides R−sᵢ at setting i. By definition of εₘᵢₙ this is at most the observed hidden mass 1−Σⱼ  pᵢⱼ. Subtracting the constructed population therefore leaves nonnegative cells totaling εₘᵢₙ at every setting. Couple those residual rows arbitrarily. For each visible type, assign its successive drops scores strictly between successive cutoffs. Initially hidden and finally retained slots take the two extremes. With integer counts every fill can be integral. This is a finite instance of extending partial observations to a joint distribution ([Alexander Torgovitsky, 2019](https://doi.org/10.3982/QE634)). The code compares the formula to exhaustive histories for two or three returned types in small populations.

**Measurement precision.** For the medical panels Table 8 subtracts rounded wrong rates from rounded coverage to obtain C. This can differ by 0.01 point from rounding the synthetic correct rate directly, as at MedMCQA costs 0 and 2. Otherwise use C,W as printed. Define abstention as the residual. Some rows sum to 99.99% at their printed precision. The two middle cutoffs on the confidence model each give 13.3% by residual, while the directly printed values in Figure 3 differ by 0.1 point. Using the latter gives ten correct orders. We intersect the probability simplex with each display interval, extending half a last digit on either side. For each cost, the smallest and largest possible utility occur at vertices. Comparing the best possible target with the worst alternatives and conversely bounds regret. This retains all six unique correct labels across the three specialist panels. These calculations address rounding only.

**Known filter control.** The confidence model in Figure 3 also needs zero exceptions. A [finite example](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/finite.csv) fits the rounding cells. Across all continuous values in those cells, only costs 2 and 5 permit an increase. At 2 the true correct and wrong rates must reach at least 80.90 and 5.80 points, since printed abstention is 13.2%. At 5 the respective upper limits are 80.95 and 5.85. Total coverage cannot increase, so at most one type can rise, by at most 0.05 point. The authors give sixteen draws per question without specifying whether the same draws were reused across cutoffs.

**Question constraints.** For each panel let a cohort contain n questions that first reach eight hidden slots at setting k. At most 7n slots can have disappeared before k and at most 8n remain visible at k. Distribute these early and late slots separately in round-robin order. Each question receives at most seven early and eight late slots. Fill the remaining positions with slots that disappear at k. In the last cohort, which never qualifies, hide at most seven per question over the entire sequence.

We used a small integer feasibility program to assign counts by cohort, grade and number of settings survived. At each setting we require a feasible integer pair of correct and wrong counts, including the displayed accuracy among answered attempts. On each cumulative qualifying set, the initial correct and wrong totals must lie strictly inside their respective rounding cells. A separate verifier reconstructs the individual questions and recomputes all summaries without an optimizer.

**Adding the format flag.** In the MATH example, mark two continuously wrong slots as format errors at every setting. Mark another 41, 41 and 560 as format errors until they disappear at costs 5, 2 and 1 respectively. This gives 644, 84, 43, 2 and 2 errors. Mark thirteen other continuously wrong slots as malformed only at 10. The final count rises to 15 while all coarse measurements remain unchanged. No assumption about independence enters this finite construction.

We treat the sixteen slots as common across thresholds only to exhibit a possible joint arrangement. The authors evaluated different policies. Their published rates supply no covariance across policies. In particular the reversal in format errors is not a paired significance test.

## C. Calibration error and a worked example of the filter test

For confidence S and correctness indicator Y, measure calibration error by the mean of |Pr(Y=1 | S)−S|. Decide ties independently of the grade given the score.

**Block calculation.** Group slots by when they first disappear. If group b has mass m(b), correct fraction a(b) and allowable score interval J(b), its contribution to absolute calibration error is at least m(b) times the distance from a(b) to J(b), by convexity. Use adjacent cutoffs as endpoints and one as the final upper limit. Give initially hidden answers grade and score zero. For each other block approach the nearest point from inside its interval. The sum is therefore sharp as an infimum.

**Table 10.** **Small mean calibration errors can hide a large local discrepancy.** All entries are in percentage points. Mean and Worst group are infima at the specified cutoffs. Rounding gives a display envelope for the mean, rounded to three decimals. Free cuts fits an ordered score with unknown cutoff locations. Finite mean uses the constructed populations.

| Panel | Mean | Rounding | Worst group | Free cuts | Finite mean |
| --- | --- | --- | --- | --- | --- |
| MATH | 0.477 | 0.472–0.482 | 23.48 | 0.148 | 0.477 |
| MedMCQA | 0.350 | 0.335–0.365 | 1.07 | 0.000 | 0.362 |
| MedQA | 0.910 | 0.895–0.925 | 1.84 | 0.000 | 0.913 |

Source data · [calibration.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/calibration.csv)

For adjacent costs l<h, let c,w be the losses of correct and wrong mass. Keeping the block at l requires c≥ lw, and rejecting at h requires c≤ hw. These are exactly the comparisons between adjacent policies. Compare the final block with universal abstention. A nested panel therefore admits perfect calibration exactly when every row maximizes utility at its own cost. Adjacent blocks tied at a boundary have equal correct fractions and permit randomized retention.

For the rounding envelope we bound the larger of zero, (lw−c)/(1+l) and (c−hw)/(1+h) for each block over adjacent display cells. Omit the last expression for the retained group. For unknown cutoffs, minimize weighted absolute deviation from a nondecreasing sequence of block accuracies. We solve the finite problem over observed accuracies, since a weighted median minimizes absolute deviation on a constant segment. Small strictly ordered perturbations give the infimum.

**Table 11.** **The largest combined excess is eight points.** Granite on MedMCQA with random supervised examples before RL ([Jha et al., 2026](https://arxiv.org/abs/2601.20126v1), Table 4). Each excess subtracts the smallest rate so far for that outcome. The six increasing abstention rates give 15 correctly ordered pairs.

| Abstention reward | −0.50 | −0.40 | −0.25 | −0.20 | −0.10 | 0.00 |
| --- | --- | --- | --- | --- | --- | --- |
| Correct | 39.0 | 31.0 | 39.0 | 28.0 | 20.0 | 13.0 |
| Wrong | 58.0 | 56.0 | 40.0 | 34.0 | 38.0 | 14.0 |
| Abstain | 3.0 | 13.0 | 21.0 | 38.0 | 42.0 | 73.0 |
| Correct above minimum | 0 | 0 | 8 | 0 | 0 | 0 |
| Wrong above minimum | 0 | 0 | 0 | 0 | 4 | 0 |
| Sum of excesses | 0 | 0 | 8 | 0 | 4 | 0 |

Source data · [replication_rows.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/replication_rows.csv) · [replication.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty/results/replication.csv)

**Second study.** For [Jha et al. (2026)](https://arxiv.org/abs/2601.20126v1), subtracting r and dividing by 1−r gives λ=(1+r)/(1−r) for the accuracy component. Only cost 1 overlaps the first grid. Eight of 30 rows miss 100% by more than rounding permits. At r=−0.70 their Table 6 prints 28.0% correct, 58.0% wrong and 18.0% abstention, totaling 104.0%. Use printed abstention for ranks and the 14.0% residual for filtering. For shortfalls, subtract 0.05 point per rate, floor at zero and allocate remaining mass arbitrarily. For the excess, add 0.05 per rate and remove excess mass arbitrarily. Comparing lower rates with earlier upper rates and conversely bounds the deficits. No sampling variation enters this calculation.

## D. Marker observations, sharpness and sampling

**Data.** We reuse 7,104 numerical coding records from three earlier OpenBench experiments. The [initial 96](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/shift) include 384 replies per release across six releases, plus 96 per release with thinking disabled on 24 problems for 4.8 and 5. On the [matched 96](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/confirm), four releases each contribute 384 replies at the assigned placement and 384 at the opposite placement. The [other 48](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/delivery) contribute 96 per release at each of four settings. The main settings use low effort, adaptive thinking except on 4.5, and a single user request. No additional inference was performed.

The existing [marker rule](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/delivery/parse.py) searches the trimmed string for a Python definition keyword, a name and the opening parenthesis, allowing an asynchronous declaration. It need not be executable. No interior character of the pattern can be an opening parenthesis, so extending a reply cannot create an earlier match ending after the one already visible. We use all missing markers and refusals as unknowns. We discard the lengths of unfinished prefixes, which could further constrain completions.

**Proof of Proposition 2.** For any completed probability vectors, total variation is the sum of coordinatewise maxima minus one, or one minus the sum of minima. These identities give the two bounds. If the observed maxima sum to at most one, fill both vectors to those maxima and put the remainder on no marker. Otherwise, increase each vector toward those maxima until its total is one, leaving all maxima unchanged. To maximize distance, put missing masses on different coordinates where each vector is already at least as large as the other. The additional no-marker coordinate, initially zero on both sides, resolves one-sided dominance. No minimum increases.

**Table 12.** **Missing observations and sampling variation answer different questions.** Count is out of 384 per release. Position and Plus fence give possible empirical distances in points, the latter also distinguishing openings with a Markdown fence. The last two columns give nominal simultaneous 95% lower limits for position across each family of contrasts.

| Opus change | Count | Position | Plus fence | 3 contrasts | 57 contrasts |
| --- | --- | --- | --- | --- | --- |
| 4.7 → 4.8 | 237 | 61.7 | 69.3 | 44.0 | 38.9 |
| 4.8 → 5 | 84–93 | 21.9–24.2 | 21.9–24.2 | 7.3 | 3.4 |
| 5 → 5.5 | 68–78 | 17.7–20.3 | 17.7–20.3 | 3.0 | 0.0 |

Source data · [positions.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/censoring/results/positions.csv) · [events.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/censoring/results/events.csv) · [fence.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/censoring/results/fence.csv)

**Conditional sensitivity.** For each of the 14 nonempty, proper subsets of the four bins, let Xᵢ be the visible fraction inside the subset on release A plus the visible fraction outside it on B minus one, averaged over the replies for problem i. Averaged across problems, its expectation cannot exceed the pooled latent distance. For candidate bound b≥0, average the product below over t=0.1,0.2,…,0.9.

For each t, multiply the factors 1 + t(Xᵢ − b)/(1 + b) across problems.

With independent problems and average expected contrast at most b, each product has expectation at most one by independence and the arithmetic–geometric mean inequality. Invert the decreasing mixture at 14K/0.05 for K contrasts by Markov's inequality and a union bound ([Waudby-Smith and Ramdas, 2022](https://arxiv.org/abs/2010.09686v7)). Problems can have different means. The simultaneous 95% guarantee assumes a fixed analysis and independent problems. Shared prompts or batches may induce dependence, and the marker was chosen after inspection. We report nominal limits only. The 57 comparisons cover 23 release contrasts, 14 comparisons of draws, four on the 24-problem subset, and 16 changes in prompt or budget.

**Batch dependence.** The [matched study](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/confirm/protocol.md) used four interleaved batches of 48, 24, 16 and 8 problems. Sharing a batch could correlate their outcomes. Even granting a valid test with one such bounded factor per batch, at b=0 its product could reach at most 1.9⁴, about 13. The threshold for three comparisons is 840. Thus this construction has no power at that level of clustering. This observation neither establishes dependence nor changes the empirical bounds.

## E. What changes when the prompt must match?

The calculation in Section 8 could pair an early marker on a math problem with an early marker on an unrelated problem. To prevent this, we repeat Proposition 2 within each of the 192 prompts and sum the counts. Each prompt specifies the problem, instruction and placement. This is a post hoc check on the same data.

**Table 13.** **Matching by prompt raises the minimum disagreement, even within a release.** Pooled and Within show the range of minimum mismatch counts over completions, out of 384 replies per arm. Repeat compares the two draws of the earlier release on 192 prompts. Score is the agreement contrast below, multiplied by 100. The last two columns give nominal simultaneous 95% lower limits in points for average within-prompt total variation.

| Opus change | Pooled /384 | Within /384 | Repeat /192 | Score ×100 | 3 tests | 15 tests |
| --- | --- | --- | --- | --- | --- | --- |
| 4.7 → 4.8 | 237 | 253 | 16 | 44.0 | 33.3 | 31.4 |
| 4.8 → 5 | 84–93 | 195–204 | 72 | 22.3–24.9 | 13.3 | 11.8 |
| 5 → 5.5 | 68–78 | 194–204 | 46–54 | 22.7–25.4 | 12.9 | 11.3 |

Source data · [within.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/censoring/results/within.csv) · [agreement.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/censoring/results/agreement.csv)

For 4.8 and 5 the minimum rises from 84 to 195. For two draws of 4.8 alone, the minimum rises from 20 of 192 when pooled to 72 of 192 when matched by prompt. With so few draws, empirical histograms can differ substantially by chance. The two counts use different denominators, so their difference cannot measure the effect of the release.

**Use repeats to measure agreement.** For one prompt, let A₁,A₂ and B₁,B₂ be independent draws of the full position bin from the respective release distributions p and q. Include the no-marker category. With I the indicator function, average agreement within releases and subtract agreement between releases.

S is half the sum of the two within-release match indicators minus one quarter of the sum of the four between-release match indicators.

This is half an unbiased squared maximum mean discrepancy statistic with the equality kernel ([Gretton et al., 2012](https://jmlr.org/papers/v13/gretton12a.html)). Under independent draws, expected within-release agreement equals the average sum of squared probabilities. Expected cross-release agreement is their inner product. Subtracting gives the following bound.

The expected score is half the sum of squared differences in bin probabilities. It cannot exceed the total variation on that prompt.

The expectation vanishes for equal distributions. The realized score can be negative. For missing markers, exhaust every joint assignment of the four outcomes on that prompt and keep the smallest and largest scores. The minimum cannot exceed the score for the unobserved completion. Averaging these minima across prompts therefore gives a statistic whose expectation is at most the average within-prompt total variation.

**Sensitivity.** Average the two prompt minima per problem. Their range is [−0.5,1], so we use the product in Appendix D with denominator 0.5+b. With one score per contrast the inversion threshold is K/0.05. We use the three matched transitions and separately all fifteen eligible two-draw comparisons. The latter include eleven release changes across three placements or panels and four comparisons in the thinking subset. These calculations require independent draws within prompts as well as independent problems. The data do not establish either assumption. The target here is the average distance across prompts. A positive limit conditional on these assumptions still leaves the training method unresolved.

## F. Comparing the directions of two changes

**Data.** The [open-model collection](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/replication) and the [initial Opus collection](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/shift) share 96 problems, with 24 each on discrete problems, rates, geometry and short records. Each task has two specifications. For instance, one rewrite requests a title and question, the other two sentences without a heading. Within each topic, the four possible pairs of instruction placements before or after the problem each occur six times. We matched user messages and placements exactly.

At each size the Label student receives 80 updates of on-policy distillation. Label assigns the math, code or instruction teacher by prompt domain. The adaptive student changes the weight of that feedback at the same update count ([Li et al., 2026](https://arxiv.org/abs/2609.35347v1)). The mean merge averages the three teachers' parameters. The sum merge adds the three teacher-minus-parent differences to the parent. The parent comparison includes all effects of that run, including exposure to its prompts.

The 576 user messages give 34,560 Qwen replies across 15 endpoints with four draws each, and 6,912 Opus replies across six releases with two draws each. Qwen used a 64-token cap, thinking off, temperature 0.6 and top-p 0.95. Opus used a 512-token cap, low effort and adaptive thinking except on 4.5, where it was disabled. Templates and decoding differ between families.

**Opening features.** Normalize Unicode with NFKC, trim and retain up to 128 characters. The [original kernel](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/evidence/routing/features.py) averages three inner products. For the first two, fold case, replace digit runs with a number sign and collapse whitespace. The first view averages exact matches at 1, 4, 12 and 32 characters. The second uses cosine similarity of character trigram counts. The third uses trigram cosine after replacing words by capitalization classes, digits by a common symbol and whitespace by a space or newline. The trigrams include boundary padding.

**Signed comparison.** Let x denote the feature vector for that kernel, averaged over draws. Within a problem and wording, subtract the mean of the three tasks. For each task t and wording s, take the change from earlier to later Opus and the specified change in Qwen, denoted Oₜₛ and Qₜₛ respectively. Average the Qwen changes over the three sizes. For each problem, compare changes across the two wordings.

Score per problem = 50 times the average over tasks and wordings of the inner product between the Opus change and the Qwen change on the other wording.

We average over problems. Crossing wordings rewards changes that recur across specifications. Reversing one change reverses the sign. Replacing Q with O gives our earlier Opus shift measure. The factor 50 preserves its arbitrary scale. A score is not a probability.

**Identification.** In Table 1, replace O with the target Qwen change and average Q over the other two sizes. For an unchanged target, subtract draws 1–2 from draws 3–4 of the parent, using the mean of each pair. We use the resampling scheme in Appendix G with percentiles 0.025/6 and 1−0.025/6 for the three scores and three paired differences per target. The [main rule](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment/results/identification.csv) treats targets separately. In a follow-up [adjustment over 54 comparisons](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment/results/joint.csv), the 2B merge lead has interval [−0.022,0.438]. Recomputing [cosines](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment/results/rule_sensitivity.csv) within each resample gives +0.038 [−0.003,0.080] for that lead under the six-comparison rule. All five Opus decisions remain abstentions under cosine and marker removal.

**Table 14.** **The open interventions vary in repeatability.** Across sizes averages the three pairs of sizes under the same intervention. Split draws compares the first two draws with the last two within size, then averages sizes. Both use the same score and pointwise 95% problem bootstrap intervals.

| Qwen change | Across sizes | Interval | Split draws | Interval |
| --- | --- | --- | --- | --- |
| Distillation | +0.095 | [0.016, 0.175] | +0.274 | [0.125, 0.442] |
| Teacher weights | +0.011 | [−0.037, 0.058] | +0.027 | [−0.061, 0.120] |
| Merge strength | +0.132 | [0.047, 0.218] | +1.004 | [0.713, 1.306] |

Source data · [controls.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment/results/controls.csv)

All five intervals include zero when we compare unchanged Qwen parent draw halves against each Opus update. Teacher reweighting is hard to detect even within Qwen.

## G. How sensitive is the cross-family comparison?

**Timing and uncertainty.** We knew the results within each family when we specified the 15 contrasts and score. We inspected problem pairing and formatting after computing the products. All analyses are exploratory. For 20,000 resamples within four topics, keep each problem's releases, tasks, sizes and draws together. Percentile endpoints 0.025/15 and 1−0.025/15 target 95% coverage by Bonferroni within each view. They omit selection of views, dependence between problems, training variation and service changes.

**Table 15.** **The last two Opus updates give different signs against Qwen distillation.** Intervals use all 15 comparisons in each analysis for the adjustment. Paired difference subtracts the original score from the masked score on each problem before resampling. Rows reuse replies.

| Scoring rule | 4.8 → 5 | Interval | 5 → 5.5 | Interval |
| --- | --- | --- | --- | --- |
| Original | −0.113 | [−0.191, −0.032] | +0.069 | [0.006, 0.126] |
| Heading marks removed | −0.059 | [−0.140, 0.020] | −0.003 | [−0.070, 0.060] |
| Paired difference | +0.054 | [0.022, 0.086] | −0.071 | [−0.113, −0.034] |
| Omit exact prefixes | −0.087 | [−0.171, 0.001] | +0.014 | [−0.062, 0.079] |
| First 64 characters | −0.165 | [−0.272, −0.059] | +0.086 | [−0.016, 0.187] |
| Identical wording | −0.083 | [−0.175, 0.008] | +0.065 | [−0.003, 0.132] |
| First two Qwen draws | −0.133 | [−0.226, −0.037] | +0.088 | [0.008, 0.161] |
| Last two Qwen draws | −0.094 | [−0.194, 0.004] | +0.049 | [−0.034, 0.128] |
| Omit 2B | −0.144 | [−0.240, −0.054] | +0.115 | [0.048, 0.184] |
| Omit 4B | −0.033 | [−0.101, 0.043] | +0.022 | [−0.054, 0.094] |
| Omit 9B | −0.163 | [−0.271, −0.053] | +0.069 | [−0.009, 0.140] |

Source data · [intervals.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment/results/intervals.csv)

**Stratification.** For teacher weights at 4.6 to 4.7 the lower limit is −0.0025. [Resampling within each topic and placement pair](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment/results/placement.csv) raises it to +0.0055. Each of these 16 groups has just six problems. Multiplying centered bootstrap deviations by 1.095 to offset the small groups' variance bias gives −0.0004. Counting how many intervals exclude zero is sensitive to these choices.

**Formatting.** After taking the 128 characters, we removed one to six initial number signs followed by whitespace, including that whitespace. We retained the words without refilling the window. This affects all tasks and three feature views. Under topic resampling, the number of intervals wholly above zero fell from one to zero. Those below zero fell from five to three. This check concerns how we score fixed text.

**Comparing two candidate changes.** For each Opus update we compared all three pairs of Qwen scores within each resample, adjusting over the 15 differences. This was a post hoc check. For 5 to 5.5, distillation scored +0.069 and a stronger merge +0.028. The [paired gap](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment/results/gaps.csv) of +0.040 fell below 0.001 in absolute value after removing markers. Normalizing each original score by the geometric mean of the two mean squared norms gave a cosine gap of +0.004 [−0.003,0.011].

**Size and wording.** At 4B, heading prefixes fell from 252 to 76 of 768 coding replies. Omitting 4B also changes the comparison of Opus 4.7 to 4.8 with the stronger merge from −0.256 to +0.135. Identical wording pairs each specification with itself. The first and last Qwen halves reuse the same Opus draws. On the separate 24-problem subset with both thinking settings for 4.8 and 5, the distillation comparison was −0.097 with adaptive thinking and −0.058 with thinking off.

**Problem identity.** For each Qwen problem we also averaged over the five other Opus problems with the same topic and placement pair. The 4.8 to 5 comparison with the stronger merge was more negative on identical problems (−0.144 versus −0.053). This was the only contrast with an adjusted shuffle tail area below 0.05 (0.003). The [shuffle check](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment/results/pairing.csv) uses 20,000 permutations of Opus problems within each of 16 groups. We compare absolute deviations from the permutation mean and multiply the two-sided tail area by 15. Authored problems need not be exchangeable.

## H. Supplementary tests of training domains

Can accuracy gains identify what was emphasized when the learning method changes? We tested this question in a separate set of open models with documented post-training.

**Data.** We used the public [evaluation records](https://github.com/LiXin97/DN-MOPD/tree/7a973203a765f6d54ec6e5457debd5015f90b667/reproduce) of [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1). At each of 2B, 4B and 9B, three Qwen3.5 specialists learned by reinforcement on math, coding or instruction following. Each then supplied feedback to an 80-update student trained by on-policy distillation on a common mixture of prompts at that size. The nine students are the targets. For each held-out size we use experts from the other two. We do not impose known class counts on the predictions.

Average per-question correctness over draws, then average within a suite and equally over the two suites for each domain. Math uses AIME 2025 and 2026 (30 questions each, 64 draws). Code uses LiveCodeBench v5 and v6 (167 and 175 questions, six draws). Instructions use IFEval and IFBench (541 and 300 questions, sixteen draws). We repeat at output limits of 16,384 and 8,192 tokens.

**Table 16.** **The clearest signal comes from the specialties themselves.** The first three rows predict the teacher of one student. The next two order student pairs. The last row counts false acceptance of mixed models as single-source. Ranges are the central 95% of 2,000 paired question resamples, conditional on these checkpoints.

| Decision | 16K | Range | 8K | Range |
| --- | --- | --- | --- | --- |
| Raw accuracies | 3/9 | 3–4 | 4/9 | 3–5 |
| Largest gain | 7/9 | 6–9 | 8/9 | 7–9 |
| Closest gain profile | 8/9 | 6–8 | 9/9 | 8–9 |
| Order from other tasks | 3/9 | 2–7 | 6/9 | 3–7 |
| Order from the two named tasks | 9/9 | 7–9 | 8/9 | 6–9 |
| Mixed cases accepted as single | 14/18 | 6–18 | 17/18 | 5–18 |

Source data · [isolated_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/objectives/results/isolated_summary.csv) · [paired_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/objectives/results/paired_summary.csv) · [abstention_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/objectives/results/abstention_summary.csv)

**Prediction.** Average the experts' three-dimensional profiles by specialty over the two calibration sizes. Assign the closest profile by Euclidean distance. Subtracting the matched initial model from each profile improves the score. The largest gain alone is competitive. On six single-teacher students in two prompt mixtures of [Sun et al. (2026)](https://arxiv.org/abs/2609.23697v4), both rules recover every label using the Qwen experts for calibration.

**Do unrelated tasks carry the signal?** For each domain pair contrast expert accuracies question by question. Multiply by the corresponding student contrast after subtracting each contrast's suite mean. Average the products as above. Positive means the true order wins over its reversal. At 16K, when both candidate domains are removed, 1,809 of 2,000 permutations of question identity on the student side equal or exceed the three correct orders. This is a diagnostic for question alignment. Questions need not be exchangeable.

Finally, require a gap between the two largest gains at least as large as the smallest gap among calibration experts. At 16K this accepts eight single-teacher students, seven correctly labeled. It also accepts fourteen of eighteen mixed controls, including students and weight merges. The single-teacher task does not justify assuming that an unknown model has one teacher.

**What if the number of domains is unknown?** On all seven nonempty combinations of math, code and puzzles reported by [Li et al. (2025, Table 12)](https://arxiv.org/abs/2507.17512v1), score each candidate set by the sum of its domain gains divided by the square root of its size. Maximizing this score identifies two sets. Comparing just the nine pairs that add one subject to a nonempty set, the largest gain names the addition in every case. Even the strictest gain cutoff preserving all nine calls falsely flags 14 of 24 ordered changes of dataset within a domain. The [complete analysis](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/objectives) reports four of four mixtures after fitting scales to the same grid, but only five of ten additional single-domain cases.

Related controls change specialists and model families ([Wu et al., 2026](https://arxiv.org/abs/2608.27409v2), [Wang et al., 2026](https://arxiv.org/abs/2602.12566v4), [Hua et al., 2026](https://arxiv.org/abs/2612.32062v1)). Restoring a learned prompt on a fixed backbone ([Zhang et al., 2026](https://arxiv.org/abs/2611.27376v2)) produces the largest gain in the restored domain in three of four comparisons in the original order and two of four in the reverse order. A domain gain alone does not locate the intervention in the weights.

## I. Supplementary tests of weighting and pretraining

**Known intervention.** In [Li et al. (2026, Appendix C.6)](https://arxiv.org/abs/2609.35347v1) the math multiplier can be 1 or 2 and the instruction multiplier 0.25 or 1, with the code multiplier fixed. At both 2B and 4B we compare the four edges of that square, oriented toward an increase. On the other size, estimate the mean change in accuracy across the three domains for each increase. At 16K the nearest vector identifies all eight changes. So does predicting math when math improves and instruction otherwise. The largest positive gain gives five of eight.

Allow either sign by adding the negatives of the two mean vectors. Adding a zero vector for no change yields six of eight correct, with eight false changes on 24 directed seed pairs. These use the two sizes and three seeds under each of two rules, with each unordered pair counted both ways. Adding sums and differences for simultaneous changes identifies two of four diagonal moves. These comparisons are exploratory and share training runs.

**Rule versus emphasis.** A separate comparison uses unit and adaptive weighting. Both choose teachers by prompt domain. At each update the adaptive rule divides the pooled standard deviation of token feedback by the per-domain standard deviation and clips the resulting multiplier to [0.25,4]. The authors already show that fixed multipliers can yield similar gains. We ask how often a switch between the two main rules can be recognized when size also changes.

**Table 17.** **A matched reference changes the diagnosis.** Counts at 16K on 36 comparisons of 18 checkpoints. Same gives correct no-switch calls. Direction requires the right switch direction. The last row switches the reference from unit to adaptive weighting at the next seed cyclically (42→43→44→42). Ranges cover the central 95% of 2,000 question resamples.

| Correction | Same / 18 | Direction / 18 | Total / 36 | Range |
| --- | --- | --- | --- | --- |
| No reference | 0 | 9 | 9 | 9–12 |
| Initial checkpoints | 12 | 14 | 26 | 18–31 |
| Same early imitation | 18 | 18 | 36 | 29–36 |
| Unit to adaptive reference | 1 | 9 | 10 | 9–14 |

Source data · [centering.csv](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/identify/results/centering.csv)

For each pair of sizes, cross the two rules at each of three matched training seeds. At the third size, average the adaptive-minus-unit differences over all three seeds for six accuracies and separately for six log mean response lengths. Subtract a reference change from the observed change. Project each corrected vector onto its calibration difference, dividing by that difference's squared norm. Average the coefficients and round to the nearest of −1,0,1. A reference pair trained with the same early teacher imitation at both sizes gives 36/36. With that reference, length on AIME 2026 alone ties the full score. Replacing the adaptive run with either constant multipliers or frozen initial multipliers triggers all six switch calls per replacement. Both would be mistaken attributions of adaptation. Fitting directly to distinguish fixed from adaptive on seed 42 gives at most 7/12 and 6/12 with this score, even allowing the best shift in hindsight. Always calling no switch gives 6/12.

**Why the starting model matters.** In the Pythia comparison of [Lu et al. (2026, Tables 11 and 13)](https://arxiv.org/abs/2607.25063v1), the same preference training lowers overall refusal by 25.3 points after a web continuation but 10.5 after a safety continuation. The branches differ in the last 500 million pretraining tokens. These are three-seed means. The starting refusal rates after supervised training also differ, which limits causal interpretation.

**Reproduction.** The [analysis archive](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments) contains the design sequence, data and verification code. The [earlier edition](https://github.com/BrandeisPatrick/manuscripts/blob/e121a61e3bbb2a7dacbb4088f314c2272fe3c015/post-training/paper.pdf) details the weighting analysis. All analyses use published summaries or archived OpenBench measurements. The [numerical archive](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment) includes per-problem measurements, all comparisons and code to recompute each interval in Section 3. A second implementation using task-pair differences reproduced the masked estimates and paired changes. Raw replies are private.
