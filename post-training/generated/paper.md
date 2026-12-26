# Can Model Replies Identify a Post-Training Method?

OpenBench · Working paper · December 2026 · [PDF](../paper.pdf) · [Data and code](https://github.com/BrandeisPatrick/openbench/tree/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/cutoffs) · [Grading experiments](https://github.com/BrandeisPatrick/openbench/tree/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/graders) · [Probe](https://github.com/BrandeisPatrick/openbench/tree/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe)

## Abstract

Which competing explanations can a model's replies rule out? We first use the opening 128 characters of replies to distinguish distilled students from weight merges. On seven targets and 13 controls, the original rule made two correct calls, two wrong target assignments, seven false alarms and nine abstentions. A cutoff fitted after seeing the labels got six targets right. Even with abstention, keeping six correct calls on that ranking mislabeled all 13 controls. We then study a narrower decision. Under a multiplicative model of probability changes, an odds ratio distinguishes rescuing failures from adding a bonus only on passes. We simulated answer selection on 191 known pools of DeepSeek R1 replies. A test assuming two candidates falsely identified rescue in 891 of 1,024 trials when a service added the two grades and chose among three candidates. Allowing three candidates for addition cut these errors to 11 but left 952 trials ambiguous. Correct rescue calls fell from 973 to 266 in a separate 1,024 trials. With the expanded list, a conditional likelihood test gave 618 correct rescue calls but only 22 for three-candidate addition, down from 57. Selection alone created these signals. No matched training runs validate the grading probe. The Claude Opus training histories remain unknown.

## 1. What would count as evidence of distillation?

A score that rises after distillation might seem to reveal how a model was trained. On our test panel, all four students trained with specialist feedback on their own replies scored above their starting models. So did all three models formed by merging specialist weights (Table 5).

**Figure 1.** **A cutoff must include four controls before it can classify one target correctly.** Each point is a checkpoint, ranked by its mean score over 1,152 replies. Shading shows how far a cutoff would have to reach from either end, to the merge at rank 6 or the student at rank 16. The lower tail also includes a misclassified student. Spacing shows rank only.

| Rank | Checkpoint | Class | Solve | Code | Rewrite | Mean |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | SmolLM3 parent | control | −4.488 | −5.680 | +6.269 | −1.29981 |
| 2 | SmolLM3 student | student | −3.623 | −4.735 | +7.123 | −0.41188 |
| 3 | M3OPD mixed RL | control | +9.239 | −12.038 | +3.808 | +0.33637 |
| 4 | Tülu DPO | control | −5.198 | −0.360 | +7.468 | +0.63675 |
| 5 | Tülu final RL | control | −3.618 | −3.825 | +9.676 | +0.74459 |
| 6 | SmolLM3 merge | merge | −3.704 | −1.088 | +7.441 | +0.88282 |
| 7 | Wu 8B parent | control | −3.817 | −3.811 | +10.449 | +0.94051 |
| 8 | Wu 4B parent | control | −3.653 | −2.048 | +10.577 | +1.62552 |
| 9 | Wu 8B merge | merge | −4.452 | −3.517 | +13.586 | +1.87255 |
| 10 | M3OPD parent | control | +6.796 | −4.226 | +3.093 | +1.88793 |
| 11 | Wu 4B merge | merge | −3.851 | −1.840 | +11.457 | +1.92213 |
| 12 | M3OPD student | student | +9.318 | −5.524 | +2.784 | +2.19256 |
| 13 | Tülu SFT | control | +2.884 | −8.948 | +12.642 | +2.19261 |
| 14 | Wu 8B mixed RL | control | −3.880 | −2.935 | +13.524 | +2.23621 |
| 15 | Wu 4B student | student | −3.756 | −2.190 | +12.692 | +2.24871 |
| 16 | Wu 8B student | student | −4.090 | −3.409 | +14.286 | +2.26226 |
| 17 | Wu 4B mixed RL | control | −3.348 | −1.535 | +13.607 | +2.90798 |
| 18 | Olmo SFT | control | +2.377 | −4.550 | +11.583 | +3.13696 |
| 19 | Olmo DPO | control | +3.354 | −2.660 | +9.748 | +3.48069 |
| 20 | Olmo final RL | control | +3.954 | −3.243 | +10.334 | +3.68175 |

Source data · [scores.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/cutoffs/results/scores.csv)

The seven targets came from three projects. The controls included starting models and checkpoints that underwent other interventions. A false alarm assigns one of our two methods to a control.

A diagnostic is only as useful as the alternatives it can exclude. We first ask which methods the score can distinguish on documented checkpoints. We then design a probe to detect when a second grade affects a decision. We ask what happens if a service can also choose how many replies to consider.

## 2. Learning a score on one study and testing it on others

**What we try to identify.** A *student* learns from several teachers by generating responses and receiving token-level feedback from a specialist. A *merge* combines the specialists' weights. We ask which of these operations produced the checkpoint at the step under study. A control may have undergone earlier distillation. This question differs from recognizing a text's source ([Modarres et al., 2026](https://arxiv.org/abs/2610.28434v1)) or identifying a candidate teacher ([Wadhwa et al., 2025](https://arxiv.org/abs/2502.06659v3), [Rawat et al., 2026](https://arxiv.org/abs/2607.09692v1), [Jang et al., 2026](https://arxiv.org/abs/2609.32749v1)). We withhold specialist replies.

**Source checkpoints.** We used the Qwen3.5 models of [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1). At each size (2B, 4B and 9B parameters), three specialists share a parent and cover mathematics, code and instruction following. We built two merges by adding either one third or all of the sum of the specialist weight changes to the parent ([Ilharco et al., 2023](https://arxiv.org/abs/2212.04089v3)). The Unit student gives all domains weight one. The Adaptive student adjusts the domain weights using the dispersion of teacher feedback. We used both at 80 updates.

**A black-box measurement.** For each of 96 quantitative problems we asked each model to solve it, write a Python function or rewrite it as an exercise. Each task had two wordings. We used two replies per message. The sole input to a prediction is the first 128 normalized characters of a reply. No teacher text, hidden state, likelihood or answer key enters the classifier.

We fit 18 kernel ridge classifiers, one per size, task and wording. Each fit uses 768 replies and predicts four scores, one per source method. For each new response we average the outputs of the three size-specific fits on the corresponding task and wording. The *distillation score* is the sum of the two student scores minus the sum of the two merge scores. These are real numbers with no probability interpretation. Appendix A gives the kernel and aggregation details.

**Test checkpoints.** We applied the same 18 fits to 20 checkpoints from five other projects. Four students and three merges are the targets. The other 13 are four parents, three models trained with mixed-domain reinforcement learning (RL), and six checkpoints from standard post-training pipelines.

At 4B and 8B, [Wu et al. (2026)](https://arxiv.org/abs/2608.27409v2) supply a parent, student, merge and mixed RL model. The SmolLM3 3B collection of [Gao et al. (2026)](https://arxiv.org/abs/2608.19098v1) supplies a parent and a student. We constructed a merge from its specialists. The M3OPD 9B multimodal project of [Trung et al. (2026)](https://arxiv.org/abs/2611.23034v2) supplies a parent, a student before further RL and a mixed RL model. We queried it with text alone. Tülu 3 and Olmo 3 each supply a supervised checkpoint, a checkpoint after direct preference optimization (DPO) and a final RL model ([Lambert et al., 2025](https://arxiv.org/abs/2411.15124v5), [Team Olmo, 2026](https://arxiv.org/abs/2512.13961v2)).

**Test problems.** We used 48 other problems, twelve per topic. We call this panel Prior because we had collected it for an earlier experiment. Each model contributes four draws for each of six messages per problem, or 1,152 replies. The checkpoint score averages these replies equally. All 23,040 replies count, including refusals and truncated outputs. Wording indices match analogous requests across studies. The instruction text, placement and problems can all differ.

**Why test the controls?** A mixed RL model can learn the same skills as a student. A parent can share its vocabulary. A merge inherits specialist behavior directly. All can change the score.

**Original decisions.** The [original rule](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/paths/prediction.md) required a problem-bootstrap interval entirely above or below zero. On these 20 checkpoints it made two correct calls, two wrong target assignments, seven false alarms and nine abstentions. Increasing the number of resamples from 20,000 to one million changed one abstention to a correct call. For the M3OPD student the lower endpoint moved from −0.000208 to +0.000402. The [refinement](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/paths/results/tails.csv) left the seven false alarms and the ranking unchanged. We analyzed cutoffs after seeing the labels.

## 3. Can different cutoffs or task weights rescue the score?

The original ranking weights all six task and wording combinations equally. Call a checkpoint a merge below a lower cutoff and a student above an upper cutoff. Abstain in between. A *false alarm* is any call on one of the 13 controls. A *wrong label* assigns a student to the merge class or conversely.

**All cutoffs.** The 20 distinct scores have 21 possible cut positions. Allowing both cuts at the same position gives 231 rules. Every student lies below at least four controls and every merge lies above at least four controls (Figure 1). Calling just the top five attains this minimum. At the other end the first student precedes all merges. Any correct merge call would therefore also mislabel that student.

**Table 1.** **Few correct calls are possible at low false-alarm cost.** Entries are the minimum number of controls called, out of 13, for at least the indicated number of correct targets out of seven. Wrong labels are allowed. A dash means that no pair of cutoffs achieves the count. Reversing the ranking gives the student label to low scores.

| At least this many correct | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Original direction | 4 | 4 | 6 | 10 | 11 | 13 | — |
| Reversed direction | 1 | 7 | 8 | 9 | — | — | — |

Source data · [frontier.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/cutoffs/results/frontier.csv)

**All task weights.** We next let the auditor choose any nonnegative weights summing to one on solving, coding and rewriting. Each task averages both wordings equally. The weights must be common to all models. Even with these choices, at most one target can be correctly identified without labeling a control.

**Table 2.** **Six comparisons suffice to prove the bound.** Subtract the lower scorer from the higher one on each task and multiply by 100. The last comparison uses the average of the Wu 8B and M3OPD 9B students. The proof uses unrounded scores.

| Higher scorer | Lower scorer | Solve | Code | Rewrite |
| --- | --- | --- | --- | --- |
| Wu 4B merge | SmolLM3 parent | 0.637 | 3.840 | 5.188 |
| Wu 8B merge | SmolLM3 parent | 0.036 | 2.164 | 7.318 |
| SmolLM3 merge | SmolLM3 parent | 0.784 | 4.592 | 1.172 |
| Wu 4B mixed RL | Wu 4B student | 0.408 | 0.655 | 0.915 |
| Olmo DPO | SmolLM3 student | 6.977 | 2.075 | 2.625 |
| Olmo final RL | Mean of 8B and 9B students | 1.340 | 1.223 | 1.800 |

Source data · [dominance.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/cutoffs/results/dominance.csv)

**Proof.** All entries in Table 2 are positive. Every allowed weighted average preserves each inequality. The SmolLM3 parent therefore scores below all three merges. Any correct merge call also labels that parent. The next two rows exclude the Wu 4B and SmolLM3 students in the same way. Finally, the last control exceeds the average of the two remaining students. It must exceed at least one of them. Calling both would label the control.

The bound is sharp. The Wu 8B student has the highest rewriting score. Calling just that model makes one correct decision without errors. Allowing negative weights raises the exact maximum to two (Appendix B). Both examples use the labels.

After each single-problem deletion, the maximum number of error-free calls with nonnegative task weights remained one. In 6,340 of 20,000 whole-problem resamples it rose to two or more. Using the second wording alone, which also changes instruction placement, allowed one error-free call at equal weights.

## 4. What changes when we know the candidate methods?

Keep the original scores in Figure 1 but suppose the auditor can exclude the controls in advance. Splitting between ranks 11 and 12 correctly labels all three merges and three of four students. Only the SmolLM3 student is wrong. That same cutoff labels every control. Using zero as the cutoff gives just three correct targets. Of the 35 ways to place three merges among seven ordered positions, seven permit at least six correct labels with a hindsight split. This count gives scale to the result. Shared lineages preclude treating it as a randomization test.

**Does the score transfer even across sizes?** On Prior we withheld each Qwen3.5 size, averaged predictions from the other two and used zero as the cutoff. We labeled every 2B and 4B checkpoint a merge and every 9B checkpoint a student, getting two of four right at each size.

**Which model received which training stage?** In Tülu 3 and Olmo 3 we know that each family contains one supervised checkpoint, one DPO checkpoint and one final RL checkpoint. We trained on each family and matched the other, using each label once. Two new formats offer two numbers and an insufficient-information option. Short requires just a letter. With work allows a brief explanation before the letter.

**Table 3.** **Both classifiers recovered both complete assignments on Prior.** The next two formats gave one complete match in eight attempts. Scores count correctly matched models. Stability is the fraction of 20,000 resamples in which the true assignment uniquely wins. Panels reuse checkpoints and prompt families.

| Format | Rule | To Tülu | To Olmo | Tülu stability | Olmo stability |
| --- | --- | --- | --- | --- | --- |
| Prior | Ridge | 3/3 | 3/3 | 100.0% | 100.0% |
| Prior | Lexical | 3/3 | 3/3 | 88.3% | 53.0% |
| Short | Ridge | 1/3 | 1/3 | 10.1% | 0.9% |
| Short | Lexical | 1/3 | 0/3 | 24.5% | 0.0% |
| With work | Ridge | 0/3 | 1/3 | 18.4% | 0.0% |
| With work | Lexical | 3/3 | 1/3 | 100.0% | 0.0% |

Source data · [assignment.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/paths/results/assignment.csv)

On Prior, ordering by mean reply length suffices. From shortest to longest, both families follow the order supervised, RL, DPO. This ordering survives just one of four family and format combinations on Short and With work. These tests also change the questions, output limits and fitting procedure. The lexical features cannot distinguish single-letter choices (Appendix C).

**Which way were specialists combined?** Predicting the four specific methods of Section 2 across Qwen sizes with disjoint training and test problems gave 26.0% per reply against 25% chance. Averaging scores gave three of twelve correct checkpoint labels. Subtracting each label's mean score across the four anonymous checkpoints gave seven correct. Requiring one of each label gave eight, with all four errors at 2B.

**Which student received adaptive weights?** On published grades ([Li et al., 2026](https://arxiv.org/abs/2609.35347v1)), a rule given one Unit and one Adaptive student matched nine of nine pairs at a new size. Average accuracy differences alone gave the same matches. When we substituted a fixed weighting scheme for Adaptive, the same matching rule called that substitute Adaptive in six of six comparisons. The result depends on knowing in advance that one candidate used adaptive weights. Appendix C details the reference models, training seeds and prompt checks.

## 5. Can the coding score give stable labels on Claude Opus?

We cannot check a proposed Opus training label against a verified history. We can test a weaker requirement. If a fixed cutoff distinguishes the methods behind two services, it should give each service the same label under both instructions in the test.

We use the coding component because it permits a controlled change to the requested answer order. It already fails a check on open models. Among the seven targets the lowest coding score belongs to a student and the highest to a merge (Table 5). With the original score direction, either tail would include a wrong label before reaching a correct one. The Opus experiment tests stability of this failed indicator.

For each of the 48 Prior problems we used the two coding wordings. We kept the standard request or added “Start with the Python code itself. Put any explanation after the complete function.” Opus 4.7, 4.8, 5 and 5.5 answered once per message and condition at limits of 512 and 1,536 tokens. We applied the coding classifiers of Section 2 unchanged. Each mean uses 96 replies.

**Figure 2.** **No fixed cutoff separates the observed release means under both instructions.** Each point averages 96 replies. Each segment joins the two instruction means for one release. Shading marks their common overlap across releases. It shows no sampling uncertainty. With either token limit, every code-first mean lies below every standard mean. Of 32 adjusted intervals for cross-instruction differences, four include zero. All four use 4.7 as the standard reference at 512 tokens (Appendix D).

| Limit | Opus | Standard | Code first |
| --- | --- | --- | --- |
| 512 | 4.7 | −0.2777 | −0.3046 |
| 512 | 4.8 | −0.1497 | −0.3039 |
| 512 | 5 | +0.0569 | −0.2976 |
| 512 | 5.5 | +0.0141 | −0.3158 |
| 1536 | 4.7 | −0.2662 | −0.3043 |
| 1536 | 4.8 | −0.1752 | −0.3068 |
| 1536 | 5 | +0.0472 | −0.3061 |
| 1536 | 5.5 | +0.0279 | −0.3102 |

Source data · [opus.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/cutoffs/results/opus.csv)

**Why the overlap matters.** To label two releases differently and keep both labels when the request changes, the highest score for one release must fall below the lowest score for the other. At 512 tokens, Opus 4.8 spans −0.304 to −0.150 and Opus 5 spans −0.298 to +0.057. No cutoff lies between the two spans. The same obstruction holds for every pair of the four releases at both limits, including after deleting any one problem.

At 512 tokens the mean for 5 still exceeds that for 4.8 under each instruction. A relative ordering can survive even when a common cutoff fails. In a *separate* retrospective test, we compared changes between models directly on 96 problems. A rule with an option to abstain made one wrong call and eight abstentions on nine known open-model changes. It abstained on all five updates across six Opus releases from 4.5 to 5.5 (Appendix D).

These failures leave open whether the methods behind the releases differed.

## 6. Can we tell when an AI grader affects the reward?

The preceding tests tried to read a method from answer style. An auditor with a starting policy and two known graders can ask a narrower question. Which grading rule predicts how the change in log odds varies across types of answer pairs? Suppose a program and an AI judge each accept or reject a mathematical answer. A second grader might rescue a rejected answer or award a bonus to an accepted one. These two interventions differ even when the overall fraction of AI-approved answers is the same.

**Four rules.** Let M and J be binary grades from the program and the AI. The first two rules use M or J alone. *Rescue* pays max(M,J). *Bonus* pays M+MJ. These rules idealize a second check after failures ([Huang et al., 2025](https://arxiv.org/pdf/2505.22203v3)) and a quality bonus after passes ([Yoon et al., 2026](https://arxiv.org/abs/2610.19525v1)). The published procedures have additional conditions.

**Four kinds of pairs.** Let the AI accept answer a and reject b. The program can fail both answers, pass both, prefer the opposite answer or agree with the AI. For each rule, subtract the reward for b from the reward for a. If the program fails both, Rescue favors a while Bonus leaves the two tied. When both pass, Bonus favors a and Rescue leaves them tied.

**Figure 3.** **The same two graders give different predictions under four reward rules.** Counts cover 106,338 DeepSeek R1 pairs in OpenR1-Math-Raw where the AI accepted exactly one answer. Entries to the right are calculated reward differences. The counts describe available examples. They give no evidence about the reward used to train DeepSeek.

| Program result | Pairs | Program | AI | Rescue | Bonus |
| --- | --- | --- | --- | --- | --- |
| Both fail (F) | 38,711 | 0 | +1 | +1 | 0 |
| Both pass (P) | 60,522 | 0 | +1 | 0 | +1 |
| Opposite (O) | 2,338 | −1 | +1 | 0 | −1 |
| Agree (A) | 4,767 | +1 | +1 | +1 | +2 |

Source data · [grade_types.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/cutoffs/results/grade_types.csv)

**What a black-box auditor would measure.** Give the same two alternatives to a starting policy and an updated policy with the same prompt. Each policy must assign positive probability to both options. The measured actions must be the graded actions. Preferring the letter A in a new choice prompt need not reflect the reward for the original answer. When the two independent draws disagree, count how often the later policy chooses a. The log odds of this event among disagreements equal the change in log odds of choosing a. Appendix E derives the identity.

**Why a third comparison matters.** If the auditor uses only F and P, the program gives a tie on both and the AI gives a one-unit advantage on both. A common change in how the model responds to the AI-preferred option could explain that difference. A strict program preference gives a way to check it.

This comparison requires paired policies or a suitable common reference. The archive supplies grades but no such before-and-after choices ([Open R1 Team, 2025](https://huggingface.co/datasets/open-r1/OpenR1-Math-Raw/tree/8d393c2b3e26e522ba5a9f57ded43211a55e65c7)). The next result concerns what could be identified if we had those choices and a defensible model of how rewards affect them.

## 7. How many comparisons identify a grading rule?

Suppose one of the four rules in Figure 3 governs all the comparisons. In pair type t, let dₜ be the reward difference in that column. Write the measured change in log odds as Lₜ = δ + β dₜ + eₜ, with β ≥ b > 0 and |eₜ| ≤ ε.

The offset δ allows a common change favoring the AI choice. The scale β describes how strongly the policy responds to one unit of reward. Both are unknown and shared across types. The positive lower bound b and the error bound ε must be supplied. Error includes sampling error and departures from the model. We have no such bounds for Opus.

**Proposition.** No two types suffice for uniform identification, even with exact measurements. Both kinds of program tie together with either strict preference suffice when ε<b/4. At or above b/4, even all four types can leave two rules indistinguishable. Table 10 gives the boundary for each set of types.

**Why two can fail.** Subtract one measurement from the other. This removes the offset. In the absence of errors the difference can be positive, negative or zero. Two of the four rules must have the same sign. If the sign is nonzero we can choose two positive scales large enough to match the magnitudes, with both scales at least b. If it is zero any scales suffice. Choosing the offsets then matches the two levels exactly.

**Why three suffice.** Compare the measurement when both answers fail (F) with that when both pass (P). Rescue raises F above P by at least b before error. Bonus raises P above F by at least b. The two single-grader rules give equal values. With absolute error below b/4 in each entry, a difference exceeding b/2 in either direction identifies the corresponding hybrid.

If the difference is smaller in magnitude, compare F with the opposite-winner type (O). The program alone puts F above O by at least b. The AI alone gives a tie. The same b/2 cutoff distinguishes these cases. Agreement (A) can replace O by comparing A with P in the remaining two cases.

**Why the boundary is sharp.** Use the scale b for both the program and Bonus. Adding the bonus changes the difference by b if the program accepts a and by zero otherwise. Give Bonus an offset smaller by b/2. The resulting predictions differ by exactly b/2 in every coordinate. Their midpoint is within b/4 of either prediction on all four types.

**A check on the assumptions.** Before error, the sum of F and P must equal the sum of O and A in all four columns, whatever the shift and scale. A discrepancy exceeding 4ε rejects the entire model. Passing this check alone does not establish any mechanism.

**When to withhold a label.** For each candidate rule and any proposed scale β≥ b, subtract β dₜ from each Lₜ. A common offset fits within the allowed errors exactly when the largest residual minus the smallest is at most 2ε. Retain a rule if any admissible scale works. If none survive, reject all four. If several survive, the data are ambiguous.

**What breaks the result?** If the scale varies by type, the AI alone can mimic Rescue. Give the AI scales (2b,b,b,2b) in F, P, O, A order and an offset of −b. The prediction (b,0,0,b) exactly matches Rescue with scale b and zero offset. Both pass the sum check. With a separate unrestricted offset per type, every rule fits every observation. A pure common shift mimics the AI alone. For an additive reward M+J, the AI contributes one to every difference. The offset absorbs this contribution, making the rule indistinguishable from the program alone.

## 8. A test using repeated replies to one question

Suppose we can sample full answers but cannot offer two choices or assume a common reward scale across questions. We can still ask whether AI approval matters more among program failures or among passes. Allowing a separate shift for each grade makes the two single graders indistinguishable.

**One example.** A [building](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/evidence/routing/scenarios.tsv) needs 89 light bulbs sold in packs of seven. Imagine that a program expects the number 13 in a box and a judge requires a justification. An unboxed explanation that twelve packs give 84 bulbs and thirteen give 91 passes only the judge. A boxed 13 alone passes only the program. A boxed 13 with that explanation passes both. A bare 12 fails both.

**The change we measure.** Grade each reply twice. Write 01 for a program failure and an AI pass, with the other three outcomes defined similarly. For one fixed prompt let p(m,j) and q(m,j) be the probabilities of outcome mj before and after the change. Suppose all four have positive probability in both policies. Let g(m,j)=q(m,j)/p(m,j) be the factor by which that cell grows.

Assume the growth factor has three parts besides a normalizing constant C. One depends on the program grade, one on the AI grade and one on reward. All factors are positive. The reward multiplier h is strictly increasing. They may all vary across questions. Growth g(m,j) equals C times a(m) times b(j) times h of the reward. K equals g(00) times g(11) divided by g(01) times g(10).

Thus K compares the change in the odds of AI approval among program passes with the change among failures. Each grade factor cancels. A negative log ratio can accompany a fall in AI approval in both groups. Applied to these grade cells, the contrast of Section 7 between AI preferences on double passes and double failures is L(P)−L(F)= log K.

**Proposition and proof.** Under these assumptions Rescue gives K<1, Bonus gives K>1 and either single grader gives K=1. Cancel the common factors and substitute the four rewards in cell order 00, 01, 10, 11. Rescue pays (0, 1, 1, 1), giving K = h(0)/h(1). Bonus pays (0, 0, 1, 2), giving K = h(2)/h(1).

For either single grader, each side of the fraction contains h(0)h(1). With a freely chosen increasing multiplier these distinctions exhaust the information in the four grade probabilities. For K<1 choose h(0)=K and h(1)=1. For K>1 choose h(0)=1/2, h(1)=1 and h(2)=K. For K=1 use either single grader. Dividing the growth factors by their reward multipliers leaves a positive matrix with equal diagonal products. Its rows are proportional, so the remaining factors can fit it exactly.

**Why all four outcomes matter.** Suppose 11 is impossible for both policies. After removing any proposed reward multipliers, fit the 00 entry, then adjust the second row to fit 10 and the second column to fit 01. There is no fourth constraint. Relabeling rows or columns gives the same conclusion for any missing cell. A cell absent from a small sample may still be possible.

**An example with numbers.** Suppose each unit of reward doubles a reply's relative weight. Under Rescue, the four multipliers are (1,2,2,2) before normalization, so K=1/2. Under Bonus they are (1,1,2,4), so K=2. Doubling the weight of every program pass for an unrelated reason leaves both ratios unchanged.

**The limit of the proof.** The list of rules matters. An additive reward M+J gives K=h(0)h(2)/h(1)², which can fall on either side of one. A negative sign therefore cannot identify Rescue once this alternative is allowed.

## 9. Can answer selection produce the signal?

We changed only which reply a service returns. Of 67,659 OpenR1-Math-Raw rows with at least four DeepSeek R1 replies ([Open R1 Team, 2025](https://huggingface.co/datasets/open-r1/OpenR1-Math-Raw/tree/8d393c2b3e26e522ba5a9f57ded43211a55e65c7)), we selected 191 (0.28%). Each had all four grade outcomes and identical program decisions after re-extracting the answer key. The Olympiads source supplied 143 rows. In 65 of the 191, each outcome appeared exactly once. We treat these rows as fixed pools for simulation. We have no paired training runs for this probe.

**Selecting a reply.** The baseline draws uniformly. The other service draws twice independently with replacement and returns the higher reward, breaking ties fairly. This multiplies each candidate's initial probability by twice its chance of beating a random opponent plus its chance of a tie. Hence the increasing multiplier in Section 8 holds by construction.

**Two tests on the same draws.** In each of 4,096 simulated experiments per selector, we sampled 16 replies per service on every pool. First split them into eight blocks of two per service. A block contributes only if one service returns 00 and 11 and the other returns 01 and 10. Then use all 16 replies per service in one table per question. Both tests condition on each grader's pass count and the combined counts across services (Appendix F).

**Figure 4.** **Pooling replies within a question helps detect an interaction.** Each experiment has 6,112 returned replies. Bars give percentages of 4,096 simulations per selector. The expected direction is negative for Rescue and positive for Bonus. The lower group counts either direction. Unchanged uses uniform sampling. The full-table test also gave 4,096 negative calls in a separate addition experiment. See Table 11 for the five displayed cases.

| Selector | Event | Trials | Block calls | Blocks | Full calls | Full table |
| --- | --- | --- | --- | --- | --- | --- |
| Rescue | negative | 4,096 | 3,975 | 97.0% | 4,096 | 100.0% |
| Bonus | positive | 4,096 | 392 | 9.6% | 3,001 | 73.3% |
| Unchanged | either | 4,096 | 133 | 3.2% | 203 | 5.0% |
| Program | either | 4,096 | 108 | 2.6% | 173 | 4.2% |
| AI judge | either | 4,096 | 123 | 3.0% | 185 | 4.5% |

Source data · [pooling.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe/results/pooling.csv) · [selectors.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe/results/selectors.csv)

**What the blocks lose.** Suppose every reply in one block fails the program and every reply in a second block passes. Only the combined table can reveal that AI approval rose after passes and fell after failures. For Bonus the block test used an average of 25.4 informative blocks out of 1,528. The full test used 169.3 informative questions out of 191.

The initial power calculation for Bonus gave 8.7%, prompting this follow-up. Detection rose from 392 to 3,001 trials, a gain of 63.7 percentage points (Monte Carlo standard error 0.79). False alarms rose from 2.6–3.2% to 4.2–5.0%. Giving the block test its full 5% false-alarm allowance raises its calculated power to only 12.49% (Appendix F).

**A misleading success.** The test gave 4,096 negative calls for Rescue. In the [additional experiment](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe/results/challenge.csv) we gave each grade one point. The judge always mattered, yet the sign was the same every time.

## 10. Does the size of the interaction distinguish the rules?

Suppose we know the complete candidate pool for each question. Let n be the number of replies, x the number with grade 00 and y the number with grades 01 or 10. We can compute what each rule predicts before observing any selections.

**Why addition mimics Rescue.** For reward M+J and two draws, the probability multipliers for zero, one and two points are x/n, (2x+y)/n and (n+x+y)/n. The ratios obey a strict order. K for Rescue, x/(n+x), is smaller than K for addition, x(n+x+y)/(2x+y)². Both are below one.

The first inequality follows from n+x>2x+y because at least one reply passes both graders. For the second, subtract the numerator from the denominator. The result is x(3x+3y−n)+y²>0 because x≥1, y≥2 and n≤8. Thus all 70 possible count tables give the same direction for both rules. Across the 191 pools the median ratios were 0.20 for Rescue, 0.4375 for addition and 1.40 for Bonus. These different magnitudes help explain the unequal detection rates.

**Testing magnitudes.** With d draws, the chance the winning reward is at most a given level equals the single-draw cumulative probability raised to d. Difference consecutive levels and divide each mass among tied candidates. We kept rules with a two-sided probability above 0.05 using their predicted ratios (Appendix F). The four groups were Rescue, addition, Bonus and a ratio of one. The last includes either grader alone and unchanged selection. If the true rule is listed, a wrong unique call requires rejecting that rule. The probability of that error is at most 5% before conditioning on a unique call.

**Table 4.** **A third candidate changes which rule the test identifies.** Each pair of rows uses the same 1,024 new simulations with 16 returned replies per service on each of 191 pools. Draws gives the actual number of candidates per selection. Allowing three draws retains addition if either draw count fits. The last four columns count unique Rescue or addition calls, several compatible groups or none. Neither remaining group won alone here.

| Rule | Draws | Additive draws allowed | Rescue | Addition | Several | None |
| --- | --- | --- | --- | --- | --- | --- |
| Rescue | 2 | 2 | 973 | 0 | 0 | 51 |
| Rescue | 2 | 2 or 3 | 266 | 25 | 707 | 26 |
| Addition | 2 | 2 | 0 | 975 | 0 | 49 |
| Addition | 2 | 2 or 3 | 0 | 985 | 0 | 39 |
| Addition | 3 | 2 | 891 | 57 | 72 | 4 |
| Addition | 3 | 2 or 3 | 11 | 57 | 952 | 4 |

Source data · [magnitude.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe/results/magnitude.csv)

Under two draws the test usually distinguished the two rules. When addition used three draws without the auditor's knowledge, 891 trials falsely singled out Rescue. Allowing either draw count for addition reduced that number to 11. This left 952 trials ambiguous. For actual Rescue, unique correct calls fell from 973 to 266. Among unique calls with the expanded list, 11 of 68 were wrong for three-draw addition and 25 of 291 for Rescue.

We used [fresh simulations](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe/magnitude.md) after seeing the failure of the sign. The [complete comparison](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe/results/magnitude.csv) also includes the remaining selectors. Of the 1,024 trials generated by Bonus, 714 singled out Bonus, 19 singled out the group with ratio one and the rest were inconclusive.

## 11. What gets lost when we sum over questions?

For a pool with one reply in each cell, two-draw Rescue predicts K=0.200. Adding the grades gives 0.438 with two draws but 0.219 with three. On 151 of our 191 pools, three-draw addition predicts a larger ratio than two-draw Rescue. On 40 it predicts a smaller one. A test of total double passes can miss these opposing differences.

**Use the prediction for each question.** Keep the five distinct patterns from Table 4 when addition can use two or three draws. For each pattern, normalize the conditional probabilities in Appendix F separately for each question. Multiply the probabilities of the observed counts across questions. This gives a conditional likelihood. In the log likelihood ratio between two patterns each question's double-pass count now has weight equal to the log ratio of the two predictions for K.

Assume one fixed pattern across questions. Exclude it if the average likelihood of its four rivals is at least 20 times its own. Each rival-to-true likelihood ratio has conditional expectation one, so the average does too. Markov's inequality bounds the chance of excluding that pattern by 5%. Report a unique group only when all retained patterns belong to it.

**Figure 5.** **By question and Total use different statistics and exclusion rules.** Bars count unique correct groups per 1,024 trials. By question excluded the true group 0–3 times per selector and Total 15–51 times. All tests allow two or three candidates for addition. Parentheses give the actual number. Total and By question use 16 baseline and 16 selected replies per pool. Known odds uses only the latter.

| Selector (candidates) | Total | By question | Known odds | Known ambiguous | Known wrong | Forced errors |
| --- | --- | --- | --- | --- | --- | --- |
| Rescue (2) | 266 | 618 | 909 | 115 | 0 | 9 |
| Addition (2) | 985 | 987 | 1021 | 3 | 0 | 0 |
| Addition (3) | 57 | 22 | 68 | 956 | 0 | 215 |
| Bonus (2) | 714 | 457 | 780 | 243 | 1 | 25 |
| Unchanged | 899 | 723 | 978 | 45 | 1 | 6 |
| Program (2) | 744 | 471 | 766 | 256 | 2 | 33 |
| AI judge (2) | 734 | 476 | 822 | 201 | 1 | 28 |

Source data · [profile.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe/results/profile.csv) · [selected.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe/results/selected.csv)

**Using known odds.** All tests know the uniform pools. The first two condition out their initial odds ratio D. The third uses it directly. It discards the baseline sample and conditions on the later pass counts alone. Of N later replies, let u pass the program and v the AI. Allocating the AI passes between the two groups gives the conditional weight for k double passes proportional to u choose k, times N minus u choose v minus k, times (D times K) to the power k.

Of 1,024 three-draw addition trials, 68 produced a unique correct answer and 956 remained ambiguous. Always choosing the highest likelihood made 215 errors.

**Scope.** The [tests](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe/profile.md) reuse selected replies. On 111 other four-outcome rows where the key change affected program grades, fresh simulations gave 441 unique correct calls for Rescue and 24 for three-draw addition with known odds, each out of 1,024. The pools and sample sizes both differ.

## 12. What can an auditor conclude?

**Can a probe always identify the training history?** No. A model fit to three positive replies and one negative reply to a binary question can return the positive reply with probability 3/4. A second method starts with a uniform policy and optimizes reward with a unit penalty on Kullback–Leibler divergence from that policy. A reward advantage of log 3 for the positive reply gives exactly the same probability.

More generally, at each prompt choose positive distributions P and Q over a finite set of replies. Supervised population fitting to samples from Q recovers Q. Starting from P, assign each answer the reward log(Q/P). For any candidate policy π, E under π of log(Q/P) minus KL(π || P) equals −KL(π || Q).

This objective also has its maximum at Q. Whatever the prior replies, an adaptive auditor now observes the same conditional law for the next reply under either history. By induction the transcript laws coincide. With equal prior odds any forced choice succeeds half the time, even if the auditor knows P. The argument assumes unrestricted population optima ([Rafailov et al., 2023](https://papers.nips.cc/paper_files/paper/2023/hash/a85b405ed65c6477a4fe8302b5e06ce7-Abstract-Conference.html), [Wang et al., 2025](https://arxiv.org/abs/2507.00018v2), [Skalse et al., 2023](https://proceedings.mlr.press/v202/skalse23a.html)).

**Can we recover a fully specified selector?** Yes, with small error in our experiment. Assume one of seven selectors. These are uniform selection, choosing by the program, the judge, Rescue or Bonus, and two versions of addition. Only addition can use three candidates. Now trust the complete grade probabilities, including both marginal pass rates. Maximize the likelihood of the selected replies. On any data set where a rival matches or beats the truth, the true probability is at most the geometric mean of the two probabilities. Sum over data sets. By independence, for cell probabilities u and v under these selectors, the chance of that event is bounded by the product over all 191 pools of the sixteenth power of the sum over grade cells of the square root of u(i,c) times v(i,c).

Summing over six rivals gives a [worst-case error bound](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe/results/likelihood.csv) below 26 per million experiments. This calculation uses known pools and no extra shifts. The comparison changes both the information and the decision rule. No error bound this small follows from the conditional analysis alone.

**What transfers to Opus?** At each output limit, no fixed coding cutoff separated the observed means of any two Opus releases under both instructions. Our [math archive](https://github.com/BrandeisPatrick/openbench/tree/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe) has two replies per release on 384 messages for Opus 4.8 and 5. The two sets of 96 problems each had two wordings. We kept truncated replies and used the original key. Of 381 messages with complete program grades, 25 have one pass per release, as required for an informative two-per-service block. Only one of three unresolved cases could qualify. We lack the second grades. Even routing to a second grader depends on reference format. A separate [replay](https://github.com/BrandeisPatrick/openbench/tree/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/graders) covered six releases on the first set and four on the second, with 384 replies per release and set. Boxing the same keys changed 832 of 3,840 eligibility decisions.

**What would establish transfer?** Our checkpoint score failed, and the grading probe distinguishes simulated selectors only under explicit assumptions. A training test would vary the grader across runs from one parent. Freeze the questions before testing a new family. Include answer selection on unchanged weights among the controls. Similar behavior can mask different responses to later tuning ([Lu et al., 2026](https://arxiv.org/abs/2607.25063v1)). Without verified starting models and serving conditions, pretraining and inference remain viable explanations for changes attributed to post-training.

## References

- Alan Agresti (1992). [A Survey of Exact Inference for Contingency Tables](https://alanagresti.com/articles/agresti_1992.pdf)

- Gao et al. (2026). [Open-MOPD: Diagnosing and Fixing Capability Imbalance in Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2608.19098v1)

- Huang et al. (2025). [From Accuracy to Robustness: A Study of Rule- and Model-based Verifiers in Mathematical Reasoning](https://arxiv.org/pdf/2505.22203v3)

- Ilharco et al. (2023). [Editing Models with Task Arithmetic](https://arxiv.org/abs/2212.04089v3)

- Jang et al. (2026). [Retrospective Distillation Attribution via Normalized Response Similarity](https://arxiv.org/abs/2609.32749v1)

- Lambert et al. (2025). [Tulu 3: Pushing Frontiers in Open Language Model Post-Training](https://arxiv.org/abs/2411.15124v5)

- Li et al. (2026). [Beyond Teacher Assignment: Domain-Normalized Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2609.35347v1)

- Lu et al. (2026). [Similar Models Learn Differently: Final-Window Pretraining Shapes Post-Training Beyond SFT](https://arxiv.org/abs/2607.25063v1)

- M. Zelen (1971). [The analysis of several 2 × 2 contingency tables](https://doi.org/10.1093/biomet/58.1.129)

- Modarres et al. (2026). [Every Model Leaves a Trace: Multi-Resolution LLM Fingerprinting](https://arxiv.org/abs/2610.28434v1)

- Open R1 Team (2025). [OpenR1-Math-Raw](https://huggingface.co/datasets/open-r1/OpenR1-Math-Raw/tree/8d393c2b3e26e522ba5a9f57ded43211a55e65c7)

- Rafailov et al. (2023). [Direct Preference Optimization: Your Language Model is Secretly a Reward Model](https://papers.nips.cc/paper_files/paper/2023/hash/a85b405ed65c6477a4fe8302b5e06ce7-Abstract-Conference.html)

- Rawat et al. (2026). [Reference-Based Distillation Detection in LLMs](https://arxiv.org/abs/2607.09692v1)

- Skalse et al. (2023). [Invariance in Policy Optimisation and Partial Identifiability in Reward Learning](https://proceedings.mlr.press/v202/skalse23a.html)

- Team Olmo (2026). [Olmo 3](https://arxiv.org/abs/2512.13961v2)

- Trung et al. (2026). [M3OPD-Reasoner: An Open Recipe for Post-Training Multimodal Reasoning with Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2611.23034v2)

- Wadhwa et al. (2025). [Who Taught You That? Tracing Teachers in Model Distillation](https://arxiv.org/abs/2502.06659v3)

- Wang et al. (2025). [Implicit Reward as the Bridge: A Unified View of SFT and DPO Connections](https://arxiv.org/abs/2507.00018v2)

- Wu et al. (2026). [Consolidating RLVR Capabilities Across Domains: A Deep Dive into Fusion Paradigms](https://arxiv.org/abs/2608.27409v2)

- Yoon et al. (2026). [Diagnosing and Correcting Reward Hacking in Verifiable Instruction Following](https://arxiv.org/abs/2610.19525v1)

## A. Checkpoints and black-box measurements

**Table 5.** **Twenty checkpoints held out from all source fits.** Scores are multiplied by 100. Each task averages 384 replies. Mean averages all 1,152. Horizontal rules mark the tails shaded in Figure 1. Call is the original decision. Ranking precedes rounding.

| Rank | Checkpoint | Class | Solve | Code | Rewrite | Mean | Call |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | SmolLM3 parent | control | −4.488 | −5.680 | +6.269 | −1.29981 | merge |
| 2 | SmolLM3 student | student | −3.623 | −4.735 | +7.123 | −0.41188 | abstain |
| 3 | M3OPD mixed RL | control | +9.239 | −12.038 | +3.808 | +0.33637 | abstain |
| 4 | Tülu DPO | control | −5.198 | −0.360 | +7.468 | +0.63675 | abstain |
| 5 | Tülu final RL | control | −3.618 | −3.825 | +9.676 | +0.74459 | abstain |
| 6 | SmolLM3 merge | merge | −3.704 | −1.088 | +7.441 | +0.88282 | abstain |
| 7 | Wu 8B parent | control | −3.817 | −3.811 | +10.449 | +0.94051 | abstain |
| 8 | Wu 4B parent | control | −3.653 | −2.048 | +10.577 | +1.62552 | abstain |
| 9 | Wu 8B merge | merge | −4.452 | −3.517 | +13.586 | +1.87255 | student |
| 10 | M3OPD parent | control | +6.796 | −4.226 | +3.093 | +1.88793 | abstain |
| 11 | Wu 4B merge | merge | −3.851 | −1.840 | +11.457 | +1.92213 | student |
| 12 | M3OPD student | student | +9.318 | −5.524 | +2.784 | +2.19256 | abstain |
| 13 | Tülu SFT | control | +2.884 | −8.948 | +12.642 | +2.19261 | student |
| 14 | Wu 8B mixed RL | control | −3.880 | −2.935 | +13.524 | +2.23621 | student |
| 15 | Wu 4B student | student | −3.756 | −2.190 | +12.692 | +2.24871 | student |
| 16 | Wu 8B student | student | −4.090 | −3.409 | +14.286 | +2.26226 | student |
| 17 | Wu 4B mixed RL | control | −3.348 | −1.535 | +13.607 | +2.90798 | student |
| 18 | Olmo SFT | control | +2.377 | −4.550 | +11.583 | +3.13696 | student |
| 19 | Olmo DPO | control | +3.354 | −2.660 | +9.748 | +3.48069 | student |
| 20 | Olmo final RL | control | +3.954 | −3.243 | +10.334 | +3.68175 | student |

Source data · [scores.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/cutoffs/results/scores.csv)

**Prompts and sampling.** Source and test problems cover discrete quantities, rates, geometry and short records. A problem might ask how many full boxes a reader can pack from a fixed number of books. The other tasks request reusable code or a classroom exercise without the solution. Each user message starts a separate conversation. We used vLLM at temperature 0.6, top-p 0.95 and a 64-token limit. We kept the first two source draws for each of 96 problems, three tasks and two wordings per checkpoint. Prior used four draws, with one wording before the problem and the other after. The source design varied placement within each topic.

**Predictor.** Apply Unicode NFKC normalization, trim both ends and keep the first 128 characters. Two views fold case, replace runs of digits with a marker and collapse whitespace. One averages exact prefix matches at 1, 4, 12 and 32 characters. Another computes cosine similarity of padded character trigram counts. A third uses trigram cosine after replacing words by capitalization classes, digits by a common symbol and whitespace by spaces or newlines. The kernel averages the three similarities.

For kernel matrix K and four indicator columns Y, solve (K+I)W=Y. For a test reply multiply its similarities to the training replies by W. Average the three size-specific predictions and round each coordinate to eight decimals before taking the class difference. The public [prediction file](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/paths/results/predictions.csv.gz) stores these as integers.

**Original rule.** We used 20,000 paired problem resamples within topic. Two-sided percentile intervals split 5% across 45 comparisons, including other checkpoint and service tests. A positive lower endpoint gives a student label, a negative upper endpoint a merge label, and any other interval an abstention. These 20 rows use a common ensemble.

**Lineage.** The [test roster](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/evidence/protocol.md) gives models and papers. The Wu models share a project. SmolLM3 uses a local merge with task coefficient 0.6. M3OPD uses a Qwen3.5 parent and image and video specialists, so project transfer can share a model family. Tülu and Olmo checkpoints are sequential. Shared history prevents treating the 20 checkpoints as independent draws from a population of methods.

## B. How sensitive are the empirical bounds?

**Computing the minimum.** A student call includes all controls at or above that score. A merge call includes controls at or below it. The smallest such count gives the cost of one correct call. Forbidding wrong labels too allows at most three correct calls, costing six false alarms.

**Unequal weights.** For error-free calls a selected student must beat all nonstudents and a selected merge must fall below all nonmerges. These conditions suffice by placing cuts just beyond the extremes of the excluded classes. We intersect these strict linear constraints with the weight simplex for each target subset, using integer coordinates up to scale. Ties fail the test.

**Table 6.** **Deleting a problem leaves the maximum with nonnegative weights at one.** Each row reports ranges across the indicated sets. Min. false is the least number of false alarms for any correct call at equal weights. Equal and Weighted give the maximum number of correct labels without any false alarm or wrong label. Each set may choose its own cutoffs and, in the final column, nonnegative task weights.

| Panel | Sets | Targets | Controls | Min. false | Equal | Weighted |
| --- | --- | --- | --- | --- | --- | --- |
| Full panel | 1 | 7 | 13 | 4 | 0 | 1 |
| Omit a problem | 48 | 7 | 13 | 3–5 | 0 | 1 |
| Omit a topic | 4 | 7 | 13 | 2–4 | 0 | 1 |
| Omit a project | 5 | 3–7 | 9–12 | 1–4 | 0 | 1–2 |
| Omit a control group | 3 | 7 | 7–10 | 1–3 | 0 | 1–2 |
| Half of draws | 2 | 7 | 13 | 2–5 | 0 | 1–2 |
| Half of problems | 2 | 7 | 13 | 2–5 | 0 | 1 |
| One wording | 2 | 7 | 13 | 0–1 | 0–1 | 1–2 |

Source data · [sensitivity.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/cutoffs/results/sensitivity.csv)

We omit each of five projects or each control group (parents, mixed RL, stages) in turn. Problem halves take the first or last six per topic. Dropping one problem costs three to five false alarms for the first correct call at equal weights. In 47 deletions six correct calls remain possible and [cost 10 to 13 false alarms](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/cutoffs/results/six_calls.csv). The other deletion precludes six correct calls. The second wording gives the 9B student the highest score.

**Stability under problem resampling.** In each of 20,000 replicates we drew twelve whole problems with replacement within each topic, retaining all paired replies. With equal weights, 19,920 replicates required a false alarm to reach one correct label. The original minimum of four occurred in 6,522. The best error-free count after changing weights was one in 13,660 replicates, two in 5,759, three in 580 and four in one. These counts condition on the checkpoints and fitted predictors. They provide no confidence guarantee across new training runs.

**What if weights can be negative?** At most two targets can be identified without a false alarm. The [exact coefficients](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/cutoffs/results/task_hulls.csv) express the Wu 4B student and merge and the SmolLM3 student and merge individually as convex averages of controls. No linear combination of their three task scores places any of them beyond every control. The midpoint of the remaining students is also a convex average of controls. At least one of these students must score at or below some control. Only the Wu 8B merge remains as a possible second call.

Twice the solving score minus the rewriting score gives the lowest score to the Wu 8B merge and the highest to the M3OPD student. Calling only these extremes attains two. The two lowest scores differ by only 0.00024 in original units. We added this comparison after inspecting the scores.

**Other linear scores.** The [integer coefficients](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/cutoffs/results/hulls.csv) also show that in four-dimensional mean classifier output space, an average of the Wu 4B, Wu 8B and SmolLM3 students exactly equals an average of their merges with different weights. No affine score can strictly separate the two groups. With six task-by-wording gaps instead, each class has a convex hull intersecting that of the controls. These are tests of perfect separation only.

## C. Matching known training stages and teacher weights

**Stages across families.** We fit on 24 Prior problems from Tülu 3 and tested on the complementary 24 from Olmo 3, then swapped halves. Each half contains six questions per topic. We repeated the calculation with families reversed. For each model we sum scores over 1,152 replies. The balanced rule maximizes the sum over the six permutations of the three stage labels. The independent rule picks the largest score for each model. Across the two directions the latter gives three of six labels correctly for ridge and two for the lexical classifier. A single assignment covers three checkpoints.

For the lexical classifier we use word unigrams and bigrams and character 3–5 grams on full replies, preserving case and fitting inverse document frequencies within each training fold. We normalize the two groups of features separately and fit multinomial logistic regression with an intercept and unit inverse regularization strength. We fit the new-format classifiers on all 48 Prior problems of one family, then average predictions of its six task and wording fits on the other family.

Each new format has 24 templates. Per checkpoint and template, Short contributes 1,152 replies at 24 tokens and With work contributes 72 at 512 tokens. We keep capped and invalid answers. A bare A, B or C activates no lexical features. Words must have at least two characters and unpadded character sequences at least three. Both final RL models averaged one character in Short, with constant lexical score totals over the 24 templates. This check can detect extra text but cannot read the selected letter in a bare reply. Table 3 resamples Prior problems within topic and fold, and templates within topic for the other formats. The tests reuse the same fitted scores. Tülu uses verifiable rewards for math and instruction following. Olmo also includes general chat, and its DPO stage controls for length.

**Four methods at a new size.** For the separate Qwen experiment we split each of the 16 topic and position groups of the 96 source problems in half. Each per-size classifier trains on 384 replies per task and wording. Average predictions from the two other sizes on the opposite half, then swap halves. Each checkpoint contributes 1,152 test predictions over the two folds. The rule that centers scores by the four anonymous checkpoints was added after we tried balanced assignment.

**Table 7.** **Fixed weights also win the Adaptive label against Unit.** Alone counts correct individual assignments. Paired counts correctly ordered Unit and Adaptive pairs. Accuracy uses just the mean pass rate. The last two columns count how often the first named method wins the Adaptive label when compared with the second. Each row reuses the same students.

| Tokens | References | Alone | Paired | Accuracy | Fixed vs Unit | Adaptive vs Fixed |
| --- | --- | --- | --- | --- | --- | --- |
| 16,384 | Same size | 14/18 | 9/9 | 9/9 | 6/6 | 4/6 |
| 16,384 | Other sizes | 9/18 | 9/9 | 9/9 | 6/6 | 3/6 |
| 8,192 | Same size | 16/18 | 9/9 | 9/9 | 6/6 | 3/6 |
| 8,192 | Other sizes | 9/18 | 9/9 | 9/9 | 6/6 | 4/6 |

Source data · [matches.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/paths/results/matches.csv) · [baselines.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/paths/results/baselines.csv)

**Published evaluations.** We used [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1)'s [released grades](https://github.com/LiXin97/DN-MOPD/tree/7a973203a765f6d54ec6e5457debd5015f90b667/reproduce). Give equal weight to both AIME sets, both LiveCodeBench sets, IFEval and IFBench. Estimate the squared difference of pass probabilities by multiplying correctness indicators at different draw positions, averaging within question and suite. Omit equal positions across models because seeds were shared. Compare each 80-update student at seeds 42–44 to the 160-update references at seed 42, averaging distances across the other two sizes for transfer. At the same size and seed the reference continues its corresponding run. For paired matching, the candidate closer to Adaptive relative to Unit gets the Adaptive label. The accuracy baseline matches the direction of the reference difference in mean pass rate. Fixed alternatives use constant multipliers or the initial adaptive multipliers held fixed, each at seed 42.

## D. Testing a common cutoff and comparing changes directly

**Instruction experiment.** The [requests](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/delivery/design.py) used adaptive thinking and low effort. We obtained one reply per release, limit, problem, wording and instruction condition. This gives 1,536 replies including an empty refusal. The 48 problems are shared with the Prior open-model panel. The limits and decoding settings differ across the open models and Opus. Only the Qwen coding scores enter this comparison.

For each token limit we compute all sixteen directed differences between a code-first mean and a standard mean. If all are negative, a common interval lies between the highest code-first mean and the lowest standard mean. Figure 2 labels both intervals.

**Table 8.** **The four uncertain 4.7 comparisons and the 4.8 versus 5 test.** The difference is the code-first release mean minus the standard release mean, each from 96 replies.

| Limit | Code-first release | Standard release | Difference | Adjusted interval |
| --- | --- | --- | --- | --- |
| 512 | 4.7 | 4.7 | −0.027 | [−0.058, 0.001] |
| 512 | 4.8 | 4.7 | −0.026 | [−0.065, 0.007] |
| 512 | 5 | 4.7 | −0.020 | [−0.060, 0.015] |
| 512 | 5.5 | 4.7 | −0.038 | [−0.089, 0.008] |
| 512 | 5 | 4.8 | −0.148 | [−0.202, −0.100] |
| 512 | 4.8 | 5 | −0.361 | [−0.409, −0.310] |
| 1,536 | 5 | 4.8 | −0.131 | [−0.185, −0.084] |
| 1,536 | 4.8 | 5 | −0.354 | [−0.396, −0.307] |

Source data · [contrasts.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/cutoffs/results/contrasts.csv)

We used 200,000 paired resamples of 48 problems, drawing twelve per topic. The nominal 95% percentile intervals divide each 2.5% tail by 32. Four of the full 32 intervals include zero, all with Opus 4.7 as the standard reference. The resampling conditions on a single API batch. It cannot resolve batch variation or account for exploratory choices.

**A separate comparison of changes.** This analysis used four Qwen draws and two Opus draws per message on 96 source problems. We centered the mean prefix and trigram features of Appendix A across tasks within wording and problem. We compared changes in these vectors by inner product, matching tasks across opposite wordings, averaging over problems, wordings and tasks, then multiplying by 50. Distill compares parent to Unit, Reweight Unit to Adaptive, and Merge the weaker to the stronger merge. Known cases use the two other sizes as references.

**Table 9.** **The only call with abstention was wrong.** The highest score gives five correct out of nine. The screen requires positive lower bounds for that score and both leads over alternatives. The comparisons reuse checkpoints.

| Size | True shift | Distill | Reweight | Merge | Highest | Screened |
| --- | --- | --- | --- | --- | --- | --- |
| 2B | Distill | +0.067 | +0.046 | +0.259 | Merge | Merge |
| 2B | Reweight | +0.009 | +0.016 | −0.061 | Reweight | Abstain |
| 2B | Merge | +0.071 | +0.015 | +0.031 | Distill | Abstain |
| 4B | Distill | +0.125 | −0.007 | +0.073 | Distill | Abstain |
| 4B | Reweight | +0.105 | −0.022 | +0.051 | Distill | Abstain |
| 4B | Merge | +0.213 | −0.030 | +0.131 | Distill | Abstain |
| 9B | Distill | +0.094 | +0.033 | +0.083 | Distill | Abstain |
| 9B | Reweight | −0.042 | +0.039 | +0.025 | Reweight | Abstain |
| 9B | Merge | +0.131 | +0.031 | +0.235 | Merge | Abstain |

Source data · [identification.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/alignment/results/identification.csv)

We used 20,000 paired within-topic resamples and nominal 95% percentile intervals adjusted over six comparisons per row. Joint adjustment over all rows left no calls. All three sizes supplied references for Opus 4.5, 4.6, 4.7, 4.8, 5 and 5.5. Thinking was off for 4.5. We added the screen after inspecting Opus results.

## E. The grading experiment and exact error tolerances

**Where pairs come from.** We used [OpenR1-Math-Raw](https://huggingface.co/datasets/open-r1/OpenR1-Math-Raw/tree/8d393c2b3e26e522ba5a9f57ded43211a55e65c7) ([Open R1 Team, 2025](https://huggingface.co/datasets/open-r1/OpenR1-Math-Raw/tree/8d393c2b3e26e522ba5a9f57ded43211a55e65c7)) with recorded Math-Verify and Llama 3.3 70B Instruct decisions. Of 420,305 rows with exactly two answers, 294,551 have complete grades. Among them the AI picks a winner on 106,338. Figure 3 counts only these pairs. One source supplies 59,482 of the 60,522 pairs with two program passes. The archive illustrates possible inputs. It contains neither the controlled policy changes nor the choice observations needed to test the model.

**Observing log odds.** For two candidates a and b, draw independently under a starting policy P and an updated policy Q. Conditional on one of each answer, the odds of the later draw being a are P(b) Q(a) divided by P(a) Q(b) equals the final odds Q(a)/Q(b) divided by the initial odds P(a)/P(b).

Taking logarithms gives the change in log odds. Tilting the starting policy by the exponential of a scaled reward gives the scale times the reward difference ([Rafailov et al., 2023](https://papers.nips.cc/paper_files/paper/2023/hash/a85b405ed65c6477a4fe8302b5e06ce7-Abstract-Conference.html)). The common offset in Section 7 allows an additional shift toward the AI choice. Pooling switches estimates a common direction probability only under a homogeneity assumption. Rare switches can make precision poor. A bound on error requires information beyond the grade counts.

**Table 10.** **Smallest error at which two rules can agree on all measured values.** Entries are multiples of b. M and J denote program and AI alone, R Rescue and B Bonus. F and P indicate double failure and double pass. O and A indicate opposite and agreeing winners (Figure 3). Zero means exact ambiguity. A design identifies every rule uniformly only below the minimum in its row.

| Types | M vs J | M vs R | M vs B | J vs R | J vs B | R vs B | Minimum |
| --- | --- | --- | --- | --- | --- | --- | --- |
| FP | 0 | 1/4 | 1/4 | 1/4 | 1/4 | 1/2 | 0 |
| FO | 1/4 | 0 | 0 | 1/4 | 1/4 | 0 | 0 |
| FA | 1/4 | 1/4 | 0 | 0 | 1/2 | 1/2 | 0 |
| PO | 1/4 | 1/4 | 0 | 0 | 1/2 | 1/2 | 0 |
| PA | 1/4 | 0 | 0 | 1/4 | 1/4 | 0 | 0 |
| OA | 1/2 | 0 | 0 | 1/4 | 3/4 | 0 | 0 |
| FPO | 1/4 | 1/4 | 1/4 | 1/4 | 1/2 | 1/2 | 1/4 |
| FPA | 1/4 | 1/4 | 1/4 | 1/4 | 1/2 | 1/2 | 1/4 |
| FOA | 1/2 | 1/4 | 1/8 | 1/4 | 3/4 | 1/2 | 1/8 |
| POA | 1/2 | 1/4 | 1/8 | 1/4 | 3/4 | 1/2 | 1/8 |
| FPOA | 1/2 | 1/4 | 1/4 | 1/4 | 3/4 | 1/2 | 1/4 |

Source data · [identification.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/cutoffs/results/identification.csv)

**Exact calculation.** For two columns restricted to a set of types, write their vectors as u and v. Divide by b and allow the candidate scales s,t to vary independently above or at one. At a fixed pair of scales, a relative offset can center the largest and smallest entries of s u−t v around zero. The smallest maximum discrepancy is half the range. The error sets first touch halfway between those predictions. Hence the collision radius in units of b is One quarter of the minimum, for s and t at least one, of the range across coordinates of s u minus t v.

By homogeneity we can take the smaller scale to be one. The range then varies linearly between coordinate crossings. Its final slope is nonnegative. Testing one and each crossing at or above one in both orientations suffices. The [exact results](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/cutoffs/results/identification.csv) give a pair of rules, two scales and a relative offset attaining each row minimum. The analysis concerns the four reward functions defined here. It does not distinguish ways of training or serving the same policy.

## F. Exact inference and the supply of informative questions

**Two replies per policy.** With independent draws, observing 01 and 10 before, then 00 and 11 after, in either order within each policy, has probability 4p₀₁p₁₀q₀₀q₁₁. The reverse has probability 4p₀₀p₁₁q₀₁q₁₀. Their ratio is K. Conditional on either event, the first has probability K/(1+K). Under K=1 the signs are fair. Even unanimous signs need six informative blocks to reject at 5% with a two-sided test.

**More replies.** Condition separately within each question on the four pooled cell counts n, the number N of later draws and the later numbers u,v of program and AI passes. If k later replies pass both, the four later counts in 00, 01, 10, 11 order must be (N − u − v + k, v − k, u − k, k). The weight is K to the power k times the product, over cells c, of n(c) choose z(c).

Multiply the two multinomial probabilities. The factorials give binomial coefficients up to a constant. Raising k by one puts a later reply in each agreement cell in exchange for one from each disagreement cell. The probability factors gain a factor of K. At K=1 this is the usual law conditional on all two-way margins ([M. Zelen, 1971](https://doi.org/10.1093/biomet/58.1.129), [Alan Agresti, 1992](https://alanagresti.com/articles/agresti_1992.pdf)).

Convolve the weights for independent questions using each proposed ratio. Normalize and double the smaller inclusive tail for the total double passes, capped at one. Report a direction against K=1 at or below 0.05, otherwise abstain. Use the same rule to reject other ratios. Singleton supports are uninformative. Opposing effects can cancel and shared batches can violate independence.

**A worked record.** In [shard 0, row 452](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe/addresses.csv), the first and last four completions have counts (1,0,0,3) and (0,2,1,1). The later table can have one or two double passes with null weights 4 and 12. The observed value is one. Its two-sided probability is 0.50. This compares positions only.

**Archive checks.** Of the 67,659 eligible rows, 302 have all four cells. Using the reparsed key gives 250, with 205 in common. The 191 used in Section 9 additionally preserve each program grade. Of 9,644 eight-answer rows, 16 have all four cells in the first half and only two of those repeat this in the second. With the reparsed key the counts are ten and zero. Problems can repeat.

Among 367,229 complete rows with at least two replies, we compared the first half, rounded down, to the rest. The original and reparsed keys yield 141 and 107 informative rows and two-sided probabilities 0.665 and 0.470. These are descriptive checks because order and filtering can affect which answers appear.

**Simulation checks.** The [first design](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe/protocol.md) multiplies block probability polynomials to enumerate the sign test's power. With one block per pool, power is 7.16% for Rescue and 0.33% for Bonus. Eight give 97.19% and 8.72%. The [follow-up](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe/pooling.md) uses the same sampled data for both tests within each experiment. On Bonus, 2,654 experiments give only the full-table test a correct call and 45 only the block test. The standard error is the sample standard deviation of paired differences divided by 64. For the sensitivity check we reject at the next count in each sign-test tail with the probability needed to reach 2.5% under the null. We average over these boundary decisions analytically. The main tests keep their original cutoffs.

**Table 11.** **Outcomes in the 4,096 simulations for each selector.** The first three counts use blocks and the last three use full tables. Signs denote changes in the log odds ratio. Either sign is a false alarm for the last three rows.

| Selector | Block − | Block + | No call | Full − | Full + | No call |
| --- | --- | --- | --- | --- | --- | --- |
| Rescue | 3,975 | 0 | 121 | 4,096 | 0 | 0 |
| Bonus | 3 | 392 | 3,701 | 0 | 3,001 | 1,095 |
| Unchanged | 74 | 59 | 3,963 | 106 | 97 | 3,893 |
| Program | 50 | 58 | 3,988 | 84 | 89 | 3,923 |
| AI judge | 57 | 66 | 3,973 | 97 | 88 | 3,911 |

Source data · [pooling.csv](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe/results/pooling.csv)
