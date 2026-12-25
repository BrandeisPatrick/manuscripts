# Can Model Replies Identify a Post-Training Method?

OpenBench · Working paper · December 2026 · [PDF](../paper.pdf) · [Data and code](https://github.com/BrandeisPatrick/openbench/tree/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/cutoffs) · [Grading experiments](https://github.com/BrandeisPatrick/openbench/tree/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/graders)

## Abstract

Can we infer a model's post-training method from its replies? We learned a score from the first 128 characters of replies and tested it on four distilled students, three weight merges and 13 controls from other projects. With all six combinations of task and wording weighted equally and the original score direction, a cutoff chosen after seeing the labels classified six of seven targets correctly. Even allowing abstention, every rule with two cutoffs that retained six correct calls mislabeled all 13 controls. One correct call still required at least four false alarms. With the two wordings averaged equally, optimizing common nonnegative task weights yielded at most one error-free call. Allowing negative weights raised that maximum to two. On four Claude Opus releases, no fixed cutoff separated the observed coding means of any pair under both instructions at either token limit. We also derive a grading test for paired policies. Given a common offset and a shared reward scale of at least b>0, two kinds of program tie and one strict preference distinguish four grading rules when each log-odds change has error below b/4. The Opus training methods remain unknown.

## 1. What would count as evidence of distillation?

A score that rises after distillation might seem to reveal how a model was trained. On our test panel, all four students trained by several specialist teachers scored above their starting models. So did all three models formed by merging specialist weights without training a student on their answers (Table 4).

**Figure 1.** **Four controls stand between either end of the ranking and the first correct call.** Each point is one checkpoint, ranked by its mean score over 1,152 replies. Shading extends from each end to the first correct target. The low end also contains one student that would be mislabeled as a merge. Spacing shows rank only.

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

Source data · [scores.csv](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/cutoffs/results/scores.csv)

The seven targets came from three projects. The controls included starting models and checkpoints that underwent other interventions. A false alarm assigns one of our two methods to a control.

Can a score learned on one study identify the method in another? Can we apply it to a frontier service? We test the first question against documented histories. For Opus, where the answers are private, we test whether the decision survives a change of instructions. We then show what observing choices before and after training would add in a restricted grading experiment.

## 2. Learning a score on one study and testing it on others

**What we try to identify.** A *student* learns from several teachers by generating responses and receiving token-level feedback from a specialist. A *merge* combines the specialists' weights. We ask which of these operations produced the checkpoint at the step under study. A control can have encountered synthetic data or earlier distillation.

**Source checkpoints.** We used the Qwen3.5 models of [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1). At each size (2B, 4B and 9B parameters), three specialists share a parent and cover mathematics, code and instruction following. We built two merges by adding either one third or all of the sum of the specialist weight changes to the parent ([Ilharco et al., 2023](https://arxiv.org/abs/2212.04089v3)). The Unit student gives all domains weight one. The Adaptive student adjusts the domain weights using the dispersion of teacher feedback. We used both at 80 updates.

**A black-box measurement.** For each of 96 quantitative problems we asked each model to solve it, write a Python function or rewrite it as an exercise. Each task had two wordings. We used two replies per message. The sole input to a prediction is the first 128 normalized characters of a reply. No teacher text, hidden state, likelihood or answer key enters the classifier.

We fit 18 kernel ridge classifiers, one per size, task and wording. Each fit uses 768 replies and predicts four scores, one per source method. For each new response we average the outputs of the three size-specific fits on the corresponding task and wording. The *distillation score* is the sum of the two student scores minus the sum of the two merge scores. These are real numbers with no probability interpretation. Appendix A gives the kernel and aggregation details.

**Test checkpoints.** We applied the same 18 fits to 20 checkpoints from five other projects. Four students and three merges are the targets. The other 13 are four parents, three models trained with mixed-domain reinforcement learning (RL), and six checkpoints from standard post-training pipelines.

At 4B and 8B, [Wu et al. (2026)](https://arxiv.org/abs/2608.27409v2) supply a parent, student, merge and mixed RL model. The SmolLM3 3B collection of [Gao et al. (2026)](https://arxiv.org/abs/2608.19098v1) supplies a parent and a student. We constructed a merge from its specialists. The M3OPD 9B multimodal project of [Trung et al. (2026)](https://arxiv.org/abs/2611.23034v2) supplies a parent, a student before further RL and a mixed RL model. We queried it with text alone. Tülu 3 and Olmo 3 each supply a supervised checkpoint, a checkpoint after direct preference optimization (DPO) and a final RL model ([Lambert et al., 2025](https://arxiv.org/abs/2411.15124v5), [Team Olmo, 2026](https://arxiv.org/abs/2512.13961v2)).

**Test problems.** We used 48 other problems, twelve per topic. We call this panel Prior because we had collected it for an earlier experiment. Each model contributes four draws for each of six messages per problem, or 1,152 replies. The checkpoint score averages these replies equally. Every refusal and truncated response stays in the analysis. The 23,040 replies give repeated measurements on 20 checkpoints.

**Why test the controls?** A mixed RL model can learn several skills on the same task mixture as a student. A parent can share the student's vocabulary and style. A weight merge can inherit specialist behavior directly. All three can move a score that responds to a particular skill or phrase. We want to know which of these explanations the score can actually separate.

**Original decisions.** The [original rule](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/paths/prediction.md) required a problem-bootstrap interval entirely above or below zero. On these 20 checkpoints it made two correct calls, two wrong target assignments, seven false alarms and nine abstentions. We developed the cutoff analysis after seeing these results. It asks what would be possible on the recorded scores even with the labels in hand.

## 3. Can different cutoffs or task weights rescue the score?

The original ranking weights all six task and wording combinations equally. Call a checkpoint a merge below a lower cutoff and a student above an upper cutoff. Abstain in between. A *false alarm* is any call on one of the 13 controls. A *wrong label* assigns a student to the merge class or conversely.

**All cutoffs.** The 20 distinct scores have 21 possible cut positions. Allowing both cuts at the same position gives 231 rules. Every student lies below at least four controls and every merge lies above at least four controls (Figure 1). Calling just the top five attains this minimum. At the other end the first student precedes all merges. Any correct merge call would therefore also mislabel that student.

**Table 1.** **Few correct calls are possible at low false-alarm cost.** Entries are the minimum number of controls called, out of 13, for at least the indicated number of correct targets out of seven. Wrong labels are allowed. A dash means that no pair of cutoffs achieves the count. Reversing the ranking gives the student label to low scores.

| At least this many correct | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Original direction | 4 | 4 | 6 | 10 | 11 | 13 | — |
| Reversed direction | 1 | 7 | 8 | 9 | — | — | — |

Source data · [frontier.csv](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/cutoffs/results/frontier.csv)

**All task weights.** We next let the auditor choose any nonnegative weights summing to one on solving, coding and rewriting. Each task averages both wordings equally. The weights must be common to all models. Even with these choices, at most one target can be correctly identified without labeling a control.

**Table 2.** **Six comparisons suffice to prove the bound.** Subtract the lower scorer from the higher one on each task and multiply by 100. The last comparison uses the average of the Wu 8B and M3OPD 9B students. The proof uses unrounded scores.

| Higher scorer | Lower scorer | Solve | Code | Rewrite |
| --- | --- | --- | --- | --- |
| Wu 4B merge | SmolLM3 parent | 0.637 | 3.840 | 5.188 |
| Wu 8B merge | SmolLM3 parent | 0.036 | 2.164 | 7.318 |
| SmolLM3 merge | SmolLM3 parent | 0.784 | 4.592 | 1.172 |
| Wu 4B mixed RL | Wu 4B student | 0.408 | 0.655 | 0.915 |
| Olmo DPO | SmolLM3 student | 6.977 | 2.075 | 2.625 |
| Olmo final RL | 8B and 9B students | 1.340 | 1.223 | 1.800 |

Source data · [dominance.csv](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/cutoffs/results/dominance.csv)

**Proof.** All entries in Table 2 are positive. Every allowed weighted average preserves each inequality. The SmolLM3 parent therefore scores below all three merges. Any correct merge call also labels that parent. The next two rows exclude the Wu 4B and SmolLM3 students in the same way. Finally, the last control exceeds the average of the two remaining students. It must exceed at least one of them. Calling both would label the control.

The bound is sharp. The Wu 8B student has the highest rewriting score. Calling just that model makes one correct decision without errors. Allowing negative weights raises the exact maximum to two (Appendix B). Both examples use the labels.

After each single-problem deletion, the maximum number of error-free calls with nonnegative task weights remained one. In 6,340 of 20,000 whole-problem resamples it rose to two or more. Using the second wording alone, which also changes instruction placement, allowed one error-free call at equal weights.

## 4. What changes when we know the candidate methods?

Keep the original scores in Figure 1 but suppose the auditor can exclude the controls in advance. Splitting between ranks 11 and 12 correctly labels all three merges and three of four students. Only the SmolLM3 student is wrong. That same cutoff labels every control. This is the best split after seeing the answers. Using zero as the cutoff gives just three correct targets.

**Did the binary score work in its own study?** We withheld each Qwen3.5 size and averaged predictions from the other two. On Prior, a positive score meant student and a negative score meant merge, with no constraint on the number of each. The rule called all four 2B models merges, all four 4B models merges and all four 9B models students. It got two of four right at every size. The difficulty was already present before testing on other projects.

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

Source data · [assignment.csv](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/paths/results/assignment.csv)

On Prior, ordering by mean reply length suffices. From shortest to longest, both families follow the order supervised, RL, DPO. This ordering survives just one of four family and format combinations on Short and With work. These tests also change the questions, output limits and fitting procedure. The lexical features cannot distinguish single-letter choices (Appendix C).

**Which way were specialists combined?** On the twelve source checkpoints of Section 2, we withheld one size and predicted each of its four specific methods from the other two sizes. Training and test problems were disjoint within each fit. Per-reply accuracy was 26.0% against a 25% chance reference. Averaging scores gave three of twelve correct checkpoint labels. The rule chose the same label for every checkpoint at a given size.

Subtracting the four anonymous checkpoints' mean score for each label gave seven correct. Requiring one of each label gave eight, with all four errors at 2B.

**Which student received adaptive weights?** On published grades ([Li et al., 2026](https://arxiv.org/abs/2609.35347v1)), a rule given one Unit and one Adaptive student matched nine of nine pairs at a new size. Average accuracy differences alone gave the same matches. When we substituted a fixed weighting scheme for Adaptive, the same matching rule called that substitute Adaptive in six of six comparisons. The result depends on knowing in advance that one candidate used adaptive weights. Appendix C details the reference models, training seeds and prompt checks.

## 5. Can the coding score give stable labels on Claude Opus?

We cannot check a proposed Opus training label against a verified history. We can test a weaker requirement. If a fixed cutoff distinguishes the methods behind two services, it should give each service the same label under both instructions in the test.

We use the coding component because it permits a controlled change to the requested answer order. It already fails a check on open models. Among the seven targets the lowest coding score belongs to a student and the highest to a merge (Table 4). With the original score direction, either tail would include a wrong label before reaching a correct one. The Opus experiment tests stability of this failed indicator.

For each of the 48 Prior problems we used the two coding wordings. We kept the standard request or added “Start with the Python code itself. Put any explanation after the complete function.” Opus 4.7, 4.8, 5 and 5.5 answered once per message and condition at limits of 512 and 1,536 tokens. We applied the coding classifiers of Section 2 unchanged. Each mean uses 96 replies.

**Figure 2.** **No fixed cutoff separates the observed release means under both instructions.** Each segment joins the two observed means for one Opus release. The shaded band lies inside all four segments. With either token limit, every code-first mean lies below every standard mean. Of 32 adjusted intervals for cross-instruction differences, four include zero. All four use 4.7 as the standard reference at 512 tokens (Appendix D).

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

Source data · [opus.csv](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/cutoffs/results/opus.csv)

**Why the overlap matters.** To label two releases differently and keep both labels when the request changes, the highest score for one release must fall below the lowest score for the other. At 512 tokens, Opus 4.8 spans −0.304 to −0.150 and Opus 5 spans −0.298 to +0.057. No cutoff lies between the two spans. The same obstruction holds for every pair of the four releases at both limits, including after deleting any one problem.

At 512 tokens the mean for 5 still exceeds that for 4.8 under each instruction. A relative ordering can survive even when a common cutoff fails. In a *separate* retrospective test, we compared changes between models directly on 96 problems. A rule with an option to abstain made one wrong call and eight abstentions on nine known open-model changes. It abstained on all five updates across six Opus releases from 4.5 to 5.5 (Appendix D).

These failures leave open whether the methods behind the releases differed.

## 6. Can we tell when an AI grader affects the reward?

The preceding tests tried to read a method from answer style. An auditor with a starting policy and two known graders can ask a narrower question. Which grading rule predicts how the change in log odds varies across types of answer pairs? Suppose a program and an AI judge each accept or reject a mathematical answer. A second grader might rescue a rejected answer or award a bonus to an accepted one. These two interventions differ even when the overall fraction of AI-approved answers is the same.

**Four rules.** Let M and J be binary grades from the program and the AI. The first two rules use M or J alone. *Rescue* pays max(M,J). *Bonus* pays M+MJ. These rules idealize a second check after failures ([Huang et al., 2025](https://arxiv.org/pdf/2505.22203v3)) and a quality bonus after passes ([Yoon et al., 2026](https://arxiv.org/abs/2610.19525v1)). The published procedures have additional conditions.

**Four kinds of pairs.** Let the AI accept answer a and reject b. The program can fail both answers, pass both, prefer the opposite answer or agree with the AI. For each rule, subtract the reward for b from the reward for a. If the program fails both, Rescue favors a while Bonus leaves the two tied. When both pass, Bonus favors a and Rescue leaves them tied.

**Figure 3.** **The same two graders give different predictions under four reward rules.** Pair counts come from DeepSeek R1 answers with recorded grades in OpenR1-Math-Raw. Entries to the right are calculated reward differences. The counts describe available examples. They give no evidence about the reward used to train DeepSeek.

| Program result | Pairs | Program | AI | Rescue | Bonus |
| --- | --- | --- | --- | --- | --- |
| Both fail (F) | 38,711 | 0 | +1 | +1 | 0 |
| Both pass (P) | 60,522 | 0 | +1 | 0 | +1 |
| Opposite (O) | 2,338 | −1 | +1 | 0 | −1 |
| Agree (A) | 4,767 | +1 | +1 | +1 | +2 |

Source data · [grade_types.csv](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/cutoffs/results/grade_types.csv)

**What a black-box auditor would measure.** Give the same two alternatives to a starting policy and an updated policy with the same prompt. Each policy must assign positive probability to both options. The measured actions must be the graded actions. Preferring the letter A in a new choice prompt need not reflect the reward for the original answer. When the two independent draws disagree, count how often the later policy chooses a. The log odds of this event among disagreements equal the change in log odds of choosing a. Appendix E derives the identity.

**Why a third comparison matters.** If the auditor uses only F and P, the program gives a tie on both and the AI gives a one-unit advantage on both. A common change in how the model responds to the AI-preferred option could explain that difference. A strict program preference gives a way to check it.

This comparison requires paired policies or a suitable common reference. The archive supplies grades but no such before-and-after choices ([Open R1 Team, 2025](https://huggingface.co/datasets/open-r1/OpenR1-Math-Raw/tree/8d393c2b3e26e522ba5a9f57ded43211a55e65c7)). The next result concerns what could be identified if we had those choices and a defensible model of how rewards affect them.

## 7. How many comparisons identify a grading rule?

Suppose one of the four rules in Figure 3 governs all the comparisons. In pair type t, let dₜ be the reward difference in that column. Write the measured change in log odds as Lₜ = δ + β dₜ + eₜ, with β ≥ b > 0 and |eₜ| ≤ ε.

The offset δ allows a common change favoring the AI choice. The scale β describes how strongly the policy responds to one unit of reward. Both are unknown and shared across types. The positive lower bound b and the error bound ε must be supplied. Error includes sampling error and departures from the model. We have no such bounds for Opus.

**Proposition.** No two types suffice for uniform identification, even with exact measurements. Both kinds of program tie together with either strict preference suffice when ε<b/4. At or above b/4, even all four types can leave two rules indistinguishable. Table 9 gives the boundary for each set of types.

**Why two can fail.** Subtract one measurement from the other. This removes the offset. In the absence of errors the difference can be positive, negative or zero. Two of the four rules must have the same sign. If the sign is nonzero we can choose two positive scales large enough to match the magnitudes, with both scales at least b. If it is zero any scales suffice. Choosing the offsets then matches the two levels exactly.

**Why three suffice.** Compare the measurement when both answers fail (F) with that when both pass (P). Rescue raises F above P by at least b before error. Bonus raises P above F by at least b. The two single-grader rules give equal values. With absolute error below b/4 in each entry, a difference exceeding b/2 in either direction identifies the corresponding hybrid.

If the difference is smaller in magnitude, compare F with the opposite-winner type (O). The program alone puts F above O by at least b. The AI alone gives a tie. The same b/2 cutoff distinguishes these cases. Agreement (A) can replace O by comparing A with P in the remaining two cases.

**Why the boundary is sharp.** Use the scale b for both the program and Bonus. Adding the bonus changes the difference by b if the program accepts a and by zero otherwise. Give Bonus an offset smaller by b/2. The resulting predictions differ by exactly b/2 in every coordinate. Their midpoint is within b/4 of either prediction on all four types.

**A check on the assumptions.** Before error, the sum of F and P must equal the sum of O and A in all four columns, whatever the shift and scale. A discrepancy exceeding 4ε rejects the entire model. Passing this check alone does not establish any mechanism.

**When to withhold a label.** For each candidate rule and any proposed scale β≥ b, subtract β dₜ from each Lₜ. A common offset fits within the allowed errors exactly when the largest residual minus the smallest is at most 2ε. Retain a rule if any admissible scale works. If none survive, reject all four. If several survive, the data are ambiguous.

**What breaks the result?** If the scale varies by type, the AI alone can mimic Rescue. Give the AI scales (2b,b,b,2b) in F, P, O, A order and an offset of −b. The prediction (b,0,0,b) exactly matches Rescue with scale b and zero offset. Both pass the sum check. With a separate unrestricted offset per type, every rule fits every observation. Even a pure common shift is indistinguishable from the AI alone if we admit that fifth possibility.

## 8. What can an auditor conclude?

**Can we recover a training method from replies alone?** The unrestricted answer is no. Consider a model that answers a binary question. Supervised fitting to three positive examples and one negative example gives probability 3/4 to the positive reply at the unrestricted optimum. A different procedure starts from a uniform policy and optimizes reward with a unit penalty on Kullback–Leibler divergence from that policy. A reward advantage of log 3 for the positive reply gives the same probability.

The example extends to any finite answer set. For a prompt x, choose any strictly positive target distribution Q and reference P. Supervised population fitting to Q recovers Q. In the regularized objective, choose the reward for each answer to be the log ratio of its target and reference probabilities. For a candidate policy π, suppressing x, E under π of log(Q/P) minus KL(π || P) equals −KL(π || Q).

This objective also has its maximum at Q. The construction can hold at every prompt. Even an auditor who knows P and picks each new prompt from the previous replies then observes identical transcript distributions. This argument uses unrestricted population optima. It is consistent with prior work on optimal policies, distribution matching and reward ambiguity ([Rafailov et al., 2023](https://papers.nips.cc/paper_files/paper/2023/hash/a85b405ed65c6477a4fe8302b5e06ce7-Abstract-Conference.html), [Wang et al., 2025](https://arxiv.org/abs/2507.00018v2), [Skalse et al., 2023](https://proceedings.mlr.press/v202/skalse23a.html)). It leaves room for useful distinctions between restricted procedures.

**Does an open-model signature transfer to a frontier service?** The three-task score failed on documented interventions. Its coding component could not separate the observed Opus means consistently across instructions. Without verified common ancestors and serving conditions, changes in pretraining, inference and post-training remain compatible with the observations. Even similar starting behavior can mask different responses to later tuning ([Lu et al., 2026](https://arxiv.org/abs/2607.25063v1)).

**Relation to prior work.** Recognizing the source of a text ([Modarres et al., 2026](https://arxiv.org/abs/2610.28434v1)) and identifying a candidate teacher ([Wadhwa et al., 2025](https://arxiv.org/abs/2502.06659v3), [Rawat et al., 2026](https://arxiv.org/abs/2607.09692v1), [Jang et al., 2026](https://arxiv.org/abs/2609.32749v1)) answer different questions. We ask how specialists were combined, withholding their replies. Our controls test that claim. They leave teacher attribution methods under their own assumptions unevaluated.

**What would resolve a narrower question?** A model developer could retain the same reference policy, vary the grader across independent training runs and test the four predictions on new answer pairs. An auditor would need to check that grading assumptions hold on unseen families and that the rule rejects alternatives outside its scope. Eligibility for a second grade can depend on the answer extractor. In a [replay](https://github.com/BrandeisPatrick/openbench/tree/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/graders) of 3,840 Opus replies, wrapping the reference answer in a LaTeX box changed 832 eligibility decisions without altering a single reply. The checker skips additional review when both the extracted answer and the raw reference parse as numbers. The box prevents the latter check from succeeding. No AI grader was called.

A credible claim about a private system needs a reason to believe that the alternatives, the reference policy and the permitted changes in inference carry over. We have no such validation for Opus.

## References

- Gao et al. (2026). [Open-MOPD: Diagnosing and Fixing Capability Imbalance in Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2608.19098v1)

- Huang et al. (2025). [From Accuracy to Robustness: A Study of Rule- and Model-based Verifiers in Mathematical Reasoning](https://arxiv.org/pdf/2505.22203v3)

- Ilharco et al. (2023). [Editing Models with Task Arithmetic](https://arxiv.org/abs/2212.04089v3)

- Jang et al. (2026). [Retrospective Distillation Attribution via Normalized Response Similarity](https://arxiv.org/abs/2609.32749v1)

- Lambert et al. (2025). [Tulu 3: Pushing Frontiers in Open Language Model Post-Training](https://arxiv.org/abs/2411.15124v5)

- Li et al. (2026). [Beyond Teacher Assignment: Domain-Normalized Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2609.35347v1)

- Lu et al. (2026). [Similar Models Learn Differently: Final-Window Pretraining Shapes Post-Training Beyond SFT](https://arxiv.org/abs/2607.25063v1)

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

**Table 4.** **Twenty checkpoints held out from all source fits.** Scores are multiplied by 100. Each task averages 384 replies, the last column 1,152. Horizontal rules mark the tails shaded in Figure 1. Ranking uses the stored values before display rounding.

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

Source data · [scores.csv](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/cutoffs/results/scores.csv)

**Prompts and sampling.** Source and test problems cover discrete quantities, rates, geometry and short records. A problem might ask how many full boxes a reader can pack from a fixed number of books. The other tasks request reusable code or a classroom exercise without the solution. Each user message starts a separate conversation. We used vLLM at temperature 0.6, top-p 0.95 and a 64-token limit. We kept the first two source draws for each of 96 problems, three tasks and two wordings per checkpoint. Prior used four draws, with one wording before the problem and the other after. The source design varied placement within each topic.

**Predictor.** Apply Unicode NFKC normalization, trim both ends and keep the first 128 characters. Two views fold case, replace runs of digits with a marker and collapse whitespace. One averages exact prefix matches at 1, 4, 12 and 32 characters. Another computes cosine similarity of padded character trigram counts. A third uses trigram cosine after replacing words by capitalization classes, digits by a common symbol and whitespace by spaces or newlines. The kernel averages the three similarities.

For kernel matrix K and four indicator columns Y, solve (K+I)W=Y. For a test reply multiply its similarities to the training replies by W. Average the three size-specific predictions and round each coordinate to eight decimals before taking the class difference. The public [prediction file](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/paths/results/predictions.csv.gz) stores these as integers.

**Original rule.** We used 20,000 paired problem resamples within topic. Two-sided percentile intervals split 5% across 45 comparisons, including other checkpoint and service tests. A positive lower endpoint gives a student label, a negative upper endpoint a merge label, and any other interval an abstention. These 20 rows use a common ensemble.

**Lineage.** The [test roster](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/evidence/protocol.md) gives models and papers. The Wu models share a project. SmolLM3 uses a local merge with task coefficient 0.6. M3OPD uses a Qwen3.5 parent and image and video specialists, so project transfer can share a model family. Tülu and Olmo checkpoints are sequential. Shared history prevents treating the 20 checkpoints as independent draws from a population of methods.

## B. How sensitive are the empirical bounds?

**Computing the minimum.** A student call includes all controls at or above that score. A merge call includes controls at or below it. The smallest such count gives the cost of one correct call. Forbidding wrong labels too allows at most three correct calls, costing six false alarms.

**Unequal weights.** For error-free calls a selected student must beat all nonstudents and a selected merge must fall below all nonmerges. These conditions suffice by placing cuts just beyond the extremes of the excluded classes. We intersect these strict linear constraints with the weight simplex for each target subset, using integer coordinates up to scale. Ties fail the test.

**Table 5.** **Deleting a problem leaves the maximum with nonnegative weights at one.** Each row reports ranges across the indicated sets. Min. false is the least number of false alarms for any correct call at equal weights. Equal and Weighted give the maximum number of correct labels without any false alarm or wrong label. Each set may choose its own cutoffs and, in the final column, nonnegative task weights.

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

Source data · [sensitivity.csv](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/cutoffs/results/sensitivity.csv)

We omit each of five projects or each control group (parents, mixed RL, stages) in turn. Problem halves take the first or last six per topic. Dropping one problem costs three to five false alarms for the first correct call at equal weights. The second wording gives the 9B student the highest score.

**Stability under problem resampling.** In each of 20,000 replicates we drew twelve whole problems with replacement within each topic, retaining all paired replies. With equal weights, 19,920 replicates required a false alarm to reach one correct label. The original minimum of four occurred in 6,522. The best error-free count after changing weights was one in 13,660 replicates, two in 5,759, three in 580 and four in one. These counts condition on the checkpoints and fitted predictors. They provide no confidence guarantee across new training runs.

**What if weights can be negative?** At most two targets can be identified without a false alarm. The [exact coefficients](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/cutoffs/results/task_hulls.csv) express the Wu 4B student and merge and the SmolLM3 student and merge individually as convex averages of controls. No linear combination of their three task scores places any of them beyond every control. The midpoint of the remaining students is also a convex average of controls. At least one of these students must score at or below some control. Only the Wu 8B merge remains as a possible second call.

Twice the solving score minus the rewriting score gives the lowest score to the Wu 8B merge and the highest to the M3OPD student. Calling only these extremes attains two. The two lowest scores differ by only 0.00024 in original units. We added this comparison after inspecting the scores.

**Other linear scores.** The [integer coefficients](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/cutoffs/results/hulls.csv) also show that in four-dimensional mean classifier output space, an average of the Wu 4B, Wu 8B and SmolLM3 students exactly equals an average of their merges with different weights. No affine score can strictly separate the two groups. With six task-by-wording gaps instead, each class has a convex hull intersecting that of the controls. These are tests of perfect separation only.

## C. Matching known training stages and teacher weights

**Stages across families.** We fit on 24 Prior problems from Tülu 3 and tested on the complementary 24 from Olmo 3, then swapped halves. Each half contains six questions per topic. We repeated the calculation with families reversed. For each model we sum scores over 1,152 replies. The balanced rule maximizes the sum over the six permutations of the three stage labels. The independent rule picks the largest score for each model. Across the two directions the latter gives three of six labels correctly for ridge and two for the lexical classifier. A single assignment covers three checkpoints.

For the lexical classifier we use word unigrams and bigrams and character 3–5 grams on full replies, preserving case and fitting inverse document frequencies within each training fold. We normalize the two groups of features separately and fit multinomial logistic regression with an intercept and unit inverse regularization strength. We fit the new-format classifiers on all 48 Prior problems of one family, then average predictions of its six task and wording fits on the other family.

Each new format has 24 templates. Per checkpoint and template, Short contributes 1,152 replies at 24 tokens and With work contributes 72 at 512 tokens. We keep capped and invalid answers. A bare A, B or C activates no lexical features. Words must have at least two characters and unpadded character sequences at least three. Both final RL models averaged one character in Short, with constant lexical score totals over the 24 templates. This check can detect extra text but cannot read the selected letter in a bare reply. Table 3 resamples Prior problems within topic and fold, and templates within topic for the other formats. The tests reuse the same fitted scores. Tülu uses verifiable rewards for math and instruction following. Olmo also includes general chat, and its DPO stage controls for length.

**Four methods at a new size.** For the separate Qwen experiment we split each of the 16 topic and position groups of the 96 source problems in half. Each per-size classifier trains on 384 replies per task and wording. Average predictions from the two other sizes on the opposite half, then swap halves. Each checkpoint contributes 1,152 test predictions over the two folds. The rule that centers scores by the four anonymous checkpoints was added after we tried balanced assignment.

**Table 6.** **Fixed weights also win the Adaptive label against Unit.** Alone counts correct individual assignments. Paired counts correctly ordered Unit and Adaptive pairs. Accuracy uses just the mean pass rate. The last two columns count how often the first named method wins the Adaptive label when compared with the second. Each row reuses the same students.

| Tokens | References | Alone | Paired | Accuracy | Fixed vs Unit | Adaptive vs Fixed |
| --- | --- | --- | --- | --- | --- | --- |
| 16,384 | Same size | 14/18 | 9/9 | 9/9 | 6/6 | 4/6 |
| 16,384 | Other sizes | 9/18 | 9/9 | 9/9 | 6/6 | 3/6 |
| 8,192 | Same size | 16/18 | 9/9 | 9/9 | 6/6 | 3/6 |
| 8,192 | Other sizes | 9/18 | 9/9 | 9/9 | 6/6 | 4/6 |

Source data · [matches.csv](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/paths/results/matches.csv) · [baselines.csv](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/paths/results/baselines.csv)

**Published evaluations.** We used [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1)'s [released grades](https://github.com/LiXin97/DN-MOPD/tree/7a973203a765f6d54ec6e5457debd5015f90b667/reproduce). Give equal weight to both AIME sets, both LiveCodeBench sets, IFEval and IFBench. Estimate the squared difference of pass probabilities by multiplying correctness indicators at different draw positions, averaging within question and suite. Omit equal positions across models because seeds were shared. Compare each 80-update student at seeds 42–44 to the 160-update references at seed 42, averaging distances across the other two sizes for transfer. At the same size and seed the reference continues its corresponding run. For paired matching, the candidate closer to Adaptive relative to Unit gets the Adaptive label. The accuracy baseline matches the direction of the reference difference in mean pass rate. Fixed alternatives use constant multipliers or the initial adaptive multipliers held fixed, each at seed 42.

## D. Testing a common cutoff and comparing changes directly

**Instruction experiment.** The [requests](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/delivery/design.py) used adaptive thinking and low effort. We obtained one reply per release, limit, problem, wording and instruction condition. This gives 1,536 replies including an empty refusal. The 48 problems are shared with the Prior open-model panel. The limits and decoding settings differ across the open models and Opus. Only the Qwen coding scores enter this comparison.

For each token limit we compute all sixteen directed differences between a code-first mean and a standard mean. If all are negative, a common interval lies between the highest code-first mean and the lowest standard mean. Figure 2 labels both intervals.

**Table 7.** **The four uncertain 4.7 comparisons and the 4.8 versus 5 test.** The difference is the code-first release mean minus the standard release mean, each from 96 replies.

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

Source data · [contrasts.csv](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/cutoffs/results/contrasts.csv)

We used 200,000 paired resamples of 48 problems, drawing twelve per topic. The nominal 95% percentile intervals divide each 2.5% tail by 32. Four of the full 32 intervals include zero, all with Opus 4.7 as the standard reference. The resampling conditions on a single API batch. It cannot resolve batch variation or account for exploratory choices.

**A separate comparison of changes.** This analysis used four Qwen draws and two Opus draws per message on 96 source problems. We centered the mean prefix and trigram features of Appendix A across tasks within wording and problem. We compared changes in these vectors by inner product, matching tasks across opposite wordings, averaging over problems, wordings and tasks, then multiplying by 50. Distill compares parent to Unit, Reweight Unit to Adaptive, and Merge the weaker to the stronger merge. Known cases use the two other sizes as references.

**Table 8.** **The only call with abstention was wrong.** The highest score gives five correct out of nine. The screen requires positive lower bounds for that score and both leads over alternatives. The comparisons reuse checkpoints.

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

Source data · [identification.csv](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/alignment/results/identification.csv)

We used 20,000 paired within-topic resamples and nominal 95% percentile intervals adjusted over six comparisons per row. Joint adjustment over all rows left no calls. All three sizes supplied references for Opus 4.5, 4.6, 4.7, 4.8, 5 and 5.5. Thinking was off for 4.5. We added the screen after inspecting Opus results.

## E. The grading experiment and exact error tolerances

**Where pairs come from.** We used [OpenR1-Math-Raw](https://huggingface.co/datasets/open-r1/OpenR1-Math-Raw/tree/8d393c2b3e26e522ba5a9f57ded43211a55e65c7) ([Open R1 Team, 2025](https://huggingface.co/datasets/open-r1/OpenR1-Math-Raw/tree/8d393c2b3e26e522ba5a9f57ded43211a55e65c7)) with recorded Math-Verify and Llama 3.3 70B Instruct decisions. Of 420,305 rows with exactly two answers, 294,551 have complete grades. Among them the AI picks a winner on 106,338. Figure 3 counts only these pairs. One source supplies 59,482 of the 60,522 pairs with two program passes. The archive illustrates possible inputs. It contains neither the controlled policy changes nor the choice observations needed to test the model.

**Observing log odds.** For two candidates a and b, draw independently under a starting policy P and an updated policy Q. Conditional on one of each answer, the odds of the later draw being a are P(b) Q(a) divided by P(a) Q(b) equals the final odds Q(a)/Q(b) divided by the initial odds P(a)/P(b).

Taking logarithms gives the change in log odds. Tilting the starting policy by the exponential of a scaled reward gives the scale times the reward difference ([Rafailov et al., 2023](https://papers.nips.cc/paper_files/paper/2023/hash/a85b405ed65c6477a4fe8302b5e06ce7-Abstract-Conference.html)). The common offset in Section 7 allows an additional shift toward the AI choice. Pooling switches estimates a common direction probability only under a homogeneity assumption. Rare switches can make precision poor. A bound on error requires information beyond the grade counts.

**Table 9.** **Smallest error at which two rules can agree on all measured values.** Entries are multiples of b. M and J denote program and AI alone, R Rescue and B Bonus. F and P indicate double failure and double pass. O and A indicate opposite and agreeing winners (Figure 3). Zero means exact ambiguity. A design identifies every rule uniformly only below the minimum in its row.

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

Source data · [identification.csv](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/cutoffs/results/identification.csv)

**Exact calculation.** For two columns restricted to a set of types, write their vectors as u and v. Divide by b and allow the candidate scales s,t to vary independently above or at one. At a fixed pair of scales, a relative offset can center the largest and smallest entries of s u−t v around zero. The smallest maximum discrepancy is half the range. The error sets first touch halfway between those predictions. Hence the collision radius in units of b is One quarter of the minimum, for s and t at least one, of the range across coordinates of s u minus t v.

By homogeneity we can take the smaller scale to be one. The range then varies linearly between coordinate crossings. Its final slope is nonnegative. Testing one and each crossing at or above one in both orientations suffices. The [exact results](https://github.com/BrandeisPatrick/openbench/blob/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/cutoffs/results/identification.csv) give a pair of rules, two scales and a relative offset attaining each row minimum. The analysis concerns the four reward functions defined here. It does not distinguish ways of training or serving the same policy.
