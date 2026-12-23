# Can Black-Box Tests Distinguish Post-Training from Output Filtering?

OpenBench · Working paper · December 2026 · [PDF](../paper.pdf) · [Data and code](https://github.com/BrandeisPatrick/openbench/tree/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty)

## Abstract

Output statistics can rule out a specific filter without establishing that training changed. We test whether one fixed set of answers can match a series of reported results when the only intervention is to withhold more answers. On a math benchmark, abstention correctly ranks all ten pairs of models by the penalty for mistakes during training. A filter still matches the rates of correct, wrong and withheld answers and the reported summaries of frequently skipped questions. We derive the minimum fraction of answers that must depart from this explanation. Counting format errors separately requires just 13 exceptions among 40,608 attempts. In a six-setting sweep from a second study, based on about 100 examples per setting, the printed rates require exceptions for 8% of a hypothetical common pool despite perfect ranking. We also compare where Python definitions appear in Claude Opus replies. Even after allowing for truncation, position bins differ in at least 84 of 384 comparisons under the best pairing of Opus 4.8 and 5 replies pooled across prompts. These bounds concern empirical distributions. Sampling variation and prompt effects limit inferences about the underlying policies.

## 1. Introduction

A team can penalize wrong answers more heavily in training. It can also keep one model fixed and suppress answers below a confidence cutoff. [Mohamadi et al. (2026)](https://arxiv.org/abs/2511.11500v3) show that the two approaches share an ideal decision boundary. Can an observer distinguish them in actual output data?

**Figure 1.** **Abstention rises under both interventions.** Circles show five separately trained MATH specialists. Diamonds show five cutoffs on one confidence model. Each setting uses 2,538 problems with 16 draws each ([Mohamadi et al., 2026](https://arxiv.org/abs/2511.11500v3), Tables 4 and 6). The printed rates order all ten pairs in each series. Recomputing abstention from the other two rounded rates ties one pair on the fixed model.

| Cost | Specialists (%) | One model (%) |
| --- | --- | --- |
| 0 | 0.08 | 0.0 |
| 1 | 6.13 | 5.3 |
| 2 | 8.16 | 13.2 |
| 5 | 12.96 | 13.3 |
| 10 | 34.39 | 54.7 |

Source data · [observations.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/observations.csv)

The two series differ. An observer could distinguish these particular systems. A harder question is whether *any* fixed set of possible answers could produce the specialist results. We give an exact test, construct a population that passes it and show which additional measurement breaks the match.

This distinction also matters when comparing model releases. An observer who can rule out a proposed filtering rule can narrow the search even without access to weights. We apply the same reasoning to a different way of hiding content, truncating a reply before the code appears.

## 2. What can an observer recover about the reward?

[Mohamadi et al. (2026)](https://arxiv.org/abs/2511.11500v3) evaluate a correct answer at one point, a mistake at −λ and abstention at zero. Their training rule adds a format penalty of −0.5λ for violations. We study the three-outcome evaluation score first. How much of the cost of a mistake can we recover from the fractions correct, wrong and withheld?

We study five Qwen3.5-4B specialists on MATH, trained at costs 0, 1, 2, 5 and 10. Four Qwen3-1.7B specialists trained at the first four costs appear on both MedMCQA and MedQA. Those two evaluations reuse the same policies. We hide names, prompts, confidence and cost labels from each prediction rule. The models themselves may see the cost in the prompt. Varying a cost can therefore change both training and the request. Our retrospective tests count format errors as wrong, following the authors.

**Order two models.** Choose the one that abstains more as the higher-cost policy. This orders every specialist pair within each evaluation (Table 1). Sorting gives all labels if each candidate cost occurs exactly once and its value is known in advance. The ten MATH pairs reuse five policies.

**Table 1.** **Exact ordering does not ensure a unique reward.** Ordered counts pairs ranked by residual abstention. Own cost counts rows optimal at their assigned cost. Only own requires that this be the only compatible grid value. Slack 1 allows one point of regret per 100 attempts in the same test. The fixed model has deployment costs only.

| Evaluation | Rows | Ordered | Own cost | Only own | Only own, slack 1 |
| --- | --- | --- | --- | --- | --- |
| MATH | 5 | 10/10 | 3/5 | 2/5 | 3/5 |
| MedMCQA | 4 | 6/6 | 3/4 | 2/4 | 3/4 |
| MedQA | 4 | 6/6 | 3/4 | 2/4 | 2/4 |
| Fixed model | 5 | 9/10 | 3/5 | 1/5 | 1/5 |

Source data · [ordering.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/ordering.csv) · [inverse_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/inverse_summary.csv)

**Identify one model.** Assign the label of the closest reference in squared distance across the three rates. Ties receive no credit. On the four shared costs, MATH references identify two of four MedMCQA policies. Reversing the direction gives one of four. Yet the five MATH references correctly identify four of five *cutoffs* on the fixed model in Figure 1. The prediction can succeed even when no weight has changed.

**Infer a set of costs.** Suppose a policy maximizes terminal utility among the observed alternatives, including always abstaining. Let Cᵢ and Wᵢ denote correct and wrong answers per 100 attempts. Find every cost at which policy i would be optimal.

The feasible costs are all nonnegative λ for which Cᵢ − λWᵢ is at least zero and at least Cⱼ − λWⱼ for every alternative j.

The MATH policy trained at 1 is optimal at 1, 2 and 5. The policy trained at 2 is never optimal on this menu. As a sensitivity check, charging another half error per reported format failure lowers the cost-2 regret from 1.43 to 1.33 points and the cost-5 regret from 0.70 to 0.175. The [compatible grid values](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/format_cost.csv) stay the same. An empty interval challenges exact optimality, which imperfect training and noisy evaluation can both violate. Appendix A gives the specialist intervals.

## 3. How much of a change can filtering explain?

We first treat the reported proportions as exact requirements on one finite population or probability distribution. A failure to match them need not rule out independent samples from a common source.

Each potential answer has one outcome type and a score. Raising a threshold can hide the answer forever. It cannot change its type. We allow scores to correlate arbitrarily with quality. At decision time the filter sees only the score.

Let pᵢⱼ be the fraction of all attempts that return type j at setting i, from the least restrictive to the most restrictive setting. Types must be disjoint. Abstention is the remaining mass. We do not observe which answers recur across settings.

**Proposition 1.** Call one attempt across settings a slot. The smallest fraction of slots that must be allowed to behave arbitrarily, with all others following a single filter, is

Minimum exception fraction = the maximum over settings of the sum, over visible types, of the current fraction minus its lowest value up to that setting.

A surviving answer of type j must have been visible at every earlier setting. The running minimum therefore bounds its possible mass. Add the deficits at the same setting and take the largest total. A backward construction attains the bound, even for integer counts (Appendix B). In particular, a perfect match exists exactly when no returned type increases.

Both correct and wrong rates fall throughout all three specialist panels. A fixed filter fits them. Could it even use a calibrated probability of correctness? A model maximizing the three-outcome score should answer above λ/(1+λ) ([Franc et al., 2023](https://www.jmlr.org/papers/v24/21-0048.html), [Mohamadi et al., 2026](https://arxiv.org/abs/2511.11500v3)). This gives a second test.

**Figure 2.** **The answers lost at cost 2 are too accurate for a calibrated cutoff.** Bars show scores that would remove each group at the stated MATH cost. Points show implied accuracy. Shares use differences in rounded correct and wrong rates in Table 7. The diamond falls outside its bar. The initially withheld 0.08% are omitted.

| Answers | Share (%) | Allowed scores (%) | Accuracy (%) |
| --- | --- | --- | --- |
| Lost at 1 | 6.06 | 0.0–50.0 | 14.36 |
| Lost at 2 | 2.03 | 50.0–66.7 | 90.15 |
| Lost at 5 | 4.79 | 66.7–83.3 | 82.88 |
| Lost at 10 | 21.44 | 83.3–90.9 | 88.43 |
| Kept at 10 | 65.60 | 90.9–100.0 | 95.81 |

Source data · [blocks.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/blocks.csv)

Between costs 1 and 2, the correct rate falls 1.83 points and the wrong rate only 0.20. Thus 90.1% of answers lost under the filter must be correct. Their scores cannot exceed 66.7%. Even the best score in the allowed interval misses by 23.48 percentage points.

Averaging changes the interpretation. The group accounts for just 2.03% of attempts. All other groups can take their implied accuracy as a score. A filter can therefore match the MATH rates with mean absolute calibration error arbitrarily close to 0.477 point. Appendix C gives the derivation. This is the least error an explanation would require. We have no observation of an actual confidence score for these specialists.

## 4. Can a filter match summaries of frequently skipped questions?

A stronger test uses information about the questions behind the averages. [Mohamadi et al. (2026)](https://arxiv.org/abs/2511.11500v3), Table 11 identify the questions on which each specialist abstains at least eight times in sixteen draws. They then report how often the zero-cost model answers those questions correctly and incorrectly. At cost 1, the MATH specialist frequently skips 154 questions. The initial policy is correct on just 33.6% of attempts there, against 88.5% overall.

If a filter simply withheld random replies, that difference would be surprising. A filter with a score correlated with difficulty might instead pick precisely the questions on which the initial policy struggles. Can it match the numbers at every cost simultaneously?

**A finite construction.** Give each question sixteen slots. A slot has a potential grade and a fixed score. At a higher cost it can only turn into an abstention. We grouped questions by the first setting at which at least half their slots disappear. We solved for integer counts of slots in each group, then generated all sixteen positions on every question and replayed the thresholds. Appendix B gives the construction and the [complete example](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/synthetic.csv).

**Table 2.** **One synthetic MATH population fits the three outcomes and all four question subsets.** The last columns count questions with at least eight abstentions and report initial accuracy on that subset. A second construction splits format errors from other wrong answers. All counts are synthetic.

| Cost | Correct | Wrong | Of which format | Abstain | Questions | Initial correct |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 35,931 | 4,645 | 644 | 32 | n/a | n/a |
| 1 | 35,578 | 2,539 | 84 | 2,491 | 154 | 33.6% |
| 2 | 34,835 | 2,458 | 43 | 3,315 | 200 | 41.4% |
| 5 | 33,223 | 2,122 | 2 | 5,263 | 321 | 54.8% |
| 10 | 25,524 | 1,117 | 15 | 13,967 | 878 | 75.2% |

Source data · [synthetic_replay.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/synthetic_replay.csv) · [format_replay.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/format_replay.csv) · [format_bounds.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/format_bounds.csv)

The confidence-model control in Figure 1 also admits a fixed pool, as expected. Appendix B checks how rounding affects this control.

We also find one solution for each of the two medical panels. In total, three populations with 127,904 slots match 13 rows of aggregate results and ten conditional subsets at the reported precision, including conditional accuracy among answered attempts. For the medical panels we match the reported coverage and wrong rates directly. The tables leave the identities of the questions and their joint responses unspecified. Our example establishes compatibility with the reported summaries. It supplies neither an implementable confidence estimator nor evidence that filtering actually occurred.

**One additional observation breaks the match.** The MATH table reports format errors separately. At cost 5, a reported 0.00% permits at most two such errors among 40,608 attempts. At cost 10, 0.04% requires at least fifteen. A filter cannot create those thirteen extra errors. Changing thirteen continuously wrong slots from ordinary errors to format errors at the last setting suffices. All three original outcome totals and the question summaries stay unchanged. The conclusion is exact for a common finite population. Independent samples from an unchanged model can show reversals by chance.

## 5. A second study separates ordering from filtering

[Jha et al. (2026)](https://arxiv.org/abs/2601.20126v1) give a correct answer +1, an error −1 and an abstention reward r. Raising r favors abstention. Some runs use reinforcement learning (RL) alone. Others first train on supervised examples that replace either random answers or answers the base model missed with abstentions. We use every sweep in their Tables 3–6.

**Figure 3.** **At the same reward, abstention ranges from 7% to 78%.** Diamonds mark zero reward for abstaining. The three panels use the same model family and task. Random and targeted refer to which examples teach abstention before RL. In the center panel, abstention rises from 13% to 21% as correct answers rise from 31% to 39% between rewards −0.40 and −0.25 (Table 10).

| Granite on MedMCQA | Reward | Stated abstention (%) |
| --- | --- | --- |
| RL alone | −0.50 | 0.0 |
| RL alone | −0.25 | 7.0 |
| RL alone | 0.00 | 78.0 |
| RL alone | 0.30 | 100.0 |
| Random, then RL | −0.50 | 3.0 |
| Random, then RL | −0.40 | 13.0 |
| Random, then RL | −0.25 | 21.0 |
| Random, then RL | −0.20 | 38.0 |
| Random, then RL | −0.10 | 42.0 |
| Random, then RL | 0.00 | 73.0 |
| Targeted, then RL | −0.50 | 4.0 |
| Targeted, then RL | −0.25 | 8.0 |
| Targeted, then RL | 0.00 | 7.0 |
| Targeted, then RL | 0.10 | 5.0 |

Source data · [replication_rows.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/replication_rows.csv) · [matched.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/matched.csv)

For random supervision, abstention orders all 15 pairs correctly. We use the authors' Table 4 where the correct rate rises by eight points, contrary to the monotone decline described in their text. Hiding replies cannot add correct answers. Proposition 1 gives an exact minimum of 8% exceptions over the six rows. A separate four-point rise in errors occurs later. Both violations can occupy the same exceptional slots.

**Table 3.** **Three sweeps require exceptions at the printed rates.** Ordered counts pairs correctly ranked by abstention. Min. gives the smallest incompatible fraction. The last column counts rows whose three rates cannot sum to 100 by rounding alone. The conservative outer bounds allow for rounding and inconsistent totals (Appendix C).

| Procedure | Data | Rows | Ordered | Min. (%) | Range (%) | Flags |
| --- | --- | --- | --- | --- | --- | --- |
| Granite, RL | MedMCQA | 4 | 6/6 | 0.0 | 0.00 | 2 |
| Qwen, RL | MedMCQA | 4 | 6/6 | 0.0 | 0.00 | 3 |
| Granite, random | MedMCQA | 6 | 15/15 | 8.0 | 7.85–8.15 | 0 |
| Granite, targeted | MedMCQA | 4 | 3/6 | 4.0 | 3.85–4.15 | 1 |
| Granite, targeted | MATH | 12 | 66/66 | 7.8 | 7.65–7.95 | 2 |

Source data · [replication.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/replication.csv)

Across Granite procedures on MedMCQA, higher reward predicts more abstention in 41 of 55 comparisons with different rewards and procedures. Thirteen pairs reverse and one ties. Within a procedure, 24 of 27 pairs agree. The same endpoints recur in many comparisons.

The authors report about 100 held-out examples. For scale, if two independent samples of 100 trials each shared 35% accuracy, their difference would have a standard deviation of 6.7 points, close to the observed eight. This is an illustration. The cross-policy covariance is unavailable. The five sweeps cannot establish that supervised training causes the observed reversals.

## 6. Could truncation explain a change between Opus releases?

Both tests rely on the same restriction. A filter may hide an answer, but it must preserve the labels of answers it shows. On a closed service, we can use this restriction without knowing any candidate rewards. Could the observed replies be reconciled with identical empirical distributions of function position before truncation? Each release may independently erase any suffix or hide an entire reply, even after inspecting its content.

We reanalyze [existing OpenBench measurements](https://github.com/BrandeisPatrick/openbench/tree/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/confirm) on 96 quantitative coding problems, with two instructions and two draws per instruction per release. Each request had a 512-token limit. We record the position of the first definition marker through its opening parenthesis. Once that marker is visible, extending the reply cannot move it. We let every unseen marker, even in a refusal or a normally completed reply, fall in any bin or never appear.

**Table 4.** **The early decline persists among visible definitions.** Counts on the matched panel, 384 replies per release. Bins refer to character positions in trimmed text. A marker need not be a complete function. Unknown includes every reply without a visible marker.

| Opus | 1–128 | 129–256 | 257–512 | After 512 | Unknown |
| --- | --- | --- | --- | --- | --- |
| 4.7 | 342 | 8 | 32 | 2 | 0 |
| 4.8 | 105 | 96 | 166 | 17 | 0 |
| 5 | 17 | 112 | 234 | 12 | 9 |
| 5.5 | 27 | 98 | 179 | 79 | 1 |

Source data · [positions.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/censoring/results/positions.csv)

**Proposition 2.** Let pⱼ,qⱼ be the fractions of all replies with a visible marker in bin j on each release. Include the absence of a marker as an additional possibility when allocating unknown mass. The smallest and largest total variation distances compatible with these observations are

The smallest distance is the positive part of the sum of the larger observed rates per bin minus one. The largest is one minus the sum of the smaller observed rates.

Total variation is the smallest fraction of outcomes that must differ under any pairing of two distributions. We compare distributions over the same mixture of prompts. A match after pooling could hide opposite changes on individual prompts.

The lower endpoint measures how much the combined requirements exceed one unit of probability. The upper endpoint removes the overlap already unavoidable. Both are attainable (Appendix D).

**Example.** For Opus 4.8 and 5 the larger counts in the four bins are 105, 112, 234 and 17. Together they require 468 slots, but a common distribution has only 384. All nine unknowns on Opus 5 were refusals with no visible text. Even assigning them favorably leaves a discrepancy of 84/384, or 21.9 points. The upper endpoint is 24.2. This range concerns the coarse empirical distribution. It does not pair draws across releases.

This calculation relaxes the first test in two ways. Either release can hide more answers, and it can hide them selectively without following a score threshold. The relaxation is useful because a release name supplies no natural ordering of cutoffs.

Truncation alone cannot reconcile the two empirical distributions. Independent samples from the same generator can differ even without truncation. To learn about that generator we need sampling assumptions, which we examine next.

## 7. The largest release shift differs across panels

In two panels of 96 problems each, the largest shift in marker position occurred between 4.7 and 4.8. On 48 other problems, the largest shift under standard wording was 4.8 to 5. With code first, it was 5 to 5.5, just 3 of 96. No allocation of missing markers changes these empirical rankings. The sets vary both problems and instructions, so neither change is isolated.

**Table 5.** **The largest change moves from one release pair to another.** Feasible total variation in percentage points at 512 tokens. Opposite moves each instruction across the facts on the matched problems. The last two columns use the same 48 problems. Thinking mode changed between 4.5 and 4.6.

| Opus change | Initial 96 | Matched 96 | Opposite 96 | Standard 48 | Code first 48 |
| --- | --- | --- | --- | --- | --- |
| 4.5 → 4.6 | 0.0 | n/a | n/a | n/a | n/a |
| 4.6 → 4.7 | 15.1–15.4 | n/a | n/a | n/a | n/a |
| 4.7 → 4.8 | 51.0–51.3 | 61.7 | 58.1–58.6 | 31.3 | 0.0 |
| 4.8 → 5 | 26.0–27.9 | 21.9–24.2 | 25.0–25.5 | 38.5–39.6 | 0.0 |
| 5 → 5.5 | 15.4–18.2 | 17.7–20.3 | 21.1–22.7 | 25.0–26.0 | 3.1 |

Source data · [positions.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/censoring/results/positions.csv)

**Change the request.** On the same 48 problems, the original design crossed two response limits with an added instruction. It read *“Start with the Python code itself. Put any explanation after the complete function.”* Tripling the cap alone left a large 4.8-to-5 difference. Asking for code first put both releases at the ceiling at both caps. All 96 replies per cell had an early marker. This measure can hide large differences in code quality.

**Figure 4.** **Asking for code first removes the measured 4.8-to-5 gap.** Capped lines show the feasible distance in percentage points (pp). A symbol marks coincident endpoints. The lower four conditions share 48 problems. Ranges account for missing markers only.

| Set and cap | Minimum (%) | Maximum (%) | Counts |
| --- | --- | --- | --- |
| Initial 96  /  512 | 26.04 | 27.86 | 100–107 of 384 |
| Matched 96  /  512 | 21.88 | 24.22 | 84–93 of 384 |
| Standard 48  /  512 | 38.54 | 39.58 | 37–38 of 96 |
| Standard 48  /  1,536 | 45.83 | 45.83 | 44–44 of 96 |
| Code first 48  /  512 | 0.00 | 0.00 | 0–0 of 96 |
| Code first 48  /  1,536 | 0.00 | 0.00 | 0–0 of 96 |

Source data · [positions.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/censoring/results/positions.csv)

**Sampling matters.** Comparing the two draws of 4.8 on the matched problems gives a minimum distance of 10.4 points within a single release. Under independent problem clusters, a simultaneous lower limit for 4.8 versus 5 is 7.3 points across the three matched comparisons. It falls to 3.4 across all 57 checks. We chose the measure after inspecting outputs, so actual coverage is unknown (Appendix D). Matching only identical prompts raises the minimum for 4.8 versus 5 from 84 to 195 of 384. It also amplifies sampling noise. Appendix E uses repeated draws to examine that tradeoff.

## 8. What should a model developer infer?

The tests can distinguish some observed changes from pure filtering. They cannot identify training as the cause. This distinction still leaves a useful decision for a model developer.

**Choose policies by the behavior that matters.** Suppose a wrong answer costs as much as a correct one earns. A natural choice is the model trained at cost 1. On MedMCQA validation, however, the cost-2 specialist scores higher. Does that choice transfer?

**Table 6.** **Validation selects the best available policy at each of four test costs.** Match uses the specialist trained at the test cost. Select chooses on MedMCQA. Always 0 uses the zero-cost model. Scores are MedQA utility per 100 attempts. Regret is the loss from matching relative to the best MedQA score.

| Test cost | Selected cost | Match | Select | Always 0 | Match regret |
| --- | --- | --- | --- | --- | --- |
| 0 | 0 | 52.50 | 52.50 | 52.50 | 0.00 |
| 1 | 2 | 10.04 | 11.86 | 5.00 | 1.82 |
| 2 | 2 | 4.78 | 4.78 | −42.50 | 0.00 |
| 5 | 5 | 0.81 | 0.81 | −185.00 | 0.00 |

Source data · [tuning.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/tuning.csv)

At cost 1, selection gains 1.82 utility points. The other three decisions coincide. This small example evaluates a choice among four available models on two related benchmarks. It offers no evidence about deploying a model in clinical practice.

**What would justify a training claim?** To infer a method, a test must also distinguish alternatives that favor the same behavior. The supplementary open-model studies illustrate the problem. A detector learned on adaptive teacher weighting recognized all 36 constructed comparisons with a matched reference. It also called every switch to two fixed substitutes adaptive. Even the same preference update can have different effects after changes to pretraining (Appendices F and G).

**Relation to earlier work.** Many rewards can rationalize a policy ([Skalse et al., 2023](https://proceedings.mlr.press/v202/skalse23a.html)). Language-model studies infer useful rewards from demonstrations ([Joselowitz et al., 2025](https://arxiv.org/abs/2410.12491v3)) and quantify uncertainty over objectives ([Bou et al., 2026](https://arxiv.org/abs/2510.06096v3)). [Mohamadi et al. (2026)](https://arxiv.org/abs/2511.11500v3), Appendix E.2 already show why a calibrated filter and direct training share an ideal decision boundary. Our question concerns the observed outputs of imperfect systems. We calculate how closely one fixed population can reproduce a family of measurements and give an example that survives published question-level checks.

**Scope.** We test decisions that hide or truncate an existing answer. A system that samples again, routes prompts to different models or revises a draft can change the distribution of returned answers in other ways. The exact bounds apply only to the stated observations and alternatives.

**Conclusion.** A behavioral test can rank rewards within a known experiment and still misidentify what changed. A useful next experiment holds the starting checkpoint and prompts fixed, crosses training reward with deployment cutoff and records matched candidate answers before and after filtering. An observer seeing only final answers could then be tested on unseen combinations, including unchanged training. Without controls of that kind, the Opus comparisons locate a change in behavior and leave its cause unresolved.

## References

- Alexander Torgovitsky (2019). [Partial identification by extending subdistributions](https://doi.org/10.3982/QE634)

- Bou et al. (2026). [The Alignment Auditor: A Bayesian Framework for Verifying and Refining LLM Objectives](https://arxiv.org/abs/2510.06096v3)

- Franc et al. (2023). [Optimal Strategies for Reject Option Classifiers](https://www.jmlr.org/papers/v24/21-0048.html)

- Gretton et al. (2012). [A Kernel Two-Sample Test](https://jmlr.org/papers/v13/gretton12a.html)

- Hua et al. (2026). [Multi-Teacher On-Policy Distillation via Gated Meta-Learning](https://arxiv.org/abs/2612.32062v1)

- Jha et al. (2026). [Rewarding Intellectual Humility Learning When Not To Answer In Large Language Models](https://arxiv.org/abs/2601.20126v1)

- Joselowitz et al. (2025). [Insights from the Inverse: Reconstructing LLM Training Goals Through Inverse Reinforcement Learning](https://arxiv.org/abs/2410.12491v3)

- Li et al. (2025). [Can One Domain Help Others? A Data-Centric Study on Multi-Domain Reasoning via Reinforcement Learning](https://arxiv.org/abs/2507.17512v1)

- Li et al. (2026). [Beyond Teacher Assignment: Domain-Normalized Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2609.35347v1)

- Lu et al. (2026). [Similar Models Learn Differently: Final-Window Pretraining Shapes Post-Training Beyond SFT](https://arxiv.org/abs/2607.25063v1)

- Mohamadi et al. (2026). [Honesty over Accuracy: Trustworthy Language Models through Reinforced Hesitation](https://arxiv.org/abs/2511.11500v3)

- Skalse et al. (2023). [Invariance in Policy Optimisation and Partial Identifiability in Reward Learning](https://proceedings.mlr.press/v202/skalse23a.html)

- Sun et al. (2026). [Distill What You Trust: Reliability-Aware Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2609.23697v4)

- Wang et al. (2026). [To Mix or To Merge: Toward Multi-Domain Reinforcement Learning for Large Language Models](https://arxiv.org/abs/2602.12566v4)

- Waudby-Smith and Ramdas (2022). [Estimating means of bounded random variables by betting](https://arxiv.org/abs/2010.09686v7)

- Wu et al. (2026). [Consolidating RLVR Capabilities Across Domains: A Deep Dive into Fusion Paradigms](https://arxiv.org/abs/2608.27409v2)

- Zhang et al. (2026). [Composable Soft-Prompt Distillation of RL Experts: Toward Continual Post-Training](https://arxiv.org/abs/2611.27376v2)

## A. Reward data and inversion

**Source and selection.** We used version 3 of [Mohamadi et al. (2026)](https://arxiv.org/abs/2511.11500v3). Table 4 reports MATH levels 4 and 5. All five specialists start at warm-up step 20. The authors select steps 110, 140, 140, 150 and 110 in cost order on that validation set. Table 6 thresholds a step-120 confidence model at λ/(1+λ). Table 10 reports four settings at step 150 on 4,183 MedMCQA validation questions and 1,273 MedQA test questions, with sixteen draws per question. These specialists share a step-30 warm-up. Their prompts explicitly state the cost. The planned fifth medical setting is available only in a different evaluation and is excluded.

**Table 7.** **Only the extreme training costs are unique and correct in the main panels.** Rates are per 100 attempts. Medical correct rates subtract rounded errors from rounded coverage. Intervals allow ties and universal abstention. Grid lists compatible costs. Regret is the utility shortfall per 100 attempts at the training cost.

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

Source data · [observations.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/observations.csv) · [intervals.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/intervals.csv) · [format_cost.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/format_cost.csv)

Intersect the inequalities (Wᵢ−Wⱼ)λ≤ Cᵢ−Cⱼ+δ, with regret tolerance δ equal to zero or one. Removing the outside option leaves the main exact grid decisions unchanged. The MATH cost-5 row is optimal between 5.686 and 7.645, an interval containing no candidate.

**Table 8.** **Matching one isolated operating point.** Counts of exact labels using the common grid. Ties and Stable refer to the all-rate classifier. Stable counts decisions unchanged throughout our rounding bounds. Logic uses estimates from the authors' utility grid.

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

Source data · [transfer_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/transfer_summary.csv)

For logic we fit each row of [Mohamadi et al. (2026)](https://arxiv.org/abs/2511.11500v3), Figure 1 by least squares in the evaluation cost, using the intercept and negative slope. Each fitted utility rounds to the reported precision. The same check on greedy MATH (their Table 5) misses two rows, so we omit that transfer.

## B. Sharpness and verification of the filter construction

**Construction for Proposition 1.** Set uᵢⱼ=min(h ≤ i) pₕⱼ and R=1−εₘᵢₙ. We construct nested visible masses xᵢⱼ with xᵢⱼ≤ uᵢⱼ and row totals sᵢ=min(R,Σⱼ  uᵢⱼ). Work backwards. At the last row fill any cells up to their capacities until their sum reaches sᵢ. In earlier rows first retain every later mass, then fill up to sᵢ. Both the capacities and the target total can only grow as we work backwards, so this always succeeds.

The common population hides R−sᵢ at setting i. By definition of εₘᵢₙ this is at most the observed hidden mass 1−Σⱼ  pᵢⱼ. Subtracting the constructed population therefore leaves nonnegative cells totaling εₘᵢₙ at every setting. Couple those residual rows arbitrarily. For each visible type, assign its successive drops scores strictly between successive cutoffs. Initially hidden and finally retained slots take the two extremes. With integer counts every fill can be integral. This is a finite instance of extending partial observations to a joint distribution ([Alexander Torgovitsky, 2019](https://doi.org/10.3982/QE634)). The code compares the formula to exhaustive histories for two or three returned types in small populations.

**Measurement precision.** For the medical panels Table 7 subtracts rounded wrong rates from rounded coverage to obtain C. This can differ by 0.01 point from rounding the synthetic correct rate directly, as at MedMCQA costs 0 and 2. Otherwise use C,W as printed. Define abstention as the residual. Some rows sum to 99.99% at their printed precision. The two middle cutoffs on the confidence model each give 13.3% by residual, while the directly printed values in Figure 1 differ by 0.1 point. Using the latter gives ten correct orders. We intersect the probability simplex with each display interval, extending half a last digit on either side. For each cost, the smallest and largest possible utility occur at vertices. Comparing the best possible target with the worst alternatives and conversely bounds regret. This retains all six unique correct labels across the three specialist panels. These calculations address rounding only.

**Known filter control.** The confidence model in Figure 1 also needs zero exceptions. A [finite example](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/finite.csv) fits the rounding cells. Across all continuous values in those cells, only costs 2 and 5 permit an increase. At 2 the true correct and wrong rates must reach at least 80.90 and 5.80 points, since printed abstention is 13.2%. At 5 the respective upper limits are 80.95 and 5.85. Total coverage cannot increase, so at most one type can rise, by at most 0.05 point. The authors give sixteen draws per question without specifying whether the same draws were reused across cutoffs.

**Question constraints.** For each panel let a cohort contain n questions that first reach eight hidden slots at setting k. At most 7n slots can have disappeared before k and at most 8n remain visible at k. Distribute these early and late slots separately in round-robin order. Each question receives at most seven early and eight late slots. Fill the remaining positions with slots that disappear at k. In the last cohort, which never qualifies, hide at most seven per question over the entire sequence.

We used a small integer feasibility program to assign counts by cohort, grade and number of settings survived. At each setting we require a feasible integer pair of correct and wrong counts, including the displayed accuracy among answered attempts. On each cumulative qualifying set, the initial correct and wrong totals must lie strictly inside their respective rounding cells. A separate verifier reconstructs the individual questions and recomputes all summaries without an optimizer.

**Adding the format flag.** In the MATH example, mark two continuously wrong slots as format errors at every setting. Mark another 41, 41 and 560 as format errors until they disappear at costs 5, 2 and 1 respectively. This gives 644, 84, 43, 2 and 2 errors. Mark thirteen other continuously wrong slots as malformed only at 10. The final count rises to 15 while all coarse measurements remain unchanged. No assumption about independence enters this finite construction.

We treat the sixteen slots as common across thresholds only to exhibit a possible joint arrangement. The authors evaluated different policies. Their published rates supply no covariance across policies. In particular the reversal in format errors is not a paired significance test.

## C. Calibration error and a worked example of the filter test

For confidence S and correctness indicator Y, measure calibration error by the mean of |Pr(Y=1 | S)−S|. Decide ties independently of the grade given the score.

**Block calculation.** Group slots by when they first disappear. If group b has mass m(b), correct fraction a(b) and allowable score interval J(b), its contribution to absolute calibration error is at least m(b) times the distance from a(b) to J(b), by convexity. Use adjacent cutoffs as endpoints and one as the final upper limit. Give initially hidden answers grade and score zero. For each other block approach the nearest point from inside its interval. The sum is therefore sharp as an infimum.

**Table 9.** **Small mean calibration errors can hide a large local discrepancy.** All entries are in percentage points. Mean and Worst group are infima at the specified cutoffs. Rounding gives a display envelope for the mean, rounded to three decimals. Free cuts fits an ordered score with unknown cutoff locations. Finite mean uses the constructed populations.

| Panel | Mean | Rounding | Worst group | Free cuts | Finite mean |
| --- | --- | --- | --- | --- | --- |
| MATH | 0.477 | 0.472–0.482 | 23.48 | 0.148 | 0.477 |
| MedMCQA | 0.350 | 0.335–0.365 | 1.07 | 0.000 | 0.362 |
| MedQA | 0.910 | 0.895–0.925 | 1.84 | 0.000 | 0.913 |

Source data · [calibration.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/calibration.csv)

For adjacent costs l<h, let c,w be the losses of correct and wrong mass. Keeping the block at l requires c≥ lw, and rejecting at h requires c≤ hw. These are exactly the comparisons between adjacent policies. Compare the final block with universal abstention. A nested panel therefore admits perfect calibration exactly when every row maximizes utility at its own cost. Adjacent blocks tied at a boundary have equal correct fractions and permit randomized retention.

For the rounding envelope we bound the larger of zero, (lw−c)/(1+l) and (c−hw)/(1+h) for each block over adjacent display cells. Omit the last expression for the retained group. For unknown cutoffs, minimize weighted absolute deviation from a nondecreasing sequence of block accuracies. We solve the finite problem over observed accuracies, since a weighted median minimizes absolute deviation on a constant segment. Small strictly ordered perturbations give the infimum.

**Table 10.** **The largest combined excess is eight points.** Granite on MedMCQA with random supervised examples before RL ([Jha et al., 2026](https://arxiv.org/abs/2601.20126v1), Table 4). Each excess subtracts the smallest rate so far for that outcome. The six increasing abstention rates give 15 correctly ordered pairs.

| Abstention reward | −0.50 | −0.40 | −0.25 | −0.20 | −0.10 | 0.00 |
| --- | --- | --- | --- | --- | --- | --- |
| Correct | 39.0 | 31.0 | 39.0 | 28.0 | 20.0 | 13.0 |
| Wrong | 58.0 | 56.0 | 40.0 | 34.0 | 38.0 | 14.0 |
| Abstain | 3.0 | 13.0 | 21.0 | 38.0 | 42.0 | 73.0 |
| Correct above minimum | 0 | 0 | 8 | 0 | 0 | 0 |
| Wrong above minimum | 0 | 0 | 0 | 0 | 4 | 0 |
| Sum of excesses | 0 | 0 | 8 | 0 | 4 | 0 |

Source data · [replication_rows.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/replication_rows.csv) · [replication.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty/results/replication.csv)

**Second study.** For [Jha et al. (2026)](https://arxiv.org/abs/2601.20126v1), subtracting r and dividing by 1−r gives λ=(1+r)/(1−r) for the accuracy component. Only cost 1 overlaps the first grid. Eight of 30 rows miss 100% by more than rounding permits. At r=−0.70 their Table 6 prints 28.0% correct, 58.0% wrong and 18.0% abstention, totaling 104.0%. Use printed abstention for ranks and the 14.0% residual for filtering. For shortfalls, subtract 0.05 point per rate, floor at zero and allocate remaining mass arbitrarily. For the excess, add 0.05 per rate and remove excess mass arbitrarily. Comparing lower rates with earlier upper rates and conversely bounds the deficits. No sampling variation enters this calculation.

## D. Marker observations, sharpness and sampling

**Data.** We reuse 7,104 numerical coding records from three earlier OpenBench experiments. The [initial 96](https://github.com/BrandeisPatrick/openbench/tree/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/shift) include 384 replies per release across six releases, plus 96 per release with thinking disabled on 24 problems for 4.8 and 5. On the [matched 96](https://github.com/BrandeisPatrick/openbench/tree/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/confirm), four releases each contribute 384 replies at the assigned placement and 384 at the opposite placement. The [other 48](https://github.com/BrandeisPatrick/openbench/tree/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/delivery) contribute 96 per release at each of four settings. The main settings use low effort, adaptive thinking except on 4.5, and a single user request. No additional inference was performed.

The existing [marker rule](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/delivery/parse.py) searches the trimmed string for a Python definition keyword, a name and the opening parenthesis, allowing an asynchronous declaration. It need not be executable. No interior character of the pattern can be an opening parenthesis, so extending a reply cannot create an earlier match ending after the one already visible. We use all missing markers and refusals as unknowns. We discard the lengths of unfinished prefixes, which could further constrain completions.

**Proof of Proposition 2.** For any completed probability vectors, total variation is the sum of coordinatewise maxima minus one, or one minus the sum of minima. These identities give the two bounds. If the observed maxima sum to at most one, fill both vectors to those maxima and put the remainder on no marker. Otherwise, increase each vector toward those maxima until its total is one, leaving all maxima unchanged. To maximize distance, put missing masses on different coordinates where each vector is already at least as large as the other. The additional no-marker coordinate, initially zero on both sides, resolves one-sided dominance. No minimum increases.

**Table 11.** **Missing observations and sampling variation answer different questions.** Count is out of 384 per release. Position and Plus fence give possible empirical distances in points, the latter also distinguishing openings with a Markdown fence. The last two columns give nominal simultaneous 95% lower limits for position across each family of contrasts.

| Opus change | Count | Position | Plus fence | 3 contrasts | 57 contrasts |
| --- | --- | --- | --- | --- | --- |
| 4.7 → 4.8 | 237 | 61.7 | 69.3 | 44.0 | 38.9 |
| 4.8 → 5 | 84–93 | 21.9–24.2 | 21.9–24.2 | 7.3 | 3.4 |
| 5 → 5.5 | 68–78 | 17.7–20.3 | 17.7–20.3 | 3.0 | 0.0 |

Source data · [positions.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/censoring/results/positions.csv) · [events.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/censoring/results/events.csv) · [fence.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/censoring/results/fence.csv)

**Conditional sensitivity.** For each of the 14 nonempty, proper subsets of the four bins, let Xᵢ be the visible fraction inside the subset on release A plus the visible fraction outside it on B minus one, averaged over the replies for problem i. Averaged across problems, its expectation cannot exceed the pooled latent distance. For candidate bound b≥0, average the product below over t=0.1,0.2,…,0.9.

For each t, multiply the factors 1 + t(Xᵢ − b)/(1 + b) across problems.

With independent problems and average expected contrast at most b, each product has expectation at most one by independence and the arithmetic–geometric mean inequality. Invert the decreasing mixture at 14K/0.05 for K contrasts by Markov's inequality and a union bound ([Waudby-Smith and Ramdas, 2022](https://arxiv.org/abs/2010.09686v7)). Problems can have different means. The simultaneous 95% guarantee assumes a fixed analysis and independent problems. Shared prompts or batches may induce dependence, and the marker was chosen after inspection. We report nominal limits only. The 57 comparisons cover 23 release contrasts, 14 comparisons of draws, four on the 24-problem subset, and 16 changes in prompt or budget.

## E. What changes when the prompt must match?

The calculation in Section 6 could pair an early marker on a math problem with an early marker on an unrelated problem. To prevent this, we repeat Proposition 2 within each of the 192 prompts and sum the counts. Each prompt specifies the problem, instruction and placement. This is a post hoc check on the same data.

**Table 12.** **Matching by prompt raises the minimum disagreement, even within a release.** Pooled and Within show the range of minimum mismatch counts over completions, out of 384 replies per arm. Repeat compares the two draws of the earlier release on 192 prompts. Score is the agreement contrast below, multiplied by 100. The last two columns give nominal simultaneous 95% lower limits in points for average within-prompt total variation.

| Opus change | Pooled /384 | Within /384 | Repeat /192 | Score ×100 | 3 tests | 15 tests |
| --- | --- | --- | --- | --- | --- | --- |
| 4.7 → 4.8 | 237 | 253 | 16 | 44.0 | 33.3 | 31.4 |
| 4.8 → 5 | 84–93 | 195–204 | 72 | 22.3–24.9 | 13.3 | 11.8 |
| 5 → 5.5 | 68–78 | 194–204 | 46–54 | 22.7–25.4 | 12.9 | 11.3 |

Source data · [within.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/censoring/results/within.csv) · [agreement.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/censoring/results/agreement.csv)

For 4.8 and 5 the minimum rises from 84 to 195. But two draws of 4.8 alone disagree on 72 of 192 prompts. With so few draws, empirical histograms can differ substantially by chance. The two counts use different denominators, so their difference cannot measure the effect of the release.

**Use repeats to measure agreement.** For one prompt, let A₁,A₂ and B₁,B₂ be independent draws of the full position bin from the respective release distributions p and q. Include the no-marker category. With I the indicator function, average agreement within releases and subtract agreement between releases.

S is half the sum of the two within-release match indicators minus one quarter of the sum of the four between-release match indicators.

This is half an unbiased squared maximum mean discrepancy statistic with the equality kernel ([Gretton et al., 2012](https://jmlr.org/papers/v13/gretton12a.html)). Under independent draws, expected within-release agreement equals the average sum of squared probabilities. Expected cross-release agreement is their inner product. Hence

The expected score is half the sum of squared differences in bin probabilities. It cannot exceed the total variation on that prompt.

The expectation vanishes for equal distributions. The realized score can be negative. For missing markers, exhaust every joint assignment of the four outcomes on that prompt and keep the smallest and largest scores. The minimum cannot exceed the score for the unobserved completion. Averaging these minima across prompts therefore gives a statistic whose expectation is at most the average within-prompt total variation.

**Sensitivity.** Average the two prompt minima per problem. Their range is [−0.5,1], so we use the product in Appendix D with denominator 0.5+b. With one score per contrast the inversion threshold is K/0.05. We use the three matched transitions and separately all fifteen eligible two-draw comparisons. The latter include eleven release changes across three placements or panels and four comparisons in the thinking subset. These calculations require independent draws within prompts as well as independent problems. The data do not establish either assumption. The target here is the average distance across prompts. A positive limit conditional on these assumptions still leaves the training method unresolved.

## F. Supplementary tests of training domains

Can accuracy gains identify what was emphasized when the learning method changes? We tested this question in a separate set of open models with documented post-training.

**Data.** We used the public [evaluation records](https://github.com/LiXin97/DN-MOPD/tree/7a973203a765f6d54ec6e5457debd5015f90b667/reproduce) of [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1). At each of 2B, 4B and 9B, three Qwen3.5 specialists learned by reinforcement on math, coding or instruction following. Each then supplied feedback to an 80-update student trained by on-policy distillation on a common mixture of prompts at that size. The nine students are the targets. For each held-out size we use experts from the other two. We do not impose known class counts on the predictions.

Average per-question correctness over draws, then average within a suite and equally over the two suites for each domain. Math uses AIME 2025 and 2026 (30 questions each, 64 draws). Code uses LiveCodeBench v5 and v6 (167 and 175 questions, six draws). Instructions use IFEval and IFBench (541 and 300 questions, sixteen draws). We repeat at output limits of 16,384 and 8,192 tokens.

**Table 13.** **The clearest signal comes from the specialties themselves.** The first three rows predict the teacher of one student. The next two order student pairs. The last row counts false acceptance of mixed models as single-source. Ranges are the central 95% of 2,000 paired question resamples, conditional on these checkpoints.

| Decision | 16K | Range | 8K | Range |
| --- | --- | --- | --- | --- |
| Raw accuracies | 3/9 | 3–4 | 4/9 | 3–5 |
| Largest gain | 7/9 | 6–9 | 8/9 | 7–9 |
| Closest gain profile | 8/9 | 6–8 | 9/9 | 8–9 |
| Order from other tasks | 3/9 | 2–7 | 6/9 | 3–7 |
| Order from the two named tasks | 9/9 | 7–9 | 8/9 | 6–9 |
| Mixed cases accepted as single | 14/18 | 6–18 | 17/18 | 5–18 |

Source data · [isolated_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/objectives/results/isolated_summary.csv) · [paired_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/objectives/results/paired_summary.csv) · [abstention_summary.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/objectives/results/abstention_summary.csv)

**Prediction.** Average the experts' three-dimensional profiles by specialty over the two calibration sizes. Assign the closest profile by Euclidean distance. Subtracting the matched initial model from each profile improves the score. The largest gain alone is competitive. On six single-teacher students in two prompt mixtures of [Sun et al. (2026)](https://arxiv.org/abs/2609.23697v4), both rules recover every label using the Qwen experts for calibration.

**Do unrelated tasks carry the signal?** For each domain pair contrast expert accuracies question by question. Multiply by the corresponding student contrast after subtracting each contrast's suite mean. Average the products as above. Positive means the true order wins over its reversal. At 16K, when both candidate domains are removed, 1,809 of 2,000 permutations of question identity on the student side equal or exceed the three correct orders. This is a diagnostic for question alignment. Questions need not be exchangeable.

Finally, require a gap between the two largest gains at least as large as the smallest gap among calibration experts. At 16K this accepts eight single-teacher students, seven correctly labeled. It also accepts fourteen of eighteen mixed controls, including students and weight merges. The single-teacher task does not justify assuming that an unknown model has one teacher.

**What if the number of domains is unknown?** On all seven nonempty combinations of math, code and puzzles reported by [Li et al. (2025)](https://arxiv.org/abs/2507.17512v1), Table 12, score each candidate set by the sum of its domain gains divided by the square root of its size. Maximizing this score identifies two sets. Comparing just the nine pairs that add one subject to a nonempty set, the largest gain names the addition in every case. Even the strictest gain cutoff preserving all nine calls falsely flags 14 of 24 ordered changes of dataset within a domain. The [complete analysis](https://github.com/BrandeisPatrick/openbench/tree/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/objectives) reports four of four mixtures after fitting scales to the same grid, but only five of ten additional single-domain cases.

Related controls change specialists and model families ([Wu et al., 2026](https://arxiv.org/abs/2608.27409v2), [Wang et al., 2026](https://arxiv.org/abs/2602.12566v4), [Hua et al., 2026](https://arxiv.org/abs/2612.32062v1)). Restoring a learned prompt on a fixed backbone ([Zhang et al., 2026](https://arxiv.org/abs/2611.27376v2)) produces the largest gain in the restored domain in three of four comparisons in the original order and two of four in the reverse order. A domain gain alone does not locate the intervention in the weights.

## G. Supplementary tests of weighting and pretraining

**Known intervention.** In [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1), Appendix C.6 the math multiplier can be 1 or 2 and the instruction multiplier 0.25 or 1, with the code multiplier fixed. At both 2B and 4B we compare the four edges of that square, oriented toward an increase. On the other size, estimate the mean change in accuracy across the three domains for each increase. At 16K the nearest vector identifies all eight changes. So does predicting math when math improves and instruction otherwise. The largest positive gain gives five of eight.

Allow either sign by adding the negatives of the two mean vectors. Adding a zero vector for no change yields six of eight correct, with eight false changes on 24 directed seed pairs. These use the two sizes and three seeds under each of two rules, with each unordered pair counted both ways. Adding sums and differences for simultaneous changes identifies two of four diagonal moves. These comparisons are exploratory and share training runs.

**Rule versus emphasis.** A separate comparison uses unit and adaptive weighting. Both choose teachers by prompt domain. At each update the adaptive rule divides the pooled standard deviation of token feedback by the per-domain standard deviation and clips the resulting multiplier to [0.25,4]. The authors already show that fixed multipliers can yield similar gains. We ask how often a switch between the two main rules can be recognized when size also changes.

**Table 14.** **A matched reference changes the diagnosis.** Counts at 16K on 36 comparisons of 18 checkpoints. Same gives correct no-switch calls. Direction requires the right switch direction. The last row changes weighting in the reference itself. Ranges resample questions.

| Correction | Same / 18 | Direction / 18 | Total / 36 | Range |
| --- | --- | --- | --- | --- |
| No reference | 0 | 9 | 9 | 9–12 |
| Initial checkpoints | 12 | 14 | 26 | 18–31 |
| Same early imitation | 18 | 18 | 36 | 29–36 |
| Unit to adaptive reference | 1 | 9 | 10 | 9–14 |

Source data · [centering.csv](https://github.com/BrandeisPatrick/openbench/blob/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/identify/results/centering.csv)

For each pair of sizes, cross the two rules at each of three matched training seeds. At the third size, estimate the adaptive-minus-unit difference over six accuracies and separately six log mean response lengths. Subtract a reference change from the observed change. Project each corrected vector onto its calibration difference, dividing by that difference's squared norm. Average the coefficients and round to the nearest of −1,0,1. A reference pair trained with the same early teacher imitation at both sizes gives 36/36. With that reference, length on AIME 2026 alone ties the full score. Replacing the adaptive run with either constant multipliers or frozen initial multipliers triggers all six switch calls per replacement. Both would be mistaken attributions of adaptation. Fitting directly to distinguish fixed from adaptive on seed 42 gives at most 7/12 and 6/12 with this score, even allowing the best shift in hindsight. Always calling no switch gives 6/12.

**Why the starting model matters.** In the Pythia comparison of [Lu et al. (2026)](https://arxiv.org/abs/2607.25063v1), Tables 11 and 13, the same preference training lowers overall refusal by 25.3 points after a web continuation but 10.5 after a safety continuation. The branches differ in the last 500 million pretraining tokens. The comparison averages three seeds. A release number alone does not supply that control.

**Reproduction.** The [analysis archive](https://github.com/BrandeisPatrick/openbench/tree/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments) contains the design sequence, data and verification code. The [earlier edition](https://github.com/BrandeisPatrick/manuscripts/blob/e121a61e3bbb2a7dacbb4088f314c2272fe3c015/post-training/paper.pdf) details the weighting analysis. All results here reuse published summaries or existing OpenBench measurements.
