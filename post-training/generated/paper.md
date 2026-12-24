# Do Behavioral Fingerprints Identify Post-Training Methods?

OpenBench · Working paper · December 2026 · [PDF](../paper.pdf) · [Data and code](https://github.com/BrandeisPatrick/openbench/tree/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths)

## Abstract

Can we identify a post-training method from a model's replies? We compared two weight merges and two distillation recipes for combining Qwen3.5 specialists at 2B, 4B and 9B. We trained classifiers on two sizes using the first 128 characters of each reply. At each held-out size, they assigned the same recipe to all four checkpoints. From one problem to 96, the number of correct recipe labels stayed near the chance expectation of three out of twelve. With 96 problems, subtracting each recipe's mean score across the four anonymous checkpoints per size gave seven correct. Requiring each recipe exactly once gave eight. On 48 separate coding problems, we identified four Claude Opus releases from reply openings with 80.5% accuracy. Asking for code first cut accuracy to 28.1% and reversed a proposed training indicator for Opus 5. Selecting among existing models can also mimic a training signature. A retrospective test of routing the four releases among three unchanged reply distributions per prompt crossed its nominal threshold under independent sampling. Counting only independent batches left too few observations to decide. The Opus training recipes remain unknown.

## 1. What would count as recovering a training method?

A new release begins its answers with code. Did its developer reward brevity, change the starting model, or ask the same model to respond differently? To attribute a change to training, a useful fingerprint must follow the intervention across new checkpoints and survive changes in how we ask the question.

**Figure 1.** **The same questions support different predictions.** Four-way accuracy on 96 problems. Each task contributes one third of 4,608 Opus replies or 13,824 Qwen replies. The two Qwen rows score the same replies with a classifier trained at that size or the average of two trained at other sizes.

| Target | Correct | Total | All | Solve | Code | Rewrite |
| --- | --- | --- | --- | --- | --- | --- |
| Opus release | 3265 | 4608 | 70.9% | 83.1% | 80.9% | 48.5% |
| Qwen recipe, seen size | 4051 | 13824 | 29.3% | 27.4% | 32.9% | 27.6% |
| Qwen recipe, new size | 3601 | 13824 | 26.0% | 26.8% | 25.6% | 25.7% |

Source data · [classification.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/classification.csv)

Moving to an unfamiliar Qwen size reduces per-reply accuracy from 29.3% to 26.0%. What if we ask for the size instead? Averaging classifier scores identifies the size of all twelve checkpoints when the classifier has never seen the target recipe. When the size is unseen, it identifies only three of the twelve recipe labels.

Opus provides context. Its four releases differ more in our text features than the four recipes within Qwen, with a mean pairwise distance of 62.63 versus 5.97. Generation settings also differ. We therefore ask a narrower question. If changing which model answers can imitate a training effect, can we rule out a system that simply routes four releases among three unchanged sources of replies?

## 2. A controlled comparison on identical questions

We use the checkpoints of [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1) so that we can withhold a training label and then verify the prediction. At each of three Qwen3.5 sizes (2B, 4B and 9B parameters), a common parent produced three specialists in mathematics, code and instruction following. Four ways to combine them give us twelve labeled checkpoints.

**Two weight merges.** Let P denote the parent and Tⱼ a specialist, with parameters in the same coordinates. We construct *Mean* by averaging the three specialists. We construct *Sum* by adding all three specialist changes to the parent ([Ilharco et al., 2023](https://arxiv.org/abs/2212.04089v3)). Both lie on the line

M(a) = P + a times the sum over specialists j of (Tⱼ − P). The coefficient is one third for Mean and one for Sum.

The line is in parameter space. How text changes along it is an empirical question.

**Two distilled students.** In both arms the student generates answers and receives token-level feedback from the specialist assigned to the training domain. *Unit* gives each domain unit weight. *Adaptive* rescales the feedback using its dispersion within each domain and batch. We use the checkpoints at 80 updates, holding the parent, teachers, training prompts and seed fixed within size. [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1) report that suitable fixed weights can achieve similar benchmark gains. We return to that alternative in Appendix D.

**The matched observations.** We asked each checkpoint and four Opus releases (4.7, 4.8, 5 and 5.5) to solve, write code for and rewrite each of 96 elementary quantitative problems. Each task had two instructions. We balanced whether they appeared before or after the problem. This gives 576 user messages per model. We retain the first two draws for each, including refusals, incomplete answers and format errors. Only visible text enters the prediction. The open models and API used different generation settings (Appendix A).

**One predictor per task and wording.** We use kernel ridge regression with four indicator targets. The kernel averages prefix matches and two character trigram similarities on the first 128 characters. For training kernel matrix K and label matrix Y, the coefficient matrix solves

(K + I) W = Y. Each test answer receives one score per label by taking its kernel similarities to the training examples times W.

A test opening receives a vector of four scores by multiplying its similarities to training openings by W. These scores need not sum to one. We never supply the correct label, question identifier, teacher answer or token count at prediction time.

**Two distinct holdouts.** Each fit uses 48 questions and predicts the other 48. We swap the halves and combine the predictions. Each question stays together across models and tasks. In the *seen-size* condition the classifier has seen the same checkpoints answering different questions. At a *new size* we average predictions from the two other sizes. Those fits have seen the procedures on different parents with different specialists. Using one other size at a time gives 25.5% across the six ordered comparisons. To predict size instead, we average three three-way classifiers trained on the three other recipes. They identify size in 58.4% of replies against a one-third chance reference. The sizes differ in their parent and specialist pool. We cannot isolate the effect of parameter count.

This is a retrospective study. We had analyzed these replies for other purposes before fixing the classifiers. The questions are held out from each fit. They were already familiar to the investigators.

## 3. How much do we gain by comparing checkpoints together?

When we leave out a size, the classifier predicts a single recipe for every checkpoint of that size. Every 2B checkpoint is called Sum, every 4B checkpoint Mean, and every 9B checkpoint Unit. Yet the other scores contain useful information.

**Figure 2.** **Four labels collapse to one at each unseen size.** Each entry is 100 times the mean ridge score over 1,152 replies. Filled cells show separate decisions. Outlines show the best assignment using each label once, calculated before rounding for display.

| Size | True | Mean | Sum | Unit | Adaptive | Alone | One each |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2B | Mean | 23.62 | 27.72 | 22.32 | 22.00 | Sum | Sum |
| 2B | Sum | 23.46 | 27.18 | 22.95 | 22.89 | Sum | Adaptive |
| 2B | Unit | 23.71 | 26.83 | 22.61 | 22.24 | Sum | Mean |
| 2B | Adaptive | 23.73 | 26.71 | 22.98 | 22.84 | Sum | Unit |
| 4B | Mean | 27.26 | 19.52 | 25.79 | 23.39 | Mean | Mean |
| 4B | Sum | 26.88 | 20.98 | 23.62 | 21.77 | Mean | Sum |
| 4B | Unit | 27.02 | 19.95 | 25.76 | 23.33 | Mean | Unit |
| 4B | Adaptive | 26.56 | 20.67 | 25.27 | 23.46 | Mean | Adaptive |
| 9B | Mean | 26.51 | 17.37 | 27.60 | 24.99 | Unit | Mean |
| 9B | Sum | 25.47 | 18.22 | 26.99 | 25.89 | Unit | Sum |
| 9B | Unit | 25.97 | 17.45 | 27.32 | 25.69 | Unit | Unit |
| 9B | Adaptive | 26.00 | 17.62 | 27.12 | 25.58 | Unit | Adaptive |

Source data · [crossfit.csv.gz](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/crossfit.csv.gz) · [classification.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/classification.csv)

**Three decisions from the same scores.** The separate rule picks the largest entry per row. The centered rule subtracts each column's mean over the four anonymous checkpoints, then picks the largest entry per row. The balanced rule requires each recipe exactly once and maximizes the sum over the four selected entries. Common column offsets cancel in the balanced rule. At 4B the correct match beats the next best by 0.22 on this scale before rounding the entries.

**Figure 3.** **More questions help when we compare checkpoints together.** Mean number of correct labels out of twelve over 4,096 nested subsets of the initial problems, keeping fitted predictions fixed. Each problem adds twelve replies per checkpoint. Horizontal steps index the five tested budgets. Chance gives three correct in expectation.

| Size | Problems | Separate | Centered | Balanced |
| --- | --- | --- | --- | --- |
| Seen | 1 | 4.60 | 5.70 | 5.50 |
| Seen | 4 | 5.95 | 7.41 | 7.89 |
| Seen | 16 | 7.44 | 8.87 | 10.02 |
| Seen | 48 | 7.87 | 9.66 | 11.51 |
| Seen | 96 | 8.00 | 10.00 | 12.00 |
| New | 1 | 3.04 | 3.88 | 3.58 |
| New | 4 | 3.15 | 4.41 | 4.29 |
| New | 16 | 3.06 | 5.25 | 5.24 |
| New | 48 | 3.00 | 5.94 | 6.34 |
| New | 96 | 3.00 | 7.00 | 8.00 |

Source data · [budget.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/budget.csv)

At a new size the three rules gave 3/12, 7/12 and 8/12 with all 96 problems. We tried centering after seeing the balanced results. Balanced matching gave 3/12 and 8/12 on the two fixed halves. At 9B the correct match won only 43.2% of problem resamples (Appendix B).

## 4. Does the signal travel to another training project?

The strongest result for a new family came from matching three stages of training. Given one checkpoint from supervised fine-tuning (SFT), one after direct preference optimization (DPO) and one after final reinforcement learning (RL), a classifier trained on Tülu 3 matched all three Olmo 3 checkpoints. The reverse match also worked. Neither test required teacher responses.

**A length-only comparison.** The shortest answers on average came from SFT, the longest from DPO, and the final RL stage lay between them. Sorting by character length gave every match correctly on both halves of the 48 earlier questions (Prior). This establishes that length suffices for the match. Which features the classifiers used remains open. Without the one-of-each constraint, the ridge classifier labeled all three Tülu checkpoints SFT. The lexical classifier, a logistic regression on word and character frequencies, did the same.

**Table 1.** **Independent and balanced decisions on the Prior panel.** Each task has three labels. Familiar and Transfer are accuracies per reply, with a one-third chance reference. The last two columns count transferred labels after averaging 1,152 replies per checkpoint. The lexical classifier uses all visible text. The two specialist settings differ only in the choice of merge in the Qwen3.5 collection.

| Labels | Rule | Familiar | Transfer | Separate | Balanced |
| --- | --- | --- | --- | --- | --- |
| Training stage | Ridge | 62.1% | 37.2% | 3/6 | 6/6 |
| Training stage | Lexical | 60.9% | 38.5% | 2/6 | 6/6 |
| Specialists, Mean | Ridge | 37.6% | 33.3% | 6/18 | 6/18 |
| Specialists, Mean | Lexical | 36.8% | 33.2% | 6/18 | 7/18 |
| Specialists, Sum | Ridge | 40.6% | 33.8% | 6/18 | 8/18 |
| Specialists, Sum | Lexical | 39.3% | 34.0% | 6/18 | 8/18 |
| Mixed RL / student | Ridge | 41.7% | 34.6% | 4/9 | 7/9 |
| Mixed RL / student | Lexical | 38.9% | 33.9% | 3/9 | 7/9 |

Source data · [alternatives.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/alternatives.csv)

**A change of format.** We applied the two stage classifiers to new questions organized in 24 templates. One format requested a short choice and another allowed the model to show its work. All eight combinations of classifier, transfer direction and format still came with one of each stage. Only one recovered the full assignment (Appendix C). The formats also changed the answer length limit.

**Specialist integration.** We classified the parent, a merge and a distilled student while holding out an entire project ([Wu et al., 2026](https://arxiv.org/abs/2608.27409v2), [Gao et al., 2026](https://arxiv.org/abs/2608.19098v1), [Li et al., 2026](https://arxiv.org/abs/2609.35347v1)). The ridge rule identified six of eighteen checkpoints independently with either choice of Qwen3.5 merge. In a separate comparison of a parent, a model trained jointly by RL on mixed domains and a distilled student, both classifiers achieved perfect balanced matches between the two sizes in [Wu et al. (2026)](https://arxiv.org/abs/2608.27409v2). Each got only one of three labels right in the multimodal project of [Trung et al. (2026)](https://arxiv.org/abs/2611.23034v2), evaluated here on text alone.

These are small sets of training histories. Repeated replies let us estimate how each checkpoint behaves on these problems. They add no independent examples of a training method. In particular, a stable ordering within a project can be useful for comparing candidates while failing on a new project.

## 5. Can a third checkpoint reveal the method?

A second approach uses the order of the changes. Consider a parent A, intermediate checkpoint B and endpoint C. If training has its largest effect early, B should be closer to C. For a merge at one third of the final strength, we expect B closer to A if the effect is roughly linear. This prediction was recorded before computing the three-checkpoint scores, using previously studied outputs.

For each prompt let D(A,B) be 100 times the squared distance between mean opening features. We average equally over prompts. Our timing score F=D(A,B)−D(B,C) is positive when the earlier change is larger. The merge path runs from the parent through Mean to Sum. The two student paths go through 80 and 160 updates of the same rule.

**Figure 4.** **The timing test failed on the 2B Unit path.** Circles give F on the 96 initial problems. Bars show nominal 95% bootstrap intervals adjusted over nine paths. Diamonds use the Prior panel. The 2B Unit interval is [−0.61,2.42]. Both panels use four draws per prompt.

| Path | Size | Initial | Lower | Upper | Prior |
| --- | --- | --- | --- | --- | --- |
| Merge | 2B | −3.86 | −6.42 | −1.46 | −16.40 |
| Merge | 4B | −20.14 | −24.31 | −16.01 | −7.23 |
| Merge | 9B | −5.64 | −7.70 | −3.67 | −4.93 |
| Unit | 2B | +0.93 | −0.61 | +2.42 | −1.05 |
| Unit | 4B | +4.87 | +2.77 | +6.91 | +6.66 |
| Unit | 9B | +2.43 | +0.79 | +4.35 | +1.87 |
| Adaptive | 2B | +3.98 | +1.96 | +5.96 | +4.76 |
| Adaptive | 4B | +8.63 | +6.32 | +10.98 | +8.73 |
| Adaptive | 9B | +2.83 | +1.14 | +4.73 | +2.53 |

Source data · [timing.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/timing.csv)

All nine initial signs agreed with our predictions. We also required all nine adjusted intervals to exclude zero and all nine signs to persist on Prior. Only eight met each condition. Averaging question-level estimates equally over six published benchmarks gave all nine predicted signs at both output limits (Appendix D). The two types of path still place the middle checkpoint at different fractions of the span.

**An alternative with no intermediate training.** Suppose each request to B returns an answer from C with probability t and from A otherwise. Then

F = (2t − 1) D(A,C) for a constant routing probability t.

Choosing t equal to one third or two thirds reproduced the corresponding signs on all 18 simulated paths. Five intervals excluded zero when adjusting over nine paths at each mixing probability. This motivates testing the routing explanation directly.

## 6. A change of instruction can outweigh a change of release

To test the same services under a controlled change, we use a separate archive of 48 coding problems. Each has two wordings. We compare the standard request with the same request followed by an instruction to start with Python code and explain only after the function. Each of four Opus releases answered once per wording and condition at limits of 512 and 1,536 tokens. The 1,536 replies came from a single batch. We first fix the classifiers trained on the initial 96 problems.

**A proposed recipe score changes sign.** Sum the Qwen classifier's two student scores and subtract its two merge scores. We average over classifiers fitted at the three sizes. This rule mislabeled seven of thirteen outside controls. It also mislabeled all three Qwen parents when we withheld their own size (Appendix C). Here we test how much it can move while the public release label stays fixed.

**Figure 5.** **The apparent shift from Opus 4.8 to 5 nearly vanishes when we request code first.** Each point averages 96 replies to the 48 coding problems. Whiskers give nominal 95% paired problem bootstrap intervals adjusted over 44 comparisons. The vertical scale is a difference of classifier scores. Neither sign establishes a method.

| Cap | Instruction | Release | Score | Lower | Upper |
| --- | --- | --- | --- | --- | --- |
| 512 | Standard | 4.7 | −0.278 | −0.313 | −0.239 |
| 512 | Standard | 4.8 | −0.150 | −0.201 | −0.096 |
| 512 | Standard | 5 | +0.057 | +0.017 | +0.094 |
| 512 | Standard | 5.5 | +0.014 | −0.012 | +0.040 |
| 512 | Code first | 4.7 | −0.305 | −0.327 | −0.284 |
| 512 | Code first | 4.8 | −0.304 | −0.332 | −0.275 |
| 512 | Code first | 5 | −0.298 | −0.324 | −0.272 |
| 512 | Code first | 5.5 | −0.316 | −0.348 | −0.283 |
| 1,536 | Standard | 4.7 | −0.266 | −0.299 | −0.230 |
| 1,536 | Standard | 4.8 | −0.175 | −0.225 | −0.120 |
| 1,536 | Standard | 5 | +0.047 | +0.011 | +0.080 |
| 1,536 | Standard | 5.5 | +0.028 | +0.004 | +0.052 |
| 1,536 | Code first | 4.7 | −0.304 | −0.328 | −0.282 |
| 1,536 | Code first | 4.8 | −0.307 | −0.340 | −0.273 |
| 1,536 | Code first | 5 | −0.306 | −0.332 | −0.279 |
| 1,536 | Code first | 5.5 | −0.310 | −0.340 | −0.279 |

Source data · [code_sensitivity.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/code_sensitivity.csv)

At the 512-token limit, the score rose by 0.207 from 4.8 to 5 under the standard request. Asking Opus 5 to put code first reduced its score by 0.354, from +0.057 to −0.298. Tripling the limit gave a similar pattern, with a rise of 0.222 across releases and a drop of 0.353 within Opus 5. Under the code-first instruction, the 4.8 to 5 difference was just 0.006 and 0.001 at the respective limits.

**The release is still recognizable.** Our initial ridge classifier identified the release in 309 of 384 standard replies and 108 of 384 code-first replies at each limit. At 512 tokens a fixed lexical classifier using full replies retained 68.5% accuracy under the same change, versus 28.1% for the opening classifier. Refitting on code-first examples from other problems raised these figures to 82.0% and 58.3%, respectively (Appendix I). A failure to transfer can reflect which part of the reply the classifier sees.

This stress test was exploratory. The original 4.8 to 5 prediction failed on a different measure, and an earlier comparison with distillation proved sensitive to heading marks (Appendices E and H). We have no verified training label for these services.

## 7. Testing an explanation without knowing the sources

The simulated middle checkpoints in Section 5 reproduced both timing directions. Could the four Opus releases themselves simply vary how often they select among three unchanged sources? A source here is a probability distribution over complete replies to one exact user message. The distributions may be unknown and entirely different for another message. Within a message the releases share the same sources. Each release can mix them in its own proportions. The choice precedes generation and the selected reply is returned unchanged.

**A limit on recognition.** With s sources, a classifier given one reply from a uniformly chosen release has accuracy at most s/4. For any one source the probabilities of predicting the four labels sum to one. Its weight for each label is at most one, so its contribution to the sum of the four success probabilities is at most one ([Doolittle and Chitambar, 2021](https://arxiv.org/abs/2102.12543v1)). On 96 new problems with the original instructions (the matched panel), the initial ridge classifier reached 72.6%. This exceeds the two-source ceiling of 50% and falls below the three-source ceiling of 75%.

**A test using the order of replies.** Imagine the simpler case of two labels and one source. Give one answer from each label a numerical score for the first label. If the answers come independently from the same source, the first answer should win just as often as the second. Exchanging them reverses the sign of the score difference.

For k labels write fⱼ(y) for the score of label j on reply y. Build a matrix with one row per release and a final column of ones. At three labels, for example, the statistic is

S = sign of the determinant of the matrix with one row per reply y. Its entries are f₁(y) − f₃(y), f₂(y) − f₃(y) and 1.

For any k we subtract the last selected label's score from each of the first k−1 scores. Perfect indicator predictions give a positive sign. Exchanging two replies reverses it.

**Proposition 1.** For a fixed prompt, suppose k releases each return one independent reply by choosing from at most k−1 common sources. If the classifier was fixed independently of these replies, the expected determinant sign is zero.

**Proof.** Condition on the selected sources. Two releases must have selected the same source. Choose one such pair by its indices alone. Its replies are exchangeable given the other rows. The two orders thus have equal probability and opposite signs. Ties contribute zero. Averaging over the source choices proves the claim.

**A second construction.** With two independent answers from each label, we can dispense with the classifier. Use one answer per label for rows and the other for columns, in the same label order. Each entry is the opening similarity between the two answers. Conditional on the column replies, the same exchange argument applies. Appendix F specifies the averaging, numerical ties and sampling assumptions for both versions.

A positive result excludes a particular rule for selecting whole replies. A shared model with different instructions or decoding policies can produce several distinct distributions. Token-level routing and selection after reading an answer also fall outside this test.

## 8. How often would the routing rule need exceptions?

Suppose that on some requests a service can depart from the shared sources and generate an arbitrary reply. How rarely can it do so, averaging equally over releases and prompts?

For each group of k labels, the sign has mean zero when all row replies follow the shared rule. Otherwise it is at most one. Its expectation is thus at most the probability that some row is exceptional. Averaging the union bound over all groups of size k gives

Average expected sign ≤ k times the mean exception probability.

With two replies per label, only row replies need to share sources. A lower bound on the mean sign divided by k gives a lower bound on the probability of an exception.

**Figure 6.** **The determinant tests constrain three-source routing.** The first sign uses one reply per label with a classifier fitted on the opposite panel. The second uses two for pairwise similarities. The bounds assume independent problems. The sign tests require same-source rows to be exchangeable given the other rows and, for the second test, the column replies. Replays can violate this condition. A threshold of 280 adjusts for fourteen tests including four lexical checks (Appendices F and G). With only batches independent, every bound is zero.

| Sources allowed | Statistic | Initial (%) | Matched (%) |
| --- | --- | --- | --- |
| 2 | Accuracy | 16.98 | 16.94 |
| 2 | Sign, 1 reply | 18.75 | 19.13 |
| 2 | Sign, 2 replies | 20.91 | 21.24 |
| 3 | Accuracy | 0.00 | 0.00 |
| 3 | Sign, 1 reply | 10.97 | 11.07 |
| 3 | Sign, 2 replies | 11.58 | 12.68 |

Source data · [thresholds.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/thresholds.csv)

For three sources, the sign test with one reply per label gives lower bounds of 11.0% and 11.1% on the two panels. The test using two replies gives 11.6% and 12.7%. These exploratory tests reuse replies. The adjustment is valid for fixed analyses under the stated assumptions. It cannot account for all the choices made after inspecting these archives.

**Dependence is consequential.** We observe the submission batches and the returned text. We cannot inspect the provider's sampling state. If we count only entire batches as independent, there are two observations on the initial panel and four on the matched panel. This analysis is inconclusive by construction. Even perfect separation could not clear our threshold with so few independent units.

**Changing instructions alone can trigger rejection.** Treat four ways to present the coding instructions as if they were four service labels. For 4.7 alone the two-reply test excluded three sources at the separate threshold of 160 over eight checks. The other three versions did not clear it. This produces a distributional signal within a single release label.

## 9. What an auditor can conclude

**Different histories can have the same optimum.** Even knowing every response probability would generally leave the training history ambiguous. Consider a single binary question. Supervised fitting to examples with a three-to-one ratio of yes to no gives a yes probability of 3/4 at the unrestricted optimum. Start instead from equal probabilities and maximize expected reward minus the Kullback–Leibler divergence from that starting policy. A reward advantage of log 3 for yes gives the same optimum. For yes probability p, the respective objectives are

J₁(p) = 3 log p + log(1 − p). J₂(p) = p log 3 − p log(2p) − (1 − p) log(2(1 − p)).

Both are strictly concave with derivative zero at p=3/4. No number of additional answers distinguishes these histories. Related invariances arise in inverse reward learning ([Skalse et al., 2023](https://proceedings.mlr.press/v202/skalse23a.html)).

**Recognizing models and their teachers.** Prior work identifies model versions by active queries ([Pasquini et al., 2025](https://arxiv.org/abs/2407.15847v4)), attributes text among closely related models ([Modarres et al., 2026](https://arxiv.org/abs/2610.28434v1)) and tests for changes in a black-box system ([Dima et al., 2025](https://arxiv.org/abs/2504.12335v1)). Related studies trace a student's teacher ([Wadhwa et al., 2025](https://arxiv.org/abs/2502.06659v3)), score evidence of distillation with model references ([Rawat et al., 2026](https://arxiv.org/abs/2607.09692v1)), or compare responses with candidate teachers ([Jang et al., 2026](https://arxiv.org/abs/2609.32749v1)). Our target is the method used to combine known types of specialists. We withhold teacher responses and test the attribution rule on previously unseen checkpoints. A failure here leaves the performance of those detectors on their own tasks open.

**Testing a serving hypothesis.** Model equality tests and relay audits compare observed behavior against a reference ([Gao et al., 2025](https://arxiv.org/abs/2410.20247v2), [Miao et al., 2026](https://arxiv.org/abs/2610.37086v1)). Tests of convex sets of distributions address compatibility with mixtures ([Chau et al., 2025](https://arxiv.org/abs/2410.12921v2)). Kernel methods for product mixtures can use tensor rank to learn about latent components ([Sgouritsa et al., 2013](https://arxiv.org/abs/1309.6860v1)). Our question has a different sampling structure. For each prompt, can a common set of unknown sources explain all service labels? We use just one or two replies per label at a time. The exchange argument provides a way to disprove the restriction without recovering the sources.

**Why the version boundary remains ambiguous.** A pretraining difference can change the response to subsequent tuning ([Lu et al., 2026](https://arxiv.org/abs/2607.25063v1)). We have no intermediate Opus checkpoints with a verified common parent, and version names provide no training chronology beyond the release order. The change from 4.7 to 4.8 could reflect the base model, later tuning, instructions, inference settings or several together. This study does not measure hidden reasoning.

**Implications for model development.** A developer comparing the effects of two training rules should save a shared baseline, intermediate checkpoints and examples from each training seed. Relative scores can be useful even when individual predictions collapse onto a single label. In these tests more questions did little to correct a bias shared by every checkpoint of a size. For an outside audit, the decisive test would hold out entire training runs and families, independently vary the starting weights, training rule and serving configuration, and include cases where the specified intervention never occurred. We would require the rule to withhold a label on those cases. The classifiers tested here fail that requirement.

The same answers that reveal a release can give a misleading account of its history. In our strongest control, two sentences added to a coding prompt moved a proposed fingerprint more than the update from Opus 4.8 to 5. We cannot recover the training recipe of either release.

## References

- Biderman et al. (2023). [Pythia: A Suite for Analyzing Large Language Models Across Training and Scaling](https://proceedings.mlr.press/v202/biderman23a.html)

- Chau et al. (2025). [Credal Two-Sample Tests of Epistemic Uncertainty](https://arxiv.org/abs/2410.12921v2)

- Dima et al. (2025). [You've Changed: Detecting Modification of Black-Box Large Language Models](https://arxiv.org/abs/2504.12335v1)

- Doolittle and Chitambar (2021). [Certifying the Classical Simulation Cost of a Quantum Channel](https://arxiv.org/abs/2102.12543v1)

- Gao et al. (2025). [Model Equality Testing: Which Model Is This API Serving?](https://arxiv.org/abs/2410.20247v2)

- Gao et al. (2026). [Open-MOPD: Diagnosing and Fixing Capability Imbalance in Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2608.19098v1)

- Gretton et al. (2012). [A Kernel Two-Sample Test](https://jmlr.org/papers/v13/gretton12a.html)

- Ilharco et al. (2023). [Editing Models with Task Arithmetic](https://arxiv.org/abs/2212.04089v3)

- Jang et al. (2026). [Retrospective Distillation Attribution via Normalized Response Similarity](https://arxiv.org/abs/2609.32749v1)

- Lambert et al. (2025). [Tulu 3: Pushing Frontiers in Open Language Model Post-Training](https://arxiv.org/abs/2411.15124v5)

- Li et al. (2026). [Beyond Teacher Assignment: Domain-Normalized Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2609.35347v1)

- Lu et al. (2026). [Similar Models Learn Differently: Final-Window Pretraining Shapes Post-Training Beyond SFT](https://arxiv.org/abs/2607.25063v1)

- Miao et al. (2026). [Is Your LLM Relay Serving What It Claims? A low-cost and high-power test for LLM Relay Auditing](https://arxiv.org/abs/2610.37086v1)

- Modarres et al. (2026). [Every Model Leaves a Trace: Multi-Resolution LLM Fingerprinting](https://arxiv.org/abs/2610.28434v1)

- Pasquini et al. (2025). [LLMmap: Fingerprinting For Large Language Models](https://arxiv.org/abs/2407.15847v4)

- Rawat et al. (2026). [Reference-Based Distillation Detection in LLMs](https://arxiv.org/abs/2607.09692v1)

- Sgouritsa et al. (2013). [Identifying Finite Mixtures of Nonparametric Product Distributions and Causal Inference of Confounders](https://arxiv.org/abs/1309.6860v1)

- Skalse et al. (2023). [Invariance in Policy Optimisation and Partial Identifiability in Reward Learning](https://proceedings.mlr.press/v202/skalse23a.html)

- Team Olmo (2026). [Olmo 3](https://arxiv.org/abs/2512.13961v2)

- Trung et al. (2026). [M3OPD-Reasoner: An Open Recipe for Post-Training Multimodal Reasoning with Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2611.23034v2)

- Wadhwa et al. (2025). [Who Taught You That? Tracing Teachers in Model Distillation](https://arxiv.org/abs/2502.06659v3)

- Waudby-Smith and Ramdas (2022). [Estimating means of bounded random variables by betting](https://arxiv.org/abs/2010.09686v7)

- Wu et al. (2026). [Consolidating RLVR Capabilities Across Domains: A Deep Dive into Fusion Paradigms](https://arxiv.org/abs/2608.27409v2)

## A. Questions, fitted predictors and sampling

**Question panels.** The [initial panel](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/replication/situations.tsv) contains 24 problems in each of four groups covering discrete quantities, rates, geometry and short records. For example, a reading club has 173 books, puts seven in a box and leaves the remainder on a desk. One task asks how many boxes can be filled. Another requests reusable code. A third asks for an exercise for a student, without its solution. The two rewriting instructions differ in whether they ask for a heading. There is no answer key in the classifier input.

The [matched panel](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/confirm/situations.tsv) contains 96 different problems with the same six instructions and a new assignment of their positions. For each panel, the two wording positions form four possible pairs, each occurring six times per topic. Within each of the sixteen strata the matched two-fold analysis takes the first three cases in file order and the final three. A fit uses 48× 4× 2=384 examples for each task and wording. A fit on a full panel uses 768. The [earlier panel](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/evidence/routing/scenarios.tsv) uses twelve evaluation questions per topic and different instructions with fixed placement by wording. It supplies 48× 6× 4=1,152 replies per checkpoint.

**Collection.** These are retrospective analyses of OpenBench runs. We used separate conversations with fixed user messages and no tools. For the solve, code and rewrite tasks, open models used vLLM, temperature 0.6, top-p 0.95 and a 64-token limit. We used non-thinking configurations in the main Qwen comparison. The Anthropic Batch requests used low effort and a 512-token limit. We set thinking to adaptive from Opus 4.6 onward and disabled it for 4.5. The [initial design](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/shift/design.py) and [matched design](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/confirm/design.py) give the API identifiers. They denote observed services. We cannot fix an unobserved backend. The four-way comparisons use only 4.7 onward.

**Features.** Apply NFKC normalization, trim both ends and keep up to 128 characters. For the first two views fold case, replace digit runs with a number sign and collapse whitespace. View one averages exact prefix matches at 1, 4, 12 and 32 characters. View two gives the cosine similarity of padded character trigram counts. View three uses trigram cosine after replacing words by capitalization classes, digits by a common symbol and whitespace by a space or newline. Average the three kernels. No preprocessing uses held-out labels.

**Table 2.** **Changing the text representation leaves the transfer problem.** Per-reply accuracy uses four labels and the shared question folds. The last columns give correct checkpoint labels for the full-text lexical rule, independently or with one of each. Full replies have different generation limits across collections.

| Prediction | Ridge | Lexical 128 | Lexical full | Separate | Balanced |
| --- | --- | --- | --- | --- | --- |
| Opus release | 70.9% | 65.2% | 68.6% | 4/4 | 4/4 |
| Qwen recipe, seen size | 29.3% | 29.0% | 29.3% | 7/12 | 12/12 |
| Qwen recipe, new size | 26.0% | 26.2% | 26.3% | 3/12 | 9/12 |

Source data · [classification.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/classification.csv) · [alternatives.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/alternatives.csv)

Our lexical comparison adapts the feature families of [Modarres et al. (2026)](https://arxiv.org/abs/2610.28434v1). We combine word unigrams and bigrams with character 3–5 grams. Term frequency times inverse document frequency is fitted separately on the training documents of each fold, retaining case and requiring document frequency at least two. The two blocks are separately normalized to unit length where nonempty. Multinomial logistic regression uses an intercept and the default unit inverse regularization strength in scikit-learn 1.7.2. We average probabilities across reference groups for transfer. We made no validation search.

**Aggregation.** Scores are rounded to eight decimals before summarizing. Exact ties share credit. For the binary comparison we sum the two scores for each broad class. With two of each class, we choose the largest sum over the six balanced assignments. All accuracies refer to a fixed roster. Repeated predictions on the same replies under different rules never count as additional calls.

**Reproducibility.** The [analysis repository](https://github.com/BrandeisPatrick/openbench/tree/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths) gives the protocols in order, model revisions, sampling settings and numerical inputs. Run `python -m experiments.paths` and `python -m experiments.alignment` from the repository root. Public replay begins with similarities, held-out scores and numerical grades. Refitting on the original text requires private responses. The analyses use existing model runs and published evaluations.

## B. Separating the effects of the cohort and the number of questions

Consider a set of four checkpoints of a single size. Comparing each with the group average removes a tendency to apply one label to all four. It also uses information unavailable to an auditor who has access to just one target. Even without knowing the label counts, the auditor encounters a balanced sample in this experiment.

**Table 3.** **The composition of the group matters.** Counts give correct predictions from twelve checkpoints. Stability is the percentage of problem resamples for which the correct assignment uniquely maximizes total score at that size. Resampling holds fitted scores fixed.

| Panel | Size | Separate | Centered | Balanced | 2B | 4B | 9B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Initial | Seen | 8 | 10 | 12 | 99.4% | 91.7% | 86.7% |
| Initial | New | 3 | 7 | 8 | 0.4% | 76.5% | 43.2% |
| Prior | Seen | 4 | 6 | 10 | 99.5% | 39.0% | 37.9% |
| Prior | New | 3 | 6 | 7 | 0.0% | 32.8% | 83.1% |

Source data · [cohort.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/cohort.csv)

On the two fixed 48-problem halves of the initial panel, balanced matching at an unseen size gave 3/12 and 8/12. Omitting one target from the centering mean and scoring all four gave seven or eight correct on the full panel. For Prior this range was four to six. Using only the parent and the two longer-trained students to estimate the mean on Prior gave four correct.

**Question variation.** We drew 20,000 paired resamples with replacement within topic and evaluation fold for the initial panel and within topic for Prior. The central 95% of initial per-reply accuracies were 69.2–72.5% for Opus release, 28.8–29.8% for known-size recipes and 25.5–26.6% at a new size. Thus the transferred scores contain a small systematic advantage on this panel. These ranges omit variation in fitted rules, model families and training seeds. The question-count curves use separate uniform permutations without replacement, taking the first 1, 4, 16, 48 and 96 questions each time.

**Broader labels.** Pooling both merges versus both students gave 52.3% per reply at a seen size and 51.3% at a new one. Prior, using the entire initial panel for fitting, gave 51.4% and 50.1%, respectively. Each panel supplies 13,824 replies, with a 50% chance reference.

**Scale of the intervention.** The average opening distance across six pairs per size is much smaller for Qwen than for Opus. As an illustration, let a synthetic service use the requested Opus release with probability a and otherwise sample uniformly from all four releases. Each mean feature difference shrinks by a. For fixed classifiers, average accuracy above 25% shrinks by the same factor. This follows because the random release is independent of the requested label.

**Table 4.** **A scale check, calculated without new replies.** Retain Opus is the value of a making the average squared distance match the target. The last column is the resulting expectation for the original Opus classifier. No new classifier is fitted.

| Target separation | Mean distance | Retain Opus | Expected accuracy |
| --- | --- | --- | --- |
| Qwen 2B | 3.34 | 23.1% | 35.6% |
| Qwen 4B | 12.51 | 44.7% | 45.5% |
| Qwen 9B | 2.05 | 18.1% | 33.3% |
| Qwen mean | 5.97 | 30.9% | 39.2% |
| Opus | 62.63 | 100.0% | 70.9% |

Source data · [scale.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/scale.csv)

Matching a single average leaves the directions, noise and shape of the changes free to differ. The resulting accuracy is a counterfactual calculation, with no claim that the real service mixes replies.

## C. Controls for label balance and the question format

**Changes to the four-way comparison.** With the same fits at a new size, scoring the two unused draws gave 25.3% per reply. Reversing the position of both instructions gave 26.2%. Both yielded three correct independent labels and six balanced labels out of twelve. Subtracting the matching parent's score vector from each checkpoint on the original questions gave four correct independent labels. A common subtraction leaves the eight balanced labels unchanged.

**A binary rule with a rejection option.** We used earlier questions to ask whether a merge or student label was warranted. For each checkpoint, average the pooled student score minus the pooled merge score. Resample whole problems 20,000 times within topic. Require a two-sided percentile interval excluding zero, Bonferroni-adjusted over 45 targets. These are 21 Qwen targets including the parents and longer runs, 20 other open checkpoints and four Opus releases on the matched panel. We required every known binary target to be classified correctly and no clear decisions outside the menu.

**Table 5.** **The binary rule issued ten false labels on sixteen controls.** The first two rows have known labels. The last two contain models outside both classes, so abstaining is the desired outcome. The four Opus labels have unknown histories and are excluded from the counts.

| Target | Checkpoints | Correct | Wrong label | Abstain |
| --- | --- | --- | --- | --- |
| Qwen, other sizes | 18 | 8 | 10 | 0 |
| Other projects | 7 | 2 | 2 | 3 |
| Qwen parents | 3 | — | 3 | 0 |
| Other controls | 13 | — | 7 | 6 |

Source data · [choices.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/choices.csv)

The original adjustment leaves about eleven resamples per tail. Extending each random stream to one million draws changes one abstention to a correct label for the multimodal student. Its lower endpoint moves from −0.00021 to +0.00040. The ten false calls remain.

**Three-label transfers.** We use the multi-teacher students of [Wu et al. (2026)](https://arxiv.org/abs/2608.27409v2) at 4B and 8B, [Gao et al. (2026)](https://arxiv.org/abs/2608.19098v1)'s final SmolLM3 student at 3B and Unit at 80 updates for [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1). We average scores within project, then equally across other projects. SmolLM3 uses a local merge at coefficient 0.6. For mixed RL we transfer between Wu sizes and from both to [Trung et al. (2026)](https://arxiv.org/abs/2611.23034v2)'s 9B project, using its distilled student before further RL. Familiar tests cover only the Wu models.

**Table 6.** **How often the full stage order survived.** Each direction gives the number of correct labels out of three. Stability is the share of 20,000 resamples in which the correct complete assignment uniquely wins, keeping predictions fixed.

| Task | Rule | To Tülu | To Olmo | Tülu stability | Olmo stability |
| --- | --- | --- | --- | --- | --- |
| Prior | Ridge | 3/3 | 3/3 | 100.0% | 100.0% |
| Prior | Lexical | 3/3 | 3/3 | 88.3% | 53.0% |
| Short | Ridge | 1/3 | 1/3 | 10.1% | 0.9% |
| Short | Lexical | 1/3 | 0/3 | 24.5% | 0.0% |
| With work | Ridge | 0/3 | 1/3 | 18.4% | 0.0% |
| With work | Lexical | 3/3 | 1/3 | 100.0% | 0.0% |

Source data · [assignment.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/assignment.csv)

Tülu 3 8B and Olmo 3 Instruct 7B differ in RL objectives. Olmo includes general chat ([Lambert et al., 2025](https://arxiv.org/abs/2411.15124v5), [Team Olmo, 2026](https://arxiv.org/abs/2512.13961v2)). Prior splits each topic into two groups of six, keeping all four draws. For transfer to new formats, we fit on all 48 Prior problems of one family and average its six classifiers on the other. For each of six checkpoints and 24 templates, Short gives 1,152 replies at a 24-token cap and With work gives 72 at 512 tokens. Both use two draws per request. We retain all 176,256 replies. We resample within topic and fold on Prior and by template within topic elsewhere. Mean lengths on Prior in SFT, DPO and RL order were 200, 253 and 245 characters for Tülu and 224, 244 and 235 for Olmo. Length matched all stages in one of four transfers to the new formats.

## D. Timing, checkpoint spacing and equal-duration controls

**Estimator.** For m independent replies per checkpoint and prompt, the estimator of squared maximum mean discrepancy ([Gretton et al., 2012](https://jmlr.org/papers/v13/gretton12a.html)) is

D(A,B) = 100 times (mean within A over distinct draws + mean within B over distinct draws − twice the cross mean).

Keep negative estimates. Each Qwen path uses four draws per prompt. Simulations use two endpoint draws for measurement and route to the other two draws by index. We resample whole problems within topic 20,000 times, sharing indices across conditions. For nominal percentile intervals conditional on the checkpoints, divide each 2.5% tail by nine for Qwen timing and by six for Opus.

**Published grades.** We reanalyzed [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1)'s [released records](https://github.com/LiXin97/DN-MOPD/tree/7a973203a765f6d54ec6e5457debd5015f90b667/reproduce). The kernel is the product of two pass indicators. AIME 2025 and 2026 each contribute 30 questions with 64 draws, LiveCodeBench v5 and v6 contribute 167 and 175 with six draws, IFEval and IFBench contribute 541 and 300 with sixteen. Give the six suites equal weight. We also omit cross-model products at equal draw positions because seeds were shared. Both calculations give the predicted timing direction for all nine paths under both limits. Dropping equal positions leaves seven of nine adjusted intervals clear of zero at each limit.

**Table 7.** **A paired comparison can succeed on accuracy alone.** For three sizes and three seeds, classify both students separately or match one of each, excluding products at the same draw position. Accuracy uses only the overall mean pass rate. The final two columns count how often the first named model wins the Adaptive label against the second.

| Cap | References | Alone | Paired | Accuracy | Fixed vs Unit | Adaptive vs fixed |
| --- | --- | --- | --- | --- | --- | --- |
| 16,384 | Same size | 14/18 | 9/9 | 9/9 | 6/6 | 4/6 |
| 16,384 | Other sizes | 9/18 | 9/9 | 9/9 | 6/6 | 3/6 |
| 8,192 | Same size | 16/18 | 9/9 | 9/9 | 6/6 | 3/6 |
| 8,192 | Other sizes | 9/18 | 9/9 | 9/9 | 6/6 | 4/6 |

Source data · [matches.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/matches.csv) · [baselines.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/baselines.csv)

Assign each 80-update student to the nearest 160-update reference on these questions, averaging distances when two sizes supply references. The references use seed 42 and the targets use seeds 42–44. For seed 42 at a given size each reference continues its corresponding run. Two additional fixed alternatives at seed 42 use constant multipliers or the adaptive rule's initial multipliers. Both can mimic the direction of adaptive weighting.

**Table 8.** **Pretraining can also give a larger early change.** Counts out of sixteen Pythia runs where F is positive at each position. The last column counts sign changes between the outer two positions, keeping endpoints fixed. The windows reuse runs.

| Updates | Shots | One third | Half | Two thirds | Changed sign |
| --- | --- | --- | --- | --- | --- |
| 23k to 143k | 0 | 11 | 12 | 14 | 3 |
| 23k to 143k | 5 | 11 | 14 | 14 | 3 |
| 13k to 133k | 0 | 11 | 12 | 13 | 4 |
| 13k to 133k | 5 | 13 | 14 | 15 | 2 |
| 3k to 123k | 0 | 16 | 16 | 16 | 0 |
| 3k to 123k | 5 | 16 | 16 | 16 | 0 |

Source data · [pretraining.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/pretraining.csv)

**Pretraining only.** We use the published [Pythia evaluations](https://github.com/EleutherAI/pythia/tree/a19eecb807ec2c79a39ebf18108816e6ffffc1d5/evals/pythia-v1) ([Biderman et al., 2023](https://proceedings.mlr.press/v202/biderman23a.html)) at eight sizes, each with two training corpora. Here distance is the mean squared difference between eight task accuracies, scaled by 100. All six runs of 2.8B or more have positive signs in the first window at every position and both shot counts. The same coarse measure on the six Qwen suites gives eight and seven of nine predicted signs at the longer and shorter limits. This check uses task means and cannot establish a pretraining origin for any Opus change.

## E. Comparing an Opus update directly with an open intervention

We can also compare changes in behavior directly. In an earlier exploratory analysis we defined three changes at each Qwen size. Distill compares the parent to Unit at 80 updates. Reweight compares Unit to Adaptive at the same training step. Merge compares Mean to Sum. Each change has a direction, and reversing it negates the comparison.

Within a problem and wording, subtract the average feature vector over the three tasks from each task's vector. Let Oₜₛ and Qₜₛ be the changes in these centered means for task t and wording s, using an Opus pair and a Qwen pair. Average the Qwen changes over the reference sizes. We cross the two wordings to obtain the per-problem score

The score is 50 times the average inner product of an Opus change with the Qwen change on the same task in the other wording.

This score is large when the two changes point in the same direction and both are large. It has no probability interpretation. We average over the 96 initial problems.

**Table 9.** **The highest score picked five of nine known changes.** Each row substitutes a known Qwen intervention for the Opus update. Columns use references from the two other sizes. The screen requires the leading score and both of its advantages to have lower bounds above zero.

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

Source data · [identification.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/alignment/results/identification.csv)

For the screen we adjust the paired problem bootstrap over three scores and three contrasts per row. We devised this open-model check after seeing the Opus comparisons. The only retained decision assigns Merge to a known 2B distillation change. Applying the same screen to the five adjacent Opus updates leaves no decisions.

**Table 10.** **The Opus 5 to 5.5 comparison with Distill depends on formatting.** Intervals adjust over fifteen combinations of three open changes and five Opus updates within each feature choice. Sensitivity checks reuse the same answers.

| Features or pairing | Score | Adjusted interval |
| --- | --- | --- |
| All views | +0.069 | [0.006, 0.126] |
| Headings removed | −0.003 | [−0.070, 0.060] |
| 64 characters | +0.086 | [−0.016, 0.187] |
| Trigrams only | +0.014 | [−0.062, 0.079] |
| Same wording | +0.065 | [−0.003, 0.132] |

Source data · [intervals.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/alignment/results/intervals.csv)

At 5 to 5.5 the original comparison with Distill was positive. The advantage over Merge was only +0.040 with adjusted interval [−0.039,0.118]. Deleting an initial sequence of one to six heading marks and following whitespace reduced the score from +0.069 to −0.003. We made this change after observing the original effect. It limits what can be inferred from the similarity.

## F. Why the sign test works and when it fails

**A two-label example.** Write the two classifier scores as f₁(y) and f₂(y) and their difference as h(y). With one reply yᵢ for each label, the determinant of the matrix with rows (h(yᵢ),1) is h(y₁)−h(y₂). It has zero expected sign under exchangeability, even when ties have positive probability. For more labels the same proof uses a collision among the selected sources.

**Sampling and averaging.** The four labels are Opus 4.7, 4.8, 5 and 5.5. We take every subset of k labels, using k=3 to test two sources and k=4 to test three. For one reply per label, select one of two draws in each row. For the similarity test the unused draw supplies its column. Average over all 2ᵏ selections and subsets, then over six messages per problem. Denote the result by Xᵢ in [−1,1]. The one-reply rule needs exchangeability across same-source rows conditional on the other rows, the sources and the fitted rule. It can tolerate exact replays within a label. The two-reply test needs the same exchangeability given the column draws, which a replay may violate.

**Numerical convention.** Use sign zero for absolute determinants at most 10⁻¹⁰. Before computing a determinant, sort the rows lexicographically by their entries. Return zero on repeated rows. Otherwise restore the parity of the ordering permutation. Thus swapping a pair reverses the computed sign even near a numerical tie.

**Finite-sample test.** For a proposed upper bound b on the mean of the problem expectations, compute

E(b) is the average over λ = 0.1, 0.2, …, 1 of the product over problems i of [1 + λ (Xᵢ − b)/(1 + b)]. For accuracy use b as the denominator.

Every factor is nonnegative. With independent problems, conditional on any external fit, the expected product equals the product of expected factors. Their arithmetic mean is at most one under the proposed bound. By the arithmetic–geometric mean inequality so is their product. Hence the mean of the ten products has expectation at most one. This builds on bounded-mean tests by betting ([Waudby-Smith and Ramdas, 2022](https://arxiv.org/abs/2010.09686v7)). For accuracy, use a denominator of b>0 since the observations lie in [0,1].

By Markov's inequality the chance of reaching m/0.05 under the bound is at most 0.05/m. The statistic decreases with b. Invert it by bisection for a lower confidence bound L, using zero as a fallback for the positive part of the mean. For signs, L/k bounds the mean exception probability from below. For recognition use the positive part of L−s/4. Under independent draws a second interpretation follows by changing only the row laws to their closest shared-source approximation. The change in mean sign is at most twice the sum of total variation distances. Thus L/(2k) also lower-bounds average total variation to any such approximation.

**Table 11.** **Mean determinant signs and exception bounds.** Three labels test two sources and four labels test three. We give the original thresholds, 120 for the classifier with one reply per label and 80 for similarities with two. Batch E recomputes the two-reply statistic at zero with submission batches as units.

| Panel | Labels | Mean sign (1) | Mean sign (2) | Bound (1) | Bound (2) | Batch E |
| --- | --- | --- | --- | --- | --- | --- |
| Initial | 3 | 0.694 | 0.764 | 19.3% | 21.7% | 2.13 |
| Matched | 3 | 0.703 | 0.772 | 19.6% | 22.0% | 4.86 |
| Initial | 4 | 0.572 | 0.605 | 11.3% | 12.1% | 1.87 |
| Matched | 4 | 0.571 | 0.646 | 11.4% | 13.2% | 3.90 |

Source data · [sources.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/sources.csv) · [single.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/single.csv)

**Fraction of affected prompts.** For any prompt that admits three shared sources the expected four-label sign is zero. Elsewhere it is at most one. Its overall mean therefore lower-bounds the fraction of incompatible prompts. With the two-reply test and threshold 280, the lower bounds are 46.3% and 50.7% on the two panels of 576 messages. This concerns prompt distributions, separately from the fraction of exceptional requests. With independent draws the same argument applies to linear dependence of the four reply laws. Conditional on column replies, the expected sign is multilinear in the row laws. Expressing a dependent law as a linear combination of the others gives terms with duplicate laws, each zero by exchangeability.

## G. Sensitivity of the routing tests

**Multiplicity.** The first protocol has four tests with two replies per label. The second has six tests using a fitted classifier, counting each accuracy inversion once. These ten tests supply Figure 6. The joint threshold of 280 also covers four lexical accuracy bounds in Table 12. The later single-draw coding check in Appendix I uses 360 to include its four additional sign tests. All test families were selected retrospectively on previously studied data.

**Dependence.** Suppose each label replays its first reply as its second. Even with one common source, the similarity matrix is then a Gram matrix with positive determinant for linearly independent feature vectors. The classifier test needs just one reply per label at a time and avoids this particular problem. Both tests require assumptions across problems. The initial batches contained 4 and 92 problems. The matched batches contained 48, 24, 16 and 8. Weighting batches equally changes the estimand and leaves too few units for a positive bound.

**Table 12.** **Release accuracy on the opposite 96 problems.** Each row has 4,608 test replies. Percentiles use whole-problem resampling within topic, with fitted predictors fixed. The final column gives the separate analytic lower bound using threshold 280.

| Classifier | Test panel | Correct | Rate | 2.5% | 97.5% | Lower bound |
| --- | --- | --- | --- | --- | --- | --- |
| Ridge, 128 | Initial | 3349 | 72.7% | 71.1% | 74.2% | 67.0% |
| Ridge, 128 | Matched | 3345 | 72.6% | 71.1% | 74.0% | 66.9% |
| Lexical, 128 | Initial | 3122 | 67.8% | 66.2% | 69.3% | 62.4% |
| Lexical, 128 | Matched | 3200 | 69.4% | 68.0% | 70.9% | 64.0% |
| Lexical, full | Initial | 3359 | 72.9% | 71.3% | 74.4% | 67.2% |
| Lexical, full | Matched | 3489 | 75.7% | 74.3% | 77.1% | 69.9% |

Source data · [releases.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/releases.csv) · [lexical.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/lexical.csv) · [thresholds.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/thresholds.csv)

Full-text accuracy exceeded 75% only on the matched panel. Its lower bound stayed below 75%. Accuracy permits dependence among replies within a problem provided each shared source has the same marginal law across labels and the classifier was fixed independently of the test data.

**Table 13.** **How often the two-reply statistic reached 80 in 1,000 simulations.** Column headings give the probability of drawing from each release's own empirical distribution. Otherwise draw uniformly from a common pool of the first k−1 releases.

| Panel | k | 0% | 25% | 50% | 75% | 100% |
| --- | --- | --- | --- | --- | --- | --- |
| Initial | 3 | 0 | 0 | 318 | 1000 | 1000 |
| Initial | 4 | 0 | 0 | 0 | 999 | 1000 |
| Matched | 3 | 0 | 0 | 323 | 1000 | 1000 |
| Matched | 4 | 0 | 0 | 0 | 999 | 1000 |

Source data · [simulation.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/simulation.csv)

**Why the simulation design matters.** We resample with replacement from the two replies per release and message. At zero all marginals coincide. At half retention the four-label test never reaches 80. Hold three releases fixed instead and mix only the fourth with the first three. At half retention the test then clears 80 in all 1,000 trials on both panels. At zero it clears 80 in none. These are sensitivity checks on two-point empirical distributions.

For the four-label test this contrast follows from multilinearity. Applying the same mixture matrix to row and column laws multiplies expected sign by the square of its determinant. With retention t in all four rows and a shared pool, the determinant is t³. Varying only the fourth gives t. The two expected signs therefore scale as t⁶ and t².

**Instruction control.** On the matched coding problems treat the two instructions crossed with two positions as four service labels, keeping the underlying problem fixed. Test two and three shared sources at each release. We deliberately vary the user message here. We have no evidence about hidden instructions at the provider.

## H. Adjacent releases and sensitivity to instruction placement

Our [original prediction](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/shift/protocol.md) that the 4.8 to 5 update would exceed both neighbors on a task-dependent measure failed. With the opening distance D, the largest observed change came one step earlier. These comparisons measure the beginning of a reply. They do not rank reasoning ability.

**Figure 7.** **The largest observed distance was from 4.7 to 4.8.** Each version contributes 1,152 replies on each 96-problem panel where present. The first two updates have no matched panel. Thinking was disabled for 4.5 and adaptive thereafter.

| Update | Initial | Matched |
| --- | --- | --- |
| 4.5 to 4.6 | 56.48 | — |
| 4.6 to 4.7 | 70.09 | — |
| 4.7 to 4.8 | 74.30 | 78.71 |
| 4.8 to 5 | 42.89 | 42.69 |
| 5 to 5.5 | 45.03 | 46.45 |

Source data · [timing.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/timing.csv)

The 4.7 to 4.8 distance exceeded the 4.8 to 5 distance by 31.4 units on Initial and 36.0 on Matched. Adjusted intervals were [24.7, 37.8] and [30.4, 41.8]. The lead over 4.6 to 4.7 on Initial was less clear at 4.2 units [−2.6,10.7].

**Table 14.** **The most frequent error was calling 4.8 a 5.** Predictions on Matched from the initial ridge fit. Each row contains 1,152 replies. Release columns give predicted counts.

| True label | 4.7 | 4.8 | 5 | 5.5 | Correct |
| --- | --- | --- | --- | --- | --- |
| 4.7 | 821 | 144 | 55 | 132 | 71.3% |
| 4.8 | 66 | 711 | 266 | 109 | 61.7% |
| 5 | 63 | 55 | 960 | 74 | 83.3% |
| 5.5 | 56 | 141 | 102 | 853 | 74.0% |

Source data · [releases.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/releases.csv)

The classifier got 3,345 of 4,608 correct (72.6%). Reversing the panels gave 72.7%. These two directions share data.

**A second perturbation.** On the matched panel we also presented each coding instruction on the opposite side of the problem. The remaining tasks did not change. The classifier retained 72.3% accuracy. Restricting the original comparison to a single draw per release gave 72.3% for the first draw and 73.0% for the second.

**Table 15.** **Changing the position of the code instruction leaves the direction of the Qwen score unchanged.** These three-task means use 1,152 replies per release. Intervals use the 45-comparison adjustment of Appendix C, repeated for the alternate placement. Non-code answers are shared.

| Opus | Assigned | Assigned interval | Reversed | Reversed interval |
| --- | --- | --- | --- | --- |
| 4.7 | −0.043 | [−0.057, −0.029] | −0.042 | [−0.056, −0.028] |
| 4.8 | +0.032 | [0.018, 0.045] | +0.031 | [0.019, 0.044] |
| 5 | +0.051 | [0.041, 0.063] | +0.049 | [0.039, 0.059] |
| 5.5 | +0.026 | [0.014, 0.037] | +0.025 | [0.013, 0.037] |

Source data · [choices.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/choices.csv)

The student-minus-merge score changed sign at 4.8 when averaged over all three tasks. On the separate coding problems with standard wording it changed sign at 5. The sign cannot locate a change of training method when the inferred transition itself depends on the problem set and requested format.

## I. Code order, token limits and refitting

**A separate archive.** The [coding archive](https://github.com/BrandeisPatrick/openbench/tree/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/delivery) supplies one Opus reply per label and exact request on the Prior problems. Each problem has two wordings at two limits, with and without the [added instruction](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/delivery/design.py) “Start with the Python code itself. Put any explanation after the complete function.” We retain all replies including one empty refusal.

**Table 16.** **Asking for code first lowered release accuracy by 52.3 percentage points.** The original ridge classifier stays fixed. Each comparison pairs the same 48 problems and 384 replies per condition. Intervals are nominal 95% paired bootstrap intervals adjusted over the four contrasts.

| Contrast | Held fixed | Change | Lower | Upper |
| --- | --- | --- | --- | --- |
| Code first minus standard | 512 tokens | −52.3 | −56.3 | −47.9 |
| Code first minus standard | 1,536 tokens | −52.3 | −56.5 | −47.9 |
| 1,536 minus 512 tokens | Standard | 0.0 | −3.6 | +3.6 |
| 1,536 minus 512 tokens | Code first | 0.0 | −1.6 | +1.6 |

Source data · [accuracy_changes.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/accuracy_changes.csv)

Despite identical accuracy totals for the two limits, the predicted release changed on 41 standard and 20 code-first replies between limits. We used 200,000 whole-problem resamples within topic. For Figure 5 the family of 44 comprises 16 score levels, 12 adjacent-release differences, eight prompt changes and eight cap changes. At 512 tokens, the interval for the score change within Opus 5 was [−0.397,−0.310], compared with [0.151,0.258] for the change from 4.8 to 5 under standard wording.

**Table 17.** **A classifier can recover a release signal using code-first examples.** Std. and First indicate test instruction. The initial classifiers train on the 96 initial problems. Standard and code-first fits each train on one half of the 48 coding problems and predict the other. Every cell scores all 384 test replies across the two halves.

| Classifier | Cap | Fit initial, test standard | Fit initial, test first | Fit standard, test standard | Fit standard, test first | Fit first, test standard | Fit first, test first |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ridge, 128 | 512 | 80.5% | 28.1% | 81.8% | 28.4% | 44.3% | 58.3% |
| Ridge, 128 | 1,536 | 80.5% | 28.1% | 83.6% | 30.7% | 45.3% | 56.0% |
| Lexical, 128 | 512 | 73.4% | 28.4% | 75.0% | 32.3% | 41.9% | 56.3% |
| Lexical, 128 | 1,536 | 73.4% | 28.4% | 79.9% | 34.9% | 43.8% | 56.8% |
| Lexical, full | 512 | 80.5% | 68.5% | 80.2% | 66.4% | 71.1% | 82.0% |
| Lexical, full | 1,536 | 78.6% | 68.2% | 79.9% | 65.1% | 74.0% | 80.2% |

Source data · [refit.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/refit.csv)

We mapped wordings in order and refitted separately by wording, limit and instruction. The folds use the first and last six problems per topic. Vocabulary is fitted on the training replies at each text width. Extra content and vocabulary can both affect full-text accuracy.

**Table 18.** **The four-label determinant sign depends on wording.** Each row uses 384 replies, one per label and message. Bounds for three shared sources assume independent problems and use threshold 360. These data came from one batch.

| Cap | Instruction | Correct | Rate | Sign | Exception bound |
| --- | --- | --- | --- | --- | --- |
| 512 | Standard | 309 | 80.5% | 0.771 | 11.6% |
| 512 | Code first | 108 | 28.1% | 0.063 | 0.0% |
| 1,536 | Standard | 309 | 80.5% | 0.750 | 11.1% |
| 1,536 | Code first | 108 | 28.1% | 0.000 | 0.0% |

Source data · [code_transfer.csv](https://github.com/BrandeisPatrick/openbench/blob/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths/results/code_transfer.csv)

The initial ridge classifier clears the threshold only under standard wording. Failure on code-first requests leaves the routing question open.
