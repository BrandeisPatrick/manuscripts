# Do Behavioral Fingerprints Identify Post-Training Methods?

OpenBench · Working paper · December 2026 · [PDF](../paper.pdf) · [Data and code](https://github.com/BrandeisPatrick/openbench/tree/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths) · [Grading experiments](https://github.com/BrandeisPatrick/openbench/tree/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders)

## Abstract

Can we recover how a language model was trained from its replies? On 96 problems, classifiers using the first 128 characters identified four Claude Opus releases with 70.9% accuracy per reply. They distinguished four Qwen3.5 training recipes at an unseen size with 26.0% accuracy, close to the 25% chance rate. Aggregating scores separately gave 3 of 12 checkpoints the right training label. Comparing four anonymous checkpoints per size gave 7 correct. Requiring each recipe once gave 8, with all four errors at 2B. We next tested a narrower explanation for the Opus changes. A fixed generator that reweights failures but gives every passing reply the same multiplier per prompt preserves the distribution within passes. After inspecting both panels we selected box use as a marker. When both replies passed an external math check and only one used a LaTeX box, it was Opus 4.8 in 30 of 33 and 26 of 31 pairs, and Opus 5 otherwise. These exploratory imbalances challenge equal weighting under independent sampling. Only one and three batches gave untied votes. The batch comparison is inconclusive and the Opus training recipes remain unknown.

## 1. What would count as recovering a training method?

A model starts putting its answers in boxes. Did it learn to satisfy a mathematical checker? Did the service begin selecting answers that the checker accepted? Or did its instructions change? These explanations make different demands on a black-box audit. We test whether behavior predicts a known training label and whether it can contradict a proposed explanation.

**Figure 1.** **The same questions support different predictions.** Four-way accuracy per reply on 96 problems, using the first 128 characters. Each task contributes one third of 4,608 Opus replies or 13,824 Qwen replies. The two Qwen rows score the same replies with a classifier trained at that size or the average of two trained at other sizes.

| Target | Correct | Total | All | Solve | Code | Rewrite |
| --- | --- | --- | --- | --- | --- | --- |
| Opus release | 3265 | 4608 | 70.9% | 83.1% | 80.9% | 48.5% |
| Qwen recipe, seen size | 4051 | 13824 | 29.3% | 27.4% | 32.9% | 27.6% |
| Qwen recipe, new size | 3601 | 13824 | 26.0% | 26.8% | 25.6% | 25.7% |

Source data · [classification.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/classification.csv)

Averaging the scores over replies gives one prediction per checkpoint. With the target recipe held out we identify the size of all twelve Qwen checkpoints. With the target size held out we recover the recipe for only three checkpoints.

Opus releases are farther apart in our opening features than Qwen recipes within a size. The mean squared distances, multiplied by 100, are 62.63 and 5.97 (Appendix B). The generation settings also differ.

## 2. A controlled comparison on identical questions

We use the checkpoints of [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1) so that we can withhold a training label and then verify the prediction. At each of three Qwen3.5 sizes (2B, 4B and 9B parameters), a common parent produced three specialists in mathematics, code and instruction following. Four ways to combine them give us twelve labeled checkpoints.

**Two weight merges.** Let P denote the parent and Tⱼ a specialist, with parameters in the same coordinates. We construct *Mean* by averaging the three specialists. We construct *Sum* by adding all three specialist changes to the parent ([Ilharco et al., 2023](https://arxiv.org/abs/2212.04089v3)). Both lie on the line

M(a) = P + a times the sum over specialists j of (Tⱼ − P). The coefficient is one third for Mean and one for Sum.

The line is in parameter space. How text changes along it is an empirical question.

**Two distilled students.** In both arms the student generates answers and receives token-level feedback from the specialist assigned to the training domain. *Unit* gives each domain unit weight. *Adaptive* rescales the feedback using its dispersion within each domain and batch. We use the checkpoints at 80 updates, holding the parent, teachers, training prompts and seed fixed within size. [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1) report that suitable fixed weights can achieve similar benchmark gains. We return to that alternative in Appendix E.

**The Initial panel.** We asked each checkpoint and four Opus releases (4.7, 4.8, 5 and 5.5) to solve, write code for and rewrite each of 96 elementary quantitative problems. Each task had two instructions. We balanced whether they appeared before or after the problem. This gives 576 user messages per model. We retain the first two draws for each, including refusals, incomplete answers and format errors. Only visible text enters the prediction. The open models and API used different generation settings (Appendix A).

**One predictor per task and wording.** We use kernel ridge regression with four indicator targets. The kernel averages prefix matches and two character trigram similarities on the first 128 characters. For training kernel matrix K and label matrix Y, the coefficient matrix solves

(K + I) W = Y. Each test answer receives one score per label by taking its kernel similarities to the training examples times W.

A test opening receives a vector of four scores by multiplying its similarities to training openings by W. These scores need not sum to one. We never supply the correct label, question identifier, teacher answer or token count at prediction time.

**Two distinct holdouts.** Each fit uses 48 questions and predicts the other 48. We swap the halves and combine the predictions. Each question stays together across models and tasks. In the *seen-size* condition the classifier has seen the same checkpoints answering different questions. At a *new size* we average predictions from the two other sizes. Both fits see all four recipes on different parents with different specialists. Using one other size at a time gives 25.5% across the six ordered comparisons. To predict size instead, we average three three-way classifiers trained on the three other recipes. They identify size in 58.4% of replies against a one-third chance reference. The sizes differ in their parent and specialist pool. We cannot isolate the effect of parameter count.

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

Source data · [crossfit.csv.gz](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/crossfit.csv.gz) · [classification.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/classification.csv)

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

Source data · [budget.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/budget.csv)

With 96 problems the three rules gave 3/12, 7/12 and 8/12. Balanced matching gave 0/4 at 2B and 4/4 at both 4B and 9B. It gave 3/12 and 8/12 on the two fixed halves. We tried centering after seeing these results. At 9B the correct match won only 43.2% of resamples (Appendix B).

## 4. Does the signal travel to another training project?

On a separate panel of 48 earlier questions (Prior), we matched three stages of training across two families. Given one checkpoint from supervised fine-tuning (SFT), one after direct preference optimization (DPO) and one after final reinforcement learning (RL), a classifier trained on Tülu 3 matched all three Olmo 3 checkpoints. The reverse match also worked. Neither test required teacher responses.

**A length-only comparison.** The shortest answers on average came from SFT, the longest from DPO, and the final RL stage lay between them. Sorting by character length gave every match correctly on both halves of Prior. This establishes that length suffices for the match. Which features the classifiers used remains open. Without the one-of-each constraint, the ridge classifier labeled all three Tülu checkpoints SFT. The lexical classifier, a logistic regression on word and character frequencies, did the same.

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

Source data · [alternatives.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/alternatives.csv)

**A change of format.** We applied the two stage classifiers to new questions organized in 24 templates. One format requested a short choice and another allowed the model to show its work. All eight combinations of classifier, transfer direction and format still came with one of each stage. Only one recovered the full assignment (Appendix C). The formats also changed the answer length limit.

**Specialist integration.** We classified the parent, a merge and a distilled student while holding out an entire project ([Wu et al., 2026](https://arxiv.org/abs/2608.27409v2), [Gao et al., 2026](https://arxiv.org/abs/2608.19098v1), [Li et al., 2026](https://arxiv.org/abs/2609.35347v1)). The ridge rule identified six of eighteen checkpoints independently with either choice of Qwen3.5 merge. In a separate comparison of a parent, a model trained jointly by RL on mixed domains and a distilled student, both classifiers achieved perfect balanced matches between the two sizes in [Wu et al. (2026)](https://arxiv.org/abs/2608.27409v2). Each got only one of three labels right in the multimodal project of [Trung et al. (2026)](https://arxiv.org/abs/2611.23034v2), evaluated here on text alone.

These are small sets of training histories. Repeated replies let us estimate how each checkpoint behaves on these problems. They add no independent examples of a training method. In particular, a stable ordering within a project can be useful for comparing candidates while failing on a new project.

## 5. A change of instruction can outweigh a change of release

To test the same services under a controlled change, we use a separate archive of coding requests on the 48 Prior problems. Each has two wordings. We compare the standard request with the same request followed by an instruction to start with Python code and explain only after the function. Each of four Opus releases answered once per wording and condition at limits of 512 and 1,536 tokens. The 1,536 replies came from a single batch. We first fix the classifiers trained on the initial 96 problems.

**A proposed recipe score changes sign.** Sum the Qwen classifier's two student scores and subtract its two merge scores. We average over classifiers fitted at the three sizes. This rule mislabeled seven of thirteen outside controls. It also mislabeled all three Qwen parents when we withheld their own size (Appendix C). Here we test how much it can move while the public release label stays fixed.

**Figure 4.** **The apparent shift from Opus 4.8 to 5 nearly vanishes when we request code first.** Each point averages 96 replies to the 48 coding problems. Whiskers give nominal 95% paired problem bootstrap intervals adjusted over 44 comparisons. The vertical scale is a difference of classifier scores. Neither sign establishes a method.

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

Source data · [code_sensitivity.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/code_sensitivity.csv)

At the 512-token limit, the score rose by 0.207 from 4.8 to 5 under the standard request. Asking Opus 5 to put code first reduced its score by 0.354, from +0.057 to −0.298, with the change computed before rounding. Tripling the limit gave a similar pattern, with a rise of 0.222 across releases and a drop of 0.353 within Opus 5. Under the code-first instruction, the 4.8 to 5 difference was just 0.006 and 0.001 at the respective limits.

**The release is still recognizable.** Our initial ridge classifier identified the release in 309 of 384 standard replies and 108 of 384 code-first replies at each limit. At 512 tokens a fixed lexical classifier using full replies retained 68.5% accuracy under the same change, versus 28.1% for the opening classifier. Refitting on code-first examples from other problems raised these figures to 82.0% and 58.3%, respectively (Appendix O). A failure to transfer can reflect which part of the reply the classifier sees.

This stress test was exploratory. The original 4.8 to 5 prediction failed on a different measure, and an earlier comparison with distillation proved sensitive to heading marks (Appendices F and G). These failures motivate a narrower test. We ask what a proposed reward rule would leave unchanged.

## 6. When would an AI grader change the outcome?

The classifier can change its prediction when the prompt changes and the release stays fixed. We now hold the prompt fixed and start from an explanation that makes a testable prediction. If a service only changes the weight it gives to failures, the relative frequencies of different passing answers should stay the same. Which answers count as tied depends on the grading rule.

Consider a math program that extracts a student's answer and checks it against a reference. In one training pipeline, an AI judge can rescue certain answers that the program rejects ([Huang et al., 2025](https://arxiv.org/abs/2505.22203v3)). In a contrasting experiment on instruction following, a judge can give a quality bonus only after the program awards positive credit ([Yoon et al., 2026](https://arxiv.org/abs/2610.19525v1), Section 5.4). Both use an AI grader. They offer different incentives on the same pair of replies.

**Where the graders disagree.** For a concrete illustration we used 294,551 pairs of DeepSeek R1 answers with complete grades from Math-Verify and Llama 3.3 70B Instruct ([Open R1 Team, 2025](https://huggingface.co/datasets/open-r1/OpenR1-Math-Raw/tree/8d393c2b3e26e522ba5a9f57ded43211a55e65c7)). The AI alone chose a winner in 99,233 pairs. The graders chose opposite winners in only 2,338. These are evaluation records, and we do not know which graders DeepSeek used in training.

**Table 2.** **Two kinds of ties distinguish four idealized rules.** The first two columns describe 101,571 selected pairs where the AI prefers one answer. Table 14 gives all outcomes. The remaining columns give the predicted winner for each reward rule. AI and Program designate the answers favored by those graders. The second-chance rule allows review of every program failure.

| Program grade | Pairs | Program | AI | Second chance | Pass bonus |
| --- | --- | --- | --- | --- | --- |
| Both fail | 38,711 | Tie | AI | AI | Tie |
| Both pass | 60,522 | Tie | AI | Tie | AI |
| Opposite winners | 2,338 | Program | AI | Tie | Program |

Source data · [rewards.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/rewards.csv) · [pairs.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/pairs.csv)

**The benefit of keeping both kinds of ties.** Write M and J for binary program and AI grades. A second chance pays max(M,J). A pass bonus pays M+MJ. If the program accepts both answers, a bonus can separate them, while a second chance leaves them tied. If it rejects both, the prediction reverses. Looking only at opposite winners would make the pass bonus indistinguishable from the program alone.

**A pair of observations.** Assume that, on a fixed prompt, training multiplies the odds of answer a relative to b by exp(β d), where d is the reward advantage of a and β is positive. One motivation is the unrestricted optimum under a penalty for departing from the starting policy ([Rafailov et al., 2023](https://papers.nips.cc/paper_files/paper/2023/hash/a85b405ed65c6477a4fe8302b5e06ce7-Abstract-Conference.html)). Draw independently from the two policies. Conditional on observing one of each answer, the odds that the later policy gave a are exactly exp(β d). The unknown starting odds cancel (Appendix I).

If the rewards tie, either order is equally likely. We can test this implication among the replies that pass a fixed checker, without knowing how often an AI judge would rescue a rejected reply. We do not have a trained-checkpoint result for the four grading rules. Appendix I describes the proposed calibration.

**Why the selection rule matters.** Consider a generator with three equally likely replies. A short one and a long one pass. A medium-length one fails. Draw twice independently and choose the shortest reply among those with the highest grade. Of nine equally likely outcomes, five return the short reply and three the long reply. If a second grader rescues the failure, five still return the short reply and just one the long reply. Only the failure's grade changed. The tie breaker changed the odds among the original passes. Our test therefore requires a common multiplier for all passes.

## 7. Comparing Opus releases on replies that pass the same check

Suppose a service starts with a fixed distribution of replies for each message. It can rescore rejected replies however it wants. Every accepted reply receives the same multiplier, which may vary by release and message. Normalizing within the accepted set cancels that multiplier. A style change among accepted replies would therefore challenge this account. The prediction concerns the selection of complete replies. A fine-tuned network can change how it phrases answers even when all earn the same reward.

**Matching replies.** We reconstructed the checker of [Huang et al. (2025)](https://arxiv.org/abs/2505.22203v3) using Math-Verify 0.7.0. We used the solve requests on Initial and on a second set of 96 different problems (Matched). Participating releases each received two wordings twice per problem. We paired replies to identical user messages by draw index. For each problem and pair of releases we took the first pair that both passed, checking the two wordings and then the draws within each. We recorded whether the reply contained the LaTeX command that begins a box around an expression, such as 19 inside a box. The checker uses boxes in extracting the answer. Under the proposed rule, if just one of two independent passing replies contains the marker, each release has probability 1/2 of being that one.

**Figure 5.** **Box use rose at 4.8 and fell at 5 among accepted replies.** Each side counts problems where only the earlier or only the later release used a box. The Pairs column includes agreements. The two panels use different problems. Each problem contributes at most one pair to each row. Opus 4.5 used a different thinking setting. We chose the marker after inspecting both panels. For 4.8 versus 5 neither batch-level comparison resolves the question.

| Step | Panel | Earlier only | Later only | Paired problems | Neither | Both | Adjusted p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 4.5 → 4.6 | Initial | 1 | 8 | 84 | 75 | 0 | 1 |
| 4.6 → 4.7 | Initial | 13 | 1 | 91 | 77 | 0 | 0.1684570312 |
| 4.7 → 4.8 | Initial | 1 | 44 | 83 | 37 | 1 | 2.405613486e-10 |
| 4.7 → 4.8 | Matched | 0 | 55 | 84 | 29 | 0 | 5.107025913e-15 |
| 4.8 → 5 | Initial | 30 | 3 | 72 | 24 | 15 | 0.0001289080828 |
| 4.8 → 5 | Matched | 26 | 5 | 77 | 26 | 20 | 0.01768195629 |
| 5 → 5.5 | Initial | 13 | 1 | 71 | 56 | 1 | 0.1684570312 |
| 5 → 5.5 | Matched | 17 | 2 | 73 | 52 | 2 | 0.06703186035 |

Source data · [invariance.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/invariance.csv) · [batches.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/batches.csv) · [matching.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/matching.csv)

For 4.8 and 5, 72 Initial problems supplied a pair of accepted replies. Of these, 39 agreed about box use. In the other 33, only 4.8 used a box 30 times and only 5 did so three times. The corresponding split was 26 to 5 among 77 Matched pairs. The differences in box use were 37.5 and 27.3 percentage points. Taking the last qualifying pair instead gave 38 versus 5 and 22 versus 4.

**How much evidence?** Under independent draws and problems, the two-sided sign probabilities for 4.8 versus 5 are 0.00013 and 0.0177 after adjusting for 92 comparisons. These are exploratory calculations. The correction covers the listed comparisons, leaving prior feature selection unaccounted for. No same-model repeat passed the threshold.

All 33 Initial disagreements came from one API batch. The Matched counts split across batches as 9 to 2, 8 to 1, 7 to 0 and 2 to 2 (Appendix J). These observations concern a fixed program chosen by the auditor. There is no evidence here that Anthropic used it.

## 8. The answer key changes which replies qualify for review

A tempting shortcut is to count how often a reply would reach an AI grader. On a fixed archive, we can change that count without changing a single reply.

**One value, two representations.** The [implementation](https://github.com/hkust-nlp/RL-Verifier-Robustness/blob/f2460fffa9f1526eae580c8b54027c5b9da30408/verl/workers/reward_manager/genRM.py) of [Huang et al. (2025)](https://arxiv.org/abs/2505.22203v3) skips empty answers and cases where both the extracted answer and the raw reference parse as numbers. Suppose a checker extracts 18 against a key of 19. The program rejects it and both strings are numeric, so the decision stands. Put the same key in a LaTeX box. The program compares the same mathematical expressions as before, but the raw key no longer parses as a number. The rejected reply now qualifies for review.

**Figure 6.** **Wrapping the key widens the Opus 5 minus 4.8 gap in potential referrals.** Each panel has 384 replies per release. Change subtracts the plain-key gap from the boxed-key gap. Bars are paired problem bootstrap intervals with nominal 95% joint coverage over six comparisons. The plain-key intervals include zero. We did not send any Opus replies to an AI judge.

| Key | Panel | Problems | Replies per release | Count gap | Gap (pp) | Low | High |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Plain | Initial | 96 | 384 | -7 | −1.82 | −7.03 | 2.86 |
| Plain | Matched | 96 | 384 | -8 | −2.08 | −8.59 | 4.17 |
| Boxed | Initial | 96 | 384 | 68 | +17.71 | 8.07 | 27.08 |
| Boxed | Matched | 96 | 384 | 53 | +13.80 | 2.60 | 24.74 |
| Change | Initial | 96 | 384 | 75 | +19.53 | 10.68 | 28.13 |
| Change | Matched | 96 | 384 | 61 | +15.89 | 6.77 | 25.00 |

Source data · [contrasts.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/contrasts.csv) · [routing.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/routing.csv) · [sensitivity.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/sensitivity.csv)

Across six Initial and four Matched releases, 140 of 3,840 replies qualified with a plain key. Boxing the keys raised this to 972. The 832 additional cases include 703 replies without a token-limit stop. This intervention is a stress test. Only 28 of 40,315 reference strings in the released training file contained a box.

**What accounts for the gap?** With boxed keys almost every program failure qualifies for review. On Initial the checker accepted 288 replies from 4.8 and 222 from 5. Yet a search for the expected number on the last nonempty line found 305 and 311 matches, respectively. The number may occur in intermediate work. A program rejection can also be an extraction error. Appendix J compares five ways of locating a number. None establishes solution correctness.

With a plain key, only 97 of 1,920 pairs of replies to an identical message and release include an answer eligible for AI review. With a boxed key 635 do. Neither count establishes how many decisions a judge would actually change.

The difference in box use in Figure 5 survives this change of reference format because the program's pass decision stays fixed. An attribution based only on referral rates would be sensitive to the auditor's own formatting choice.

## 9. What an auditor can conclude

**Different histories can have the same optimum.** Even knowing every response probability would generally leave the training history ambiguous. Consider a single binary question. Supervised fitting to examples with a three-to-one ratio of yes to no gives a yes probability of 3/4 at the unrestricted optimum. Start instead from equal probabilities and maximize expected reward minus the Kullback–Leibler divergence from that starting policy. A reward advantage of log 3 for yes gives the same optimum. For yes probability p, the respective objectives are

J₁(p) = 3 log p + log(1 − p). J₂(p) = p log 3 − p log(2p) − (1 − p) log(2(1 − p)).

Both are strictly concave with derivative zero at p=3/4. No number of additional answers distinguishes these histories. Related invariances arise in inverse reward learning ([Skalse et al., 2023](https://proceedings.mlr.press/v202/skalse23a.html)).

**Recognizing models and their teachers.** Prior work identifies model versions by active queries ([Pasquini et al., 2025](https://arxiv.org/abs/2407.15847v4)), attributes text among closely related models ([Modarres et al., 2026](https://arxiv.org/abs/2610.28434v1)) and tests for changes in a black-box system ([Dima et al., 2025](https://arxiv.org/abs/2504.12335v1)). Related studies trace a student's teacher ([Wadhwa et al., 2025](https://arxiv.org/abs/2502.06659v3)), score evidence of distillation with model references ([Rawat et al., 2026](https://arxiv.org/abs/2607.09692v1)), or compare responses with candidate teachers ([Jang et al., 2026](https://arxiv.org/abs/2609.32749v1)). Our classification target is the method used to combine specialists. We withhold teacher responses and test the attribution rule on previously unseen checkpoints. A failure here leaves the performance of those detectors on their own tasks open.

**Testing a serving hypothesis.** Model equality tests and relay audits compare observed behavior against a reference ([Gao et al., 2025](https://arxiv.org/abs/2410.20247v2), [Miao et al., 2026](https://arxiv.org/abs/2610.37086v1)). Tests of convex sets of distributions address compatibility with mixtures ([Chau et al., 2025](https://arxiv.org/abs/2410.12921v2)). Kernel methods for product mixtures can use tensor rank to learn about latent components ([Sgouritsa et al., 2013](https://arxiv.org/abs/1309.6860v1)). We use exchangeability in two ways. A tie under an external program lets us compare replies within a grade. In a separate test we ask whether four release labels can share just three distributions of full replies per prompt (Appendices K and L). Both tests depend on sampling assumptions.

**Why the version boundary remains ambiguous.** A pretraining difference can change the response to subsequent tuning ([Lu et al., 2026](https://arxiv.org/abs/2607.25063v1)). We have no intermediate Opus checkpoints with a verified common parent, and version names provide no training chronology beyond the release order. The change from 4.7 to 4.8 could reflect the base model, later tuning, instructions, inference settings or several together. This study does not measure hidden reasoning.

**Implications for model development.** Save a shared baseline and intermediate checkpoints for each training seed. Compare graders on the same candidates before looking at aggregate gains. When the program ties, separate pairs of passes from pairs of failures. These two groups make opposite predictions for a second chance and a pass bonus. In a deployment study, keep the answer extractor and reference serialization fixed. A formatting change alone shifted the observed 4.8 to 5 referral gap by 19.5 and 15.9 percentage points.

A convincing attribution would need to predict the intervention on unseen training runs, withstand changes in serving conditions and withhold a label when the intervention never occurred. Our controls failed that standard. We can challenge specific explanations for the observed changes. The evidence leaves the Opus training recipes unresolved.

## References

- Aggarwal et al. (2026). [Reasoning over mathematical objects: on-policy reward modeling and test time aggregation](https://arxiv.org/abs/2603.18886v1)

- Biderman et al. (2023). [Pythia: A Suite for Analyzing Large Language Models Across Training and Scaling](https://proceedings.mlr.press/v202/biderman23a.html)

- Chau et al. (2025). [Credal Two-Sample Tests of Epistemic Uncertainty](https://arxiv.org/abs/2410.12921v2)

- Dima et al. (2025). [You've Changed: Detecting Modification of Black-Box Large Language Models](https://arxiv.org/abs/2504.12335v1)

- Doolittle and Chitambar (2021). [Certifying the Classical Simulation Cost of a Quantum Channel](https://arxiv.org/abs/2102.12543v1)

- Gao et al. (2025). [Model Equality Testing: Which Model Is This API Serving?](https://arxiv.org/abs/2410.20247v2)

- Gao et al. (2026). [Open-MOPD: Diagnosing and Fixing Capability Imbalance in Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2608.19098v1)

- Gretton et al. (2012). [A Kernel Two-Sample Test](https://jmlr.org/papers/v13/gretton12a.html)

- Huang et al. (2025). [From Accuracy to Robustness: A Study of Rule- and Model-based Verifiers in Mathematical Reasoning](https://arxiv.org/abs/2505.22203v3)

- Ilharco et al. (2023). [Editing Models with Task Arithmetic](https://arxiv.org/abs/2212.04089v3)

- Jang et al. (2026). [Retrospective Distillation Attribution via Normalized Response Similarity](https://arxiv.org/abs/2609.32749v1)

- Lambert et al. (2025). [Tulu 3: Pushing Frontiers in Open Language Model Post-Training](https://arxiv.org/abs/2411.15124v5)

- Li et al. (2026). [Beyond Teacher Assignment: Domain-Normalized Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2609.35347v1)

- Lu et al. (2026). [Similar Models Learn Differently: Final-Window Pretraining Shapes Post-Training Beyond SFT](https://arxiv.org/abs/2607.25063v1)

- Miao et al. (2026). [Is Your LLM Relay Serving What It Claims? A low-cost and high-power test for LLM Relay Auditing](https://arxiv.org/abs/2610.37086v1)

- Modarres et al. (2026). [Every Model Leaves a Trace: Multi-Resolution LLM Fingerprinting](https://arxiv.org/abs/2610.28434v1)

- Open R1 Team (2025). [OpenR1-Math-Raw](https://huggingface.co/datasets/open-r1/OpenR1-Math-Raw/tree/8d393c2b3e26e522ba5a9f57ded43211a55e65c7)

- Pasquini et al. (2025). [LLMmap: Fingerprinting For Large Language Models](https://arxiv.org/abs/2407.15847v4)

- Rafailov et al. (2023). [Direct Preference Optimization: Your Language Model is Secretly a Reward Model](https://papers.nips.cc/paper_files/paper/2023/hash/a85b405ed65c6477a4fe8302b5e06ce7-Abstract-Conference.html)

- Rawat et al. (2026). [Reference-Based Distillation Detection in LLMs](https://arxiv.org/abs/2607.09692v1)

- Sgouritsa et al. (2013). [Identifying Finite Mixtures of Nonparametric Product Distributions and Causal Inference of Confounders](https://arxiv.org/abs/1309.6860v1)

- Skalse et al. (2023). [Invariance in Policy Optimisation and Partial Identifiability in Reward Learning](https://proceedings.mlr.press/v202/skalse23a.html)

- Team Olmo (2026). [Olmo 3](https://arxiv.org/abs/2512.13961v2)

- Trung et al. (2026). [M3OPD-Reasoner: An Open Recipe for Post-Training Multimodal Reasoning with Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2611.23034v2)

- Wadhwa et al. (2025). [Who Taught You That? Tracing Teachers in Model Distillation](https://arxiv.org/abs/2502.06659v3)

- Waudby-Smith and Ramdas (2022). [Estimating means of bounded random variables by betting](https://arxiv.org/abs/2010.09686v7)

- Wu et al. (2026). [Consolidating RLVR Capabilities Across Domains: A Deep Dive into Fusion Paradigms](https://arxiv.org/abs/2608.27409v2)

- Yoon et al. (2026). [Diagnosing and Correcting Reward Hacking in Verifiable Instruction Following](https://arxiv.org/abs/2610.19525v1)

## A. Questions, fitted predictors and sampling

**Question panels.** The [initial panel](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/replication/situations.tsv) contains 24 problems in each of four groups covering discrete quantities, rates, geometry and short records. For example, a reading club has 173 books, puts seven in a box and leaves the remainder on a desk. One task asks how many boxes can be filled. Another requests reusable code. A third asks for an exercise for a student, without its solution. The two rewriting instructions differ in whether they ask for a heading. There is no answer key in the classifier input.

The [matched panel](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/confirm/situations.tsv) contains 96 different problems with the same six instructions and a new assignment of their positions. For each panel, the two wording positions form four possible pairs, each occurring six times per topic. Within each of the sixteen strata the matched two-fold analysis takes the first three cases in file order and the final three. A fit uses 48× 4× 2=384 examples for each task and wording. A fit on a full panel uses 768. The [earlier panel](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/evidence/routing/scenarios.tsv) uses twelve evaluation questions per topic and different instructions with fixed placement by wording. It supplies 48× 6× 4=1,152 replies per checkpoint.

**Collection.** These are retrospective analyses of OpenBench runs. We used separate conversations with fixed user messages and no tools. For the solve, code and rewrite tasks, open models used vLLM, temperature 0.6, top-p 0.95 and a 64-token limit. We used non-thinking configurations in the main Qwen comparison. The Anthropic Batch requests used low effort and a 512-token limit. We set thinking to adaptive from Opus 4.6 onward and disabled it for 4.5. The [initial design](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/shift/design.py) and [matched design](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/confirm/design.py) give the API identifiers. They denote observed services. We cannot fix an unobserved backend. The four-way comparisons use only 4.7 onward.

**Features.** Apply NFKC normalization, trim both ends and keep up to 128 characters. For the first two views fold case, replace digit runs with a number sign and collapse whitespace. View one averages exact prefix matches at 1, 4, 12 and 32 characters. View two gives the cosine similarity of padded character trigram counts. View three uses trigram cosine after replacing words by capitalization classes, digits by a common symbol and whitespace by a space or newline. Average the three kernels. No preprocessing uses held-out labels.

**Table 3.** **Changing the text representation leaves the transfer problem.** Per-reply accuracy uses four labels and the shared question folds. The last columns give correct checkpoint labels for the full-text lexical rule, independently or with one of each. Full replies have different generation limits across collections.

| Prediction | Ridge | Lexical 128 | Lexical full | Separate | Balanced |
| --- | --- | --- | --- | --- | --- |
| Opus release | 70.9% | 65.2% | 68.6% | 4/4 | 4/4 |
| Qwen recipe, seen size | 29.3% | 29.0% | 29.3% | 7/12 | 12/12 |
| Qwen recipe, new size | 26.0% | 26.2% | 26.3% | 3/12 | 9/12 |

Source data · [classification.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/classification.csv) · [alternatives.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/alternatives.csv)

Our lexical comparison adapts the feature families of [Modarres et al. (2026)](https://arxiv.org/abs/2610.28434v1). We combine word unigrams and bigrams with character 3–5 grams. Term frequency times inverse document frequency is fitted separately on the training documents of each fold, retaining case and requiring document frequency at least two. The two blocks are separately normalized to unit length where nonempty. Multinomial logistic regression uses an intercept and the default unit inverse regularization strength in scikit-learn 1.7.2. We average probabilities across reference groups for transfer. We made no validation search.

**Aggregation.** Scores are rounded to eight decimals before summarizing. Exact ties share credit. For the binary comparison we sum the two scores for each broad class. With two of each class, we choose the largest sum over the six balanced assignments. All accuracies refer to a fixed roster. Repeated predictions on the same replies under different rules never count as additional calls.

**Reproducibility.** The [analysis repository](https://github.com/BrandeisPatrick/openbench/tree/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths) gives the protocols in order, model revisions, sampling settings and numerical inputs. Run `python -m experiments --check` from the repository root to include the [grading analysis](https://github.com/BrandeisPatrick/openbench/tree/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders). Public replay begins with similarities, held-out scores and numerical grades. Refitting on the original text requires private responses. The analyses use existing model runs and published evaluations.

## B. Separating the effects of the cohort and the number of questions

Consider a set of four checkpoints of a single size. Comparing each with the group average removes a tendency to apply one label to all four. It also uses information unavailable to an auditor who has access to just one target. Even without knowing the label counts, the auditor encounters a balanced sample in this experiment.

**Table 4.** **The composition of the group matters.** Counts give correct predictions from twelve checkpoints. Stability is the percentage of problem resamples for which the correct assignment uniquely maximizes total score at that size. Resampling holds fitted scores fixed.

| Panel | Size | Separate | Centered | Balanced | 2B | 4B | 9B |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Initial | Seen | 8 | 10 | 12 | 99.4% | 91.7% | 86.7% |
| Initial | New | 3 | 7 | 8 | 0.4% | 76.5% | 43.2% |
| Prior | Seen | 4 | 6 | 10 | 99.5% | 39.0% | 37.9% |
| Prior | New | 3 | 6 | 7 | 0.0% | 32.8% | 83.1% |

Source data · [cohort.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/cohort.csv)

On the two fixed 48-problem halves of the initial panel, balanced matching at an unseen size gave 3/12 and 8/12. Omitting one target from the centering mean and scoring all four gave seven or eight correct on the full panel. For Prior this range was four to six. Using only the parent and the two longer-trained students to estimate the mean on Prior gave four correct.

**Question variation.** We drew 20,000 paired resamples with replacement within topic and evaluation fold for the initial panel and within topic for Prior. The central 95% of initial per-reply accuracies were 69.2–72.5% for Opus release, 28.8–29.8% for known-size recipes and 25.5–26.6% at a new size. Thus the transferred scores contain a small systematic advantage on this panel. These ranges omit variation in fitted rules, model families and training seeds. The question-count curves use separate uniform permutations without replacement, taking the first 1, 4, 16, 48 and 96 questions each time.

**Broader labels.** Pooling both merges versus both students gave 52.3% per reply at a seen size and 51.3% at a new one. Prior, using the entire initial panel for fitting, gave 51.4% and 50.1%, respectively. Each panel supplies 13,824 replies, with a 50% chance reference.

**Scale of the intervention.** The average opening distance across six pairs per size is much smaller for Qwen than for Opus. As an illustration, let a synthetic service use the requested Opus release with probability a and otherwise sample uniformly from all four releases. Each mean feature difference shrinks by a. For fixed classifiers, average accuracy above 25% shrinks by the same factor. This follows because the random release is independent of the requested label.

**Table 5.** **A scale check, calculated without new replies.** Retain Opus is the value of a making the average squared distance match the target. The last column is the resulting expectation for the original Opus classifier. No new classifier is fitted.

| Target separation | Mean distance | Retain Opus | Expected accuracy |
| --- | --- | --- | --- |
| Qwen 2B | 3.34 | 23.1% | 35.6% |
| Qwen 4B | 12.51 | 44.7% | 45.5% |
| Qwen 9B | 2.05 | 18.1% | 33.3% |
| Qwen mean | 5.97 | 30.9% | 39.2% |
| Opus | 62.63 | 100.0% | 70.9% |

Source data · [scale.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/scale.csv)

Matching a single average leaves the directions, noise and shape of the changes free to differ. The resulting accuracy is a counterfactual calculation, with no claim that the real service mixes replies.

## C. Controls for label balance and the question format

**Changes to the four-way comparison.** With the same fits at a new size, scoring the two unused draws gave 25.3% per reply. Reversing the position of both instructions gave 26.2%. Both yielded three correct independent labels and six balanced labels out of twelve. Subtracting the matching parent's score vector from each checkpoint on the original questions gave four correct independent labels. A common subtraction leaves the eight balanced labels unchanged.

**A binary rule with a rejection option.** We used earlier questions to ask whether a merge or student label was warranted. For each checkpoint, average the pooled student score minus the pooled merge score. Resample whole problems 20,000 times within topic. Require a two-sided percentile interval excluding zero, Bonferroni-adjusted over 45 targets. These are 21 Qwen targets including the parents and longer runs, 20 other open checkpoints and four Opus releases on the matched panel. We required every known binary target to be classified correctly and no clear decisions outside the menu.

**Table 6.** **The binary rule issued ten false labels on sixteen controls.** The first two rows have known labels. The last two contain models outside both classes, so abstaining is the desired outcome. The four Opus labels have unknown histories and are excluded from the counts.

| Target | Checkpoints | Correct | Wrong label | Abstain |
| --- | --- | --- | --- | --- |
| Qwen, other sizes | 18 | 8 | 10 | 0 |
| Other projects | 7 | 2 | 2 | 3 |
| Qwen parents | 3 | — | 3 | 0 |
| Other controls | 13 | — | 7 | 6 |

Source data · [choices.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/choices.csv)

The original adjustment leaves about eleven resamples per tail. Extending each random stream to one million draws changes one abstention to a correct label for the multimodal student. Its lower endpoint moves from −0.00021 to +0.00040. The ten false calls remain.

**Three-label transfers.** We use the multi-teacher students of [Wu et al. (2026)](https://arxiv.org/abs/2608.27409v2) at 4B and 8B, [Gao et al. (2026)](https://arxiv.org/abs/2608.19098v1)'s final SmolLM3 student at 3B and Unit at 80 updates for [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1). We average scores within project, then equally across other projects. SmolLM3 uses a local merge at coefficient 0.6. For mixed RL we transfer between Wu sizes and from both to [Trung et al. (2026)](https://arxiv.org/abs/2611.23034v2)'s 9B project, using its distilled student before further RL. Familiar tests cover only the Wu models.

**Table 7.** **How often the full stage order survived.** Each direction gives the number of correct labels out of three. Stability is the share of 20,000 resamples in which the correct complete assignment uniquely wins, keeping predictions fixed.

| Task | Rule | To Tülu | To Olmo | Tülu stability | Olmo stability |
| --- | --- | --- | --- | --- | --- |
| Prior | Ridge | 3/3 | 3/3 | 100.0% | 100.0% |
| Prior | Lexical | 3/3 | 3/3 | 88.3% | 53.0% |
| Short | Ridge | 1/3 | 1/3 | 10.1% | 0.9% |
| Short | Lexical | 1/3 | 0/3 | 24.5% | 0.0% |
| With work | Ridge | 0/3 | 1/3 | 18.4% | 0.0% |
| With work | Lexical | 3/3 | 1/3 | 100.0% | 0.0% |

Source data · [assignment.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/assignment.csv)

Tülu 3 8B and Olmo 3 Instruct 7B differ in RL objectives. Olmo includes general chat ([Lambert et al., 2025](https://arxiv.org/abs/2411.15124v5), [Team Olmo, 2026](https://arxiv.org/abs/2512.13961v2)). Prior splits each topic into two groups of six, keeping all four draws. For transfer to new formats, we fit on all 48 Prior problems of one family and average its six classifiers on the other. For each of six checkpoints and 24 templates, Short gives 1,152 replies at a 24-token cap and With work gives 72 at 512 tokens. Both use two draws per request. We retain all 176,256 replies. We resample within topic and fold on Prior and by template within topic elsewhere. Mean lengths on Prior in SFT, DPO and RL order were 200, 253 and 245 characters for Tülu and 224, 244 and 235 for Olmo. Length matched all stages in one of four transfers to the new formats.

## D. Can a third checkpoint reveal the method?

A second approach uses the order of the changes. Consider a parent A, intermediate checkpoint B and endpoint C. If training has its largest effect early, B should be closer to C. For a merge at one third of the final strength, we expect B closer to A if the effect is roughly linear. This prediction was recorded before computing the three-checkpoint scores, using previously studied outputs.

For each prompt let D(A,B) be 100 times the squared distance between mean opening features. We average equally over prompts. Our timing score F=D(A,B)−D(B,C) is positive when the earlier change is larger. The merge path runs from the parent through Mean to Sum. The two student paths go through 80 and 160 updates of the same rule.

**Figure 7.** **The timing test failed on the 2B Unit path.** Circles give F on the 96 initial problems. Bars show nominal 95% bootstrap intervals adjusted over nine paths. Diamonds use the Prior panel. The 2B Unit interval is [−0.61,2.42]. Both panels use four draws per prompt.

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

Source data · [timing.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/timing.csv)

All nine initial signs agreed with our predictions. We also required all nine adjusted intervals to exclude zero and all nine signs to persist on Prior. Only eight met each condition. Averaging question-level estimates equally over six published benchmarks gave all nine predicted signs at both output limits (Appendix E). The two types of path still place the middle checkpoint at different fractions of the span.

**An alternative with no intermediate training.** Suppose each request to B returns an answer from C with probability t and from A otherwise. Then

F = (2t − 1) D(A,C) for a constant routing probability t.

Choosing t equal to one third or two thirds reproduced the corresponding signs on all 18 simulated paths. Five intervals excluded zero when adjusting over nine paths at each mixing probability. Appendix K tests a routing explanation directly.

## E. Timing, checkpoint spacing and equal-duration controls

**Estimator.** For m independent replies per checkpoint and prompt, the estimator of squared maximum mean discrepancy ([Gretton et al., 2012](https://jmlr.org/papers/v13/gretton12a.html)) is

D(A,B) = 100 times (mean within A over distinct draws + mean within B over distinct draws − twice the cross mean).

Keep negative estimates. Each Qwen path uses four draws per prompt. Simulations use two endpoint draws for measurement and route to the other two draws by index. We resample whole problems within topic 20,000 times, sharing indices across conditions. For nominal percentile intervals conditional on the checkpoints, divide each 2.5% tail by nine for Qwen timing and by six for Opus.

**Published grades.** We reanalyzed [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1)'s [released records](https://github.com/LiXin97/DN-MOPD/tree/7a973203a765f6d54ec6e5457debd5015f90b667/reproduce). The kernel is the product of two pass indicators. AIME 2025 and 2026 each contribute 30 questions with 64 draws, LiveCodeBench v5 and v6 contribute 167 and 175 with six draws, IFEval and IFBench contribute 541 and 300 with sixteen. Give the six suites equal weight. We also omit cross-model products at equal draw positions because seeds were shared. Both calculations give the predicted timing direction for all nine paths under both limits. Dropping equal positions leaves seven of nine adjusted intervals clear of zero at each limit.

**Table 8.** **A paired comparison can succeed on accuracy alone.** For three sizes and three seeds, classify both students separately or match one of each, excluding products at the same draw position. Accuracy uses only the overall mean pass rate. The final two columns count how often the first named model wins the Adaptive label against the second.

| Cap | References | Alone | Paired | Accuracy | Fixed vs Unit | Adaptive vs fixed |
| --- | --- | --- | --- | --- | --- | --- |
| 16,384 | Same size | 14/18 | 9/9 | 9/9 | 6/6 | 4/6 |
| 16,384 | Other sizes | 9/18 | 9/9 | 9/9 | 6/6 | 3/6 |
| 8,192 | Same size | 16/18 | 9/9 | 9/9 | 6/6 | 3/6 |
| 8,192 | Other sizes | 9/18 | 9/9 | 9/9 | 6/6 | 4/6 |

Source data · [matches.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/matches.csv) · [baselines.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/baselines.csv)

Assign each 80-update student to the nearest 160-update reference on these questions, averaging distances when two sizes supply references. The references use seed 42 and the targets use seeds 42–44. For seed 42 at a given size each reference continues its corresponding run. Two additional fixed alternatives at seed 42 use constant multipliers or the adaptive rule's initial multipliers. Both can mimic the direction of adaptive weighting.

**Table 9.** **Pretraining can also give a larger early change.** Counts out of sixteen Pythia runs where F is positive at each position. The last column counts sign changes between the outer two positions, keeping endpoints fixed. The windows reuse runs.

| Updates | Shots | One third | Half | Two thirds | Changed sign |
| --- | --- | --- | --- | --- | --- |
| 23k to 143k | 0 | 11 | 12 | 14 | 3 |
| 23k to 143k | 5 | 11 | 14 | 14 | 3 |
| 13k to 133k | 0 | 11 | 12 | 13 | 4 |
| 13k to 133k | 5 | 13 | 14 | 15 | 2 |
| 3k to 123k | 0 | 16 | 16 | 16 | 0 |
| 3k to 123k | 5 | 16 | 16 | 16 | 0 |

Source data · [pretraining.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/pretraining.csv)

**Pretraining only.** We use the published [Pythia evaluations](https://github.com/EleutherAI/pythia/tree/a19eecb807ec2c79a39ebf18108816e6ffffc1d5/evals/pythia-v1) ([Biderman et al., 2023](https://proceedings.mlr.press/v202/biderman23a.html)) at eight sizes, each with two training corpora. Here distance is the mean squared difference between eight task accuracies, scaled by 100. All six runs of 2.8B or more have positive signs in the first window at every position and both shot counts. The same coarse measure on the six Qwen suites gives eight and seven of nine predicted signs at the longer and shorter limits. This check uses task means and cannot establish a pretraining origin for any Opus change.

## F. Comparing an Opus update directly with an open intervention

We can also compare changes in behavior directly. In an earlier exploratory analysis we defined three changes at each Qwen size. Distill compares the parent to Unit at 80 updates. Reweight compares Unit to Adaptive at the same training step. Merge compares Mean to Sum. Each change has a direction, and reversing it negates the comparison.

Within a problem and wording, subtract the average feature vector over the three tasks from each task's vector. Let Oₜₛ and Qₜₛ be the changes in these centered means for task t and wording s, using an Opus pair and a Qwen pair. Average the Qwen changes over the reference sizes. We cross the two wordings to obtain the per-problem score

The score is 50 times the average inner product of an Opus change with the Qwen change on the same task in the other wording.

This score is large when the two changes point in the same direction and both are large. It has no probability interpretation. We average over the 96 initial problems.

**Table 10.** **The highest score picked five of nine known changes.** Each row substitutes a known Qwen intervention for the Opus update. Columns use references from the two other sizes. The screen requires the leading score and both of its advantages to have lower bounds above zero.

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

Source data · [identification.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/alignment/results/identification.csv)

For the screen we adjust the paired problem bootstrap over three scores and three contrasts per row. We devised this open-model check after seeing the Opus comparisons. The only retained decision assigns Merge to a known 2B distillation change. Applying the same screen to the five adjacent Opus updates leaves no decisions.

**Table 11.** **The Opus 5 to 5.5 comparison with Distill depends on formatting.** Intervals adjust over fifteen combinations of three open changes and five Opus updates within each feature choice. Sensitivity checks reuse the same answers.

| Features or pairing | Score | Adjusted interval |
| --- | --- | --- |
| All views | +0.069 | [0.006, 0.126] |
| Headings removed | −0.003 | [−0.070, 0.060] |
| 64 characters | +0.086 | [−0.016, 0.187] |
| Trigrams only | +0.014 | [−0.062, 0.079] |
| Same wording | +0.065 | [−0.003, 0.132] |

Source data · [intervals.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/alignment/results/intervals.csv)

At 5 to 5.5 the original comparison with Distill was positive. The advantage over Merge was only +0.040 with adjusted interval [−0.039,0.118]. Deleting an initial sequence of one to six heading marks and following whitespace reduced the score from +0.069 to −0.003. We made this change after observing the original effect. It limits what can be inferred from the similarity.

## G. Adjacent releases and sensitivity to instruction placement

Our [original prediction](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/shift/protocol.md) that the 4.8 to 5 update would exceed both neighbors on a task-dependent measure failed. With the opening distance D, the largest observed change came one step earlier. These comparisons measure the beginning of a reply. They do not rank reasoning ability.

**Figure 8.** **The largest observed distance was from 4.7 to 4.8.** Each version contributes 1,152 replies on each 96-problem panel where present. The first two updates have no matched panel. Thinking was disabled for 4.5 and adaptive thereafter.

| Update | Initial | Matched |
| --- | --- | --- |
| 4.5 to 4.6 | 56.48 | — |
| 4.6 to 4.7 | 70.09 | — |
| 4.7 to 4.8 | 74.30 | 78.71 |
| 4.8 to 5 | 42.89 | 42.69 |
| 5 to 5.5 | 45.03 | 46.45 |

Source data · [timing.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/timing.csv)

The 4.7 to 4.8 distance exceeded the 4.8 to 5 distance by 31.4 units on Initial and 36.0 on Matched. Adjusted intervals were [24.7, 37.8] and [30.4, 41.8]. The lead over 4.6 to 4.7 on Initial was less clear at 4.2 units [−2.6,10.7].

**Table 12.** **The most frequent error was calling 4.8 a 5.** Predictions on Matched from the initial ridge fit. Each row contains 1,152 replies. Release columns give predicted counts.

| True label | 4.7 | 4.8 | 5 | 5.5 | Correct |
| --- | --- | --- | --- | --- | --- |
| 4.7 | 821 | 144 | 55 | 132 | 71.3% |
| 4.8 | 66 | 711 | 266 | 109 | 61.7% |
| 5 | 63 | 55 | 960 | 74 | 83.3% |
| 5.5 | 56 | 141 | 102 | 853 | 74.0% |

Source data · [releases.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/releases.csv)

The classifier got 3,345 of 4,608 correct (72.6%). Reversing the panels gave 72.7%. These two directions share data.

**A second perturbation.** On the matched panel we also presented each coding instruction on the opposite side of the problem. The remaining tasks did not change. The classifier retained 72.3% accuracy. Restricting the original comparison to a single draw per release gave 72.3% for the first draw and 73.0% for the second.

**Table 13.** **Changing the position of the code instruction leaves the direction of the Qwen score unchanged.** These three-task means use 1,152 replies per release. Intervals use the 45-comparison adjustment of Appendix C, repeated for the alternate placement. Non-code answers are shared.

| Opus | Assigned | Assigned interval | Reversed | Reversed interval |
| --- | --- | --- | --- | --- |
| 4.7 | −0.043 | [−0.057, −0.029] | −0.042 | [−0.056, −0.028] |
| 4.8 | +0.032 | [0.018, 0.045] | +0.031 | [0.019, 0.044] |
| 5 | +0.051 | [0.041, 0.063] | +0.049 | [0.039, 0.059] |
| 5.5 | +0.026 | [0.014, 0.037] | +0.025 | [0.013, 0.037] |

Source data · [choices.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/choices.csv)

The student-minus-merge score changed sign at 4.8 when averaged over all three tasks. On the separate coding problems with standard wording it changed sign at 5. The sign cannot locate a change of training method when the inferred transition itself depends on the problem set and requested format.

## H. A corpus of paired grades and the limits of transfer

**Coverage.** We read grade and grouping columns from the 39 shards of [OpenR1-Math-Raw](https://huggingface.co/datasets/open-r1/OpenR1-Math-Raw/tree/8d393c2b3e26e522ba5a9f57ded43211a55e65c7). The dataset contains 516,499 problems with 1,209,403 DeepSeek R1 answers. All three grade vectors are complete on 376,956 problems with 944,106 answers. We recover the card's totals of 613,535 original-key passes, 679,358 reparsed-key passes and 602,766 AI passes. Llama also produced the reparsed keys. Its errors can therefore be shared between the second and third readings.

**Table 14.** **Most changes involve a tie.** Both rows use the same 294,551 complete pairs and Llama judgments. Program only and AI only count strict preferences by one grader when the other tied. With original keys, both graders chose a winner on 7,105 pairs and disagreed in 32.9% of these.

| Key | Both tie | Program only | AI only | Same winner | Opposite |
| --- | --- | --- | --- | --- | --- |
| Original | 180,282 | 7,931 | 99,233 | 4,767 | 2,338 |
| Reparsed | 183,725 | 4,488 | 101,586 | 3,687 | 1,065 |

Source data · [pairs.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/pairs.csv) · [coverage.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/coverage.csv) · [missing.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/missing.csv) · [macro.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/macro.csv)

Among complete pairs, the two original graders disagree on 225,140 of 589,102 replies (38.2%). They choose opposite winners on 0.79% of pairs. Of 420,305 two-answer problems, 125,754 lack program grades. Keeping the available AI preferences and assigning all possible binary grades to missing entries bounds the overall opposite-winner rate between 0.56% and 10.10%. Missingness is substantial. One source, Chinese school mathematics, supplies 248,753 of the complete pairs. Giving each of the eight sources equal weight changes the 0.79% complete-case rate to 0.48%.

**One selected answer.** Consider two hypothetical selectors on these pairs. One maximizes the program score. The other maximizes the larger of the two grades, with all rejected replies eligible for a second chance. Both break ties uniformly. Mark an answer if only the AI passes it. The share of marked selections rises from 20.54% to 28.43%.

On each problem the second selector adds probability only to marked answers. If there are existing passes, it expands the maximizing set to include those answers. If there are none, it either restricts a uniform choice to the marked answers or leaves it unchanged. Thus the gain in marked share equals the average total variation distance between choices. Even seeing both graded options and the selected index gives at most 53.94% accuracy for equal priors on one random pair. Seeing the selected answer's grades attains the same accuracy.

**Table 15.** **Conditional accuracy can fail to transfer.** The first two rates are equal-prior classification accuracies given the marked count. The last two are positive detection rates in a different experiment with two services. Percentages are exact sampling calculations averaged equally over sources. Values of 100.0% are rounded.

| Questions | Known rates | Other sources | Fallback flagged | Direct AI flagged |
| --- | --- | --- | --- | --- |
| 1 | 56.1% | 56.1% | 0.0% | 0.0% |
| 24 | 73.6% | 56.2% | 9.9% | 10.3% |
| 96 | 88.1% | 55.4% | 88.3% | 89.8% |
| 384 | 98.1% | 52.4% | 100.0% | 100.0% |

Source data · [transfer.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/transfer.csv) · [sampling.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/sampling.csv) · [separation.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/separation.csv)

**More selections.** We draw problems independently with replacement from a target source. For one service, compare two binomial likelihoods using either its source's true rates or those pooled over the other seven. Split likelihood ties equally. At 384 observations the latter detector is barely above chance. Repeated observations concentrate around the target rate, which may be on the same side of the learned threshold for both rules.

For two services, one per selector, draw independently from the options on the same problem. Count a detection when the marked share rises and a two-sided exact sign test on discordances rejects at 5%. We integrate the binomial switch count and then the directional count. Substituting a pure AI selector produces nearly the same detection rate. A positive result need not identify the rule.

## I. Conditional predictions, signal strength and a calibration design

Let P and Q denote the before and after distributions for one exact prompt. Take two candidates a and b with positive probability in both. Suppose a has reward advantage d and the after distribution multiplies the relative odds by exp(β d). Draw one independent reply from each distribution. Conditional on observing one of each, the odds of moving toward a are

P(b) Q(a) / [P(a) Q(b)] = [Q(a)/Q(b)] / [P(a)/P(b)] = exp(βd).

This is a conditional odds calculation. It requires no access to model probabilities. With two options, equal rewards give a fair switch direction even when the initial choice is strongly biased. If the baseline odds also change, the multiplier for that change appears in the same product. Altering the prompt to offer two options can itself change behavior. The model needs to hold for the prompts actually used.

**An idealized sample calculation.** Consider only the first two rows of Table 2, orienting each pair toward the AI choice. Assume independent observations with a known common probability p of switching toward that answer conditional on a switch when the rule favors it. A tie gives probability 1/2. Collect n switches per row. Each of four equiprobable rules corresponds to a distinct pair of probabilities. Given only the directions of these switches at fixed counts, the optimal average probability of identifying the rule is

[½ × Σ over k = 0,…,n of max(B(k, n, ½), B(k, n, p))]².

Here B is a binomial probability mass. The two decisions factor because the prior on the two binary choices is uniform and the data are independent given the rule.

With 48 switches in each group this gives 40.4%, 57.5% and 93.4% for p of 0.55, 0.60 and 0.75, respectively. These are [calculated rates](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/switches.csv). At a balanced baseline, a switch requires four calls on average. If the initial probability of a is 0.99 and p=0.60, the expected cost of a switch in a favored group rises to 121 calls. Waiting times could give further information about the policies. No such effect size is known for the checkpoints.

**Published comparisons.** In Tables 4 and 7 of [Aggarwal et al. (2026)](https://arxiv.org/abs/2603.18886v1), we compared gains from using a model grader in place of Math-Verify. In Table 4 the comparison is between four mathematical object tasks and two numerical tasks, excluding multiple choice. In Table 7 it is between physics and five contest math tests. Give each component equal weight within its group. Six differences favor the easier-to-verify group, one favors the harder group and one lies within 0.20 points of zero. We use 26.42 for the mean of the four GPT-OSS DeepScaleR object entries in Table 4, which prints 27.42. These eight contrasts share baselines. They do not establish a general rule about training data.

**A proposed check on trained models.** Four Qwen2.5-7B checkpoints use the same parent and math dataset ([Huang et al., 2025](https://arxiv.org/abs/2505.22203v3)). Three add different AI graders after selected failures. In our [prospective test](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/protocol.md), a checker accepts two equivalent renderings of 19 apples but rejects one for 19 pears. Across 20 noun pairs, we ask whether adding a grader attenuates the preference for the form the program accepts. The design checks wrong answers, presentation order, constrained choices, invalids and repeat variability. We verified 1,104 fixed checker decisions. In the apples example, the parser removes the noun when a text command encloses both the number and the noun. It keeps the noun for pears. When the text command encloses only the unit, the parser drops both nouns.

For each policy we subtract the share choosing the whole text form for removed nouns from its share for retained nouns. We compare the mean of the three hybrids with the program-only policy. We require successful recovery of correct forms by the judges, a positive lower interval endpoint across noun pairs, agreement on direction, and [specified controls](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/protocol.md). This planned study has only one program-only training run. Even success would require testing other families and training seeds.

## J. How the external checker reads Opus replies

**Reconstruction.** We derived [integer, decimal or exact fractional keys](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/answers.py) for 192 problems, expressing percentages in points. We used the published extractor, compared boxed forms with Math-Verify 0.7.0 and applied the numerical exception to the raw strings. The historical package version is unknown. Adding assistant delimiters left every extraction unchanged.

Each problem contributes four replies per release, two each to two instructions. Among 3,840 ordinary replies we count 2,865 program passes, three empty extractions and 972 other failures. Ten guarded or unresolved comparisons count as failures in these totals. Allowing them to be passes changes neither the 832 additional referrals nor the format effect on the release gap. Across 1,920 pairs of draws for an identical prompt and release, at least one reply qualifies for review in 97 pairs using the plain key and 635 using the boxed key. Another 192 replies with thinking disabled for 4.8 and 5 serve as controls.

**Matching and uncertainty.** For Figure 5, retain resolved pairs. For different releases, match the same prompt and draw number. For repeats, match draws one and two within the same prompt. Select one qualifying pair per problem in a fixed order using grades alone. Under independent draws from the same distribution conditional on the grade, the two directions of a disagreement are equiprobable. The two-sided tail sums both tails of the fair binomial, capped at one.

We examined eight adjacent comparisons, two setting changes, the disabled pair and twelve repeats. Two features (a box marker and a numeric extraction) on passes and failures give 92 tests. Only the four box comparisons on passes involving 4.8 against 4.7 or 5 cross the adjusted threshold. Removing problems with any cap or unresolved comparison for 4.8 and 5 gives 25 versus 1 and 20 versus 1. If only [batch majorities](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/batches.csv) are independent fair votes, one of two Initial batches and three of four Matched batches favor 4.8, with the others tied. The two-sided probabilities are 1 and 0.25.

For the comparison of 4.8 versus 5, the difference between 4.8-only and 5-only counts ranges from 13 to 45 on Initial and 2 to 43 on Matched over every way of selecting one passing pair per eligible problem. We took the [minimum and maximum](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/matching.csv) separately within each problem. Allowing unequal draw indices on the same wording widens the Matched range to 0–46 across 78 problems. These bounds allow selection after seeing box use. They are descriptive.

For Figure 6, resample 24 problems within each of four topics with replacement, retaining both releases, all draws and both key formats. Use 50,000 resamples and percentile endpoints at 0.05/12 and 1−0.05/12. Omitting every problem with a cap for either release retains 74 and 67 problems. The boxed-key gaps are then 17.6 and 15.7 points. These checks describe the observed problems and services.

**Table 16.** **The measured gap depends on where we look.** The first row counts program passes. The rest count matches to the expected number. Gap is Opus 5 minus 4.8 in percentage points. All rows omit two Matched problems with nonterminating fractions.

| Rule | Initial 4.8 | Initial 5 | Initial gap (pp) | Matched 4.8 | Matched 5 | Matched gap (pp) |
| --- | --- | --- | --- | --- | --- | --- |
| Checker pass | 288 | 222 | −17.2 | 301 | 248 | −14.1 |
| Marked number | 312 | 320 | +2.1 | 322 | 312 | −2.7 |
| Final line | 305 | 311 | +1.6 | 291 | 311 | +5.3 |
| Last number | 252 | 210 | −10.9 | 268 | 227 | −10.9 |
| Last three | 338 | 303 | −9.1 | 327 | 299 | −7.4 |
| Anywhere | 379 | 384 | +1.3 | 368 | 372 | +1.1 |

Source data · [mentions.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/mentions.csv) · [answers.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders/results/answers.csv)

**Independent searches.** We checked signed integer and decimal tokens on the final nonempty line, at the end of the number sequence, among the last three and anywhere. We added Marked number after inspecting the data. It requires one number in the final number-bearing simple box, using a bold span if there is no such box. Searching anywhere for other, different-valued keys in the same topic gives 13.7–16.4% incidental matches. We release [flags and calculations](https://github.com/BrandeisPatrick/openbench/tree/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders) without response text.

## K. Testing an explanation without knowing the sources

The simulated middle checkpoints in Appendix D reproduced both timing directions. Could the four Opus releases themselves simply vary how often they select among three unchanged sources? A source here is a probability distribution over complete replies to one exact user message. The distributions may be unknown and entirely different for another message. Within a message the releases share the same sources. Each release can mix them in its own proportions. The choice precedes generation and the selected reply is returned unchanged.

**A limit on recognition.** With s sources, a classifier given one reply from a uniformly chosen release has accuracy at most s/4. For any one source the probabilities of predicting the four labels sum to one. Its weight for each label is at most one, so its contribution to the sum of the four success probabilities is at most one ([Doolittle and Chitambar, 2021](https://arxiv.org/abs/2102.12543v1)). On 96 new problems with the original instructions (the matched panel), the initial ridge classifier reached 72.6%. This exceeds the two-source ceiling of 50% and falls below the three-source ceiling of 75%.

**A test using the order of replies.** Imagine the simpler case of two labels and one source. Give one answer from each label a numerical score for the first label. If the answers come independently from the same source, the first answer should win just as often as the second. Exchanging them reverses the sign of the score difference.

For k labels write fⱼ(y) for the score of label j on reply y. Build a matrix with one row per release and a final column of ones. At three labels, for example, the statistic is

S = sign of the determinant of the matrix with one row per reply y. Its entries are f₁(y) − f₃(y), f₂(y) − f₃(y) and 1.

For any k we subtract the last selected label's score from each of the first k−1 scores. Perfect indicator predictions give a positive sign. Exchanging two replies reverses it.

**Proposition 1.** For a fixed prompt, suppose k releases each return one independent reply by choosing from at most k−1 common sources. If the classifier was fixed independently of these replies, the expected determinant sign is zero.

**Proof.** Condition on the selected sources. Two releases must have selected the same source. Choose one such pair by its indices alone. Its replies are exchangeable given the other rows. The two orders thus have equal probability and opposite signs. Ties contribute zero. Averaging over the source choices proves the claim.

**A second construction.** With two independent answers from each label, we can dispense with the classifier. Use one answer per label for rows and the other for columns, in the same label order. Each entry is the opening similarity between the two answers. Conditional on the column replies, the same exchange argument applies. Appendix M specifies the averaging, numerical ties and sampling assumptions for both versions.

A positive result excludes a particular rule for selecting whole replies. A shared model with different instructions or decoding policies can produce several distinct distributions. Token-level routing and selection after reading an answer also fall outside this test.

## L. How often would the routing rule need exceptions?

Suppose that on some requests a service can depart from the shared sources and generate an arbitrary reply. How rarely can it do so, averaging equally over releases and prompts?

For each group of k labels, the sign has mean zero when all row replies follow the shared rule. Otherwise it is at most one. Its expectation is thus at most the probability that some row is exceptional. Averaging the union bound over all groups of size k gives

Average expected sign ≤ k times the mean exception probability.

With two replies per label, only row replies need to share sources. A lower bound on the mean sign divided by k gives a lower bound on the probability of an exception.

**Figure 9.** **The determinant tests constrain three-source routing.** The first sign uses one reply per label with a classifier fitted on the opposite panel. The second uses two for pairwise similarities. The bounds assume independent problems. The sign tests require same-source rows to be exchangeable given the other rows and, for the second test, the column replies. Replays can violate this condition. A threshold of 280 adjusts for fourteen tests including four lexical checks (Appendices M and N). With only batches independent, every bound is zero.

| Sources allowed | Statistic | Initial (%) | Matched (%) |
| --- | --- | --- | --- |
| 2 | Accuracy | 16.98 | 16.94 |
| 2 | Sign, 1 reply | 18.75 | 19.13 |
| 2 | Sign, 2 replies | 20.91 | 21.24 |
| 3 | Accuracy | 0.00 | 0.00 |
| 3 | Sign, 1 reply | 10.97 | 11.07 |
| 3 | Sign, 2 replies | 11.58 | 12.68 |

Source data · [thresholds.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/thresholds.csv)

For three sources, the sign test with one reply per label gives lower bounds of 11.0% and 11.1% on the two panels. The test using two replies gives 11.6% and 12.7%. These exploratory tests reuse replies. The adjustment is valid for fixed analyses under the stated assumptions. It cannot account for all the choices made after inspecting these archives.

**Dependence is consequential.** We observe the submission batches and the returned text. We cannot inspect the provider's sampling state. If we count only entire batches as independent, there are two observations on the initial panel and four on the matched panel. This analysis is inconclusive by construction. Even perfect separation could not clear our threshold with so few independent units.

**Changing instructions alone can trigger rejection.** Treat four ways to present the coding instructions as if they were four service labels. For 4.7 alone the two-reply test excluded three sources at the separate threshold of 160 over eight checks. The other three versions did not clear it. This produces a distributional signal within a single release label.

## M. Why the sign test works and when it fails

**A two-label example.** Write the two classifier scores as f₁(y) and f₂(y) and their difference as h(y). With one reply yᵢ for each label, the determinant of the matrix with rows (h(yᵢ),1) is h(y₁)−h(y₂). It has zero expected sign under exchangeability, even when ties have positive probability. For more labels the same proof uses a collision among the selected sources.

**Sampling and averaging.** The four labels are Opus 4.7, 4.8, 5 and 5.5. We take every subset of k labels, using k=3 to test two sources and k=4 to test three. For one reply per label, select one of two draws in each row. For the similarity test the unused draw supplies its column. Average over all 2ᵏ selections and subsets, then over six messages per problem. Denote the result by Xᵢ in [−1,1]. The one-reply rule needs exchangeability across same-source rows conditional on the other rows, the sources and the fitted rule. It can tolerate exact replays within a label. The two-reply test needs the same exchangeability given the column draws, which a replay may violate.

**Numerical convention.** Use sign zero for absolute determinants at most 10⁻¹⁰. Before computing a determinant, sort the rows lexicographically by their entries. Return zero on repeated rows. Otherwise restore the parity of the ordering permutation. Thus swapping a pair reverses the computed sign even near a numerical tie.

**Finite-sample test.** For a proposed upper bound b on the mean of the problem expectations, compute

E(b) is the average over λ = 0.1, 0.2, …, 1 of the product over problems i of [1 + λ (Xᵢ − b)/(1 + b)]. For accuracy use b as the denominator.

Every factor is nonnegative. With independent problems, conditional on any external fit, the expected product equals the product of expected factors. Their arithmetic mean is at most one under the proposed bound. By the arithmetic–geometric mean inequality so is their product. Hence the mean of the ten products has expectation at most one. This builds on bounded-mean tests by betting ([Waudby-Smith and Ramdas, 2022](https://arxiv.org/abs/2010.09686v7)). For accuracy, use a denominator of b>0 since the observations lie in [0,1].

By Markov's inequality the chance of reaching m/0.05 under the bound is at most 0.05/m. The statistic decreases with b. Invert it by bisection for a lower confidence bound L, using zero as a fallback for the positive part of the mean. For signs, L/k bounds the mean exception probability from below. For recognition use the positive part of L−s/4. Under independent draws a second interpretation follows by changing only the row laws to their closest shared-source approximation. The change in mean sign is at most twice the sum of total variation distances. Thus L/(2k) also lower-bounds average total variation to any such approximation.

**Table 17.** **Mean determinant signs and exception bounds.** Three labels test two sources and four labels test three. We give the original thresholds, 120 for the classifier with one reply per label and 80 for similarities with two. Batch E recomputes the two-reply statistic at zero with submission batches as units.

| Panel | Labels | Mean sign (1) | Mean sign (2) | Bound (1) | Bound (2) | Batch E |
| --- | --- | --- | --- | --- | --- | --- |
| Initial | 3 | 0.694 | 0.764 | 19.3% | 21.7% | 2.13 |
| Matched | 3 | 0.703 | 0.772 | 19.6% | 22.0% | 4.86 |
| Initial | 4 | 0.572 | 0.605 | 11.3% | 12.1% | 1.87 |
| Matched | 4 | 0.571 | 0.646 | 11.4% | 13.2% | 3.90 |

Source data · [sources.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/sources.csv) · [single.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/single.csv)

**Fraction of affected prompts.** For any prompt that admits three shared sources the expected four-label sign is zero. Elsewhere it is at most one. Its overall mean therefore lower-bounds the fraction of incompatible prompts. With the two-reply test and threshold 280, the lower bounds are 46.3% and 50.7% on the two panels of 576 messages. This concerns prompt distributions, separately from the fraction of exceptional requests. With independent draws the same argument applies to linear dependence of the four reply laws. Conditional on column replies, the expected sign is multilinear in the row laws. Expressing a dependent law as a linear combination of the others gives terms with duplicate laws, each zero by exchangeability.

## N. Sensitivity of the routing tests

**Multiplicity.** The first protocol has four tests with two replies per label. The second has six tests using a fitted classifier, counting each accuracy inversion once. These ten tests supply Figure 9. The joint threshold of 280 also covers four lexical accuracy bounds in Table 18. The later single-draw coding check in Appendix O uses 360 to include its four additional sign tests. All test families were selected retrospectively on previously studied data.

**Dependence.** Suppose each label replays its first reply as its second. Even with one common source, the similarity matrix is then a Gram matrix with positive determinant for linearly independent feature vectors. The classifier test needs just one reply per label at a time and avoids this particular problem. Both tests require assumptions across problems. The initial batches contained 4 and 92 problems. The matched batches contained 48, 24, 16 and 8. Weighting batches equally changes the estimand and leaves too few units for a positive bound.

**Table 18.** **Release accuracy on the opposite 96 problems.** Each row has 4,608 test replies. Percentiles use whole-problem resampling within topic, with fitted predictors fixed. The final column gives the separate analytic lower bound using threshold 280.

| Classifier | Test panel | Correct | Rate | 2.5% | 97.5% | Lower bound |
| --- | --- | --- | --- | --- | --- | --- |
| Ridge, 128 | Initial | 3349 | 72.7% | 71.1% | 74.2% | 67.0% |
| Ridge, 128 | Matched | 3345 | 72.6% | 71.1% | 74.0% | 66.9% |
| Lexical, 128 | Initial | 3122 | 67.8% | 66.2% | 69.3% | 62.4% |
| Lexical, 128 | Matched | 3200 | 69.4% | 68.0% | 70.9% | 64.0% |
| Lexical, full | Initial | 3359 | 72.9% | 71.3% | 74.4% | 67.2% |
| Lexical, full | Matched | 3489 | 75.7% | 74.3% | 77.1% | 69.9% |

Source data · [releases.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/releases.csv) · [lexical.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/lexical.csv) · [thresholds.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/thresholds.csv)

Full-text accuracy exceeded 75% only on the matched panel. Its lower bound stayed below 75%. Accuracy permits dependence among replies within a problem provided each shared source has the same marginal law across labels and the classifier was fixed independently of the test data.

**Table 19.** **How often the two-reply statistic reached 80 in 1,000 simulations.** Column headings give the probability of drawing from each release's own empirical distribution. Otherwise draw uniformly from a common pool of the first k−1 releases.

| Panel | k | 0% | 25% | 50% | 75% | 100% |
| --- | --- | --- | --- | --- | --- | --- |
| Initial | 3 | 0 | 0 | 318 | 1000 | 1000 |
| Initial | 4 | 0 | 0 | 0 | 999 | 1000 |
| Matched | 3 | 0 | 0 | 323 | 1000 | 1000 |
| Matched | 4 | 0 | 0 | 0 | 999 | 1000 |

Source data · [simulation.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/simulation.csv)

**Why the simulation design matters.** We resample with replacement from the two replies per release and message. At zero all marginals coincide. At half retention the four-label test never reaches 80. Hold three releases fixed instead and mix only the fourth with the first three. At half retention the test then clears 80 in all 1,000 trials on both panels. At zero it clears 80 in none. These are sensitivity checks on two-point empirical distributions.

For the four-label test this contrast follows from multilinearity. Applying the same mixture matrix to row and column laws multiplies expected sign by the square of its determinant. With retention t in all four rows and a shared pool, the determinant is t³. Varying only the fourth gives t. The two expected signs therefore scale as t⁶ and t².

**Instruction control.** On the matched coding problems treat the two instructions crossed with two positions as four service labels, keeping the underlying problem fixed. Test two and three shared sources at each release. We deliberately vary the user message here. We have no evidence about hidden instructions at the provider.

## O. Code order, token limits and refitting

**A separate archive.** The [coding archive](https://github.com/BrandeisPatrick/openbench/tree/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/delivery) supplies one Opus reply per label and exact request on the Prior problems. Each problem has two wordings at two limits, with and without the [added instruction](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/delivery/design.py) “Start with the Python code itself. Put any explanation after the complete function.” We retain all replies including one empty refusal.

**Table 20.** **Asking for code first lowered release accuracy by 52.3 percentage points.** The original ridge classifier stays fixed. Each comparison pairs the same 48 problems and 384 replies per condition. Intervals are nominal 95% paired bootstrap intervals adjusted over the four contrasts.

| Contrast | Held fixed | Change | Lower | Upper |
| --- | --- | --- | --- | --- |
| Code first minus standard | 512 tokens | −52.3 | −56.3 | −47.9 |
| Code first minus standard | 1,536 tokens | −52.3 | −56.5 | −47.9 |
| 1,536 minus 512 tokens | Standard | 0.0 | −3.6 | +3.6 |
| 1,536 minus 512 tokens | Code first | 0.0 | −1.6 | +1.6 |

Source data · [accuracy_changes.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/accuracy_changes.csv)

Despite identical accuracy totals for the two limits, the predicted release changed on 41 standard and 20 code-first replies between limits. We used 200,000 whole-problem resamples within topic. For Figure 4 the family of 44 comprises 16 score levels, 12 adjacent-release differences, eight prompt changes and eight cap changes. At 512 tokens, the interval for the score change within Opus 5 was [−0.397,−0.310], compared with [0.151,0.258] for the change from 4.8 to 5 under standard wording.

**Table 21.** **A classifier can recover a release signal using code-first examples.** Std. and First indicate test instruction. The initial classifiers train on the 96 initial problems. Standard and code-first fits each train on one half of the 48 coding problems and predict the other. Every cell scores all 384 test replies across the two halves.

| Classifier | Cap | Fit initial, test standard | Fit initial, test first | Fit standard, test standard | Fit standard, test first | Fit first, test standard | Fit first, test first |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Ridge, 128 | 512 | 80.5% | 28.1% | 81.8% | 28.4% | 44.3% | 58.3% |
| Ridge, 128 | 1,536 | 80.5% | 28.1% | 83.6% | 30.7% | 45.3% | 56.0% |
| Lexical, 128 | 512 | 73.4% | 28.4% | 75.0% | 32.3% | 41.9% | 56.3% |
| Lexical, 128 | 1,536 | 73.4% | 28.4% | 79.9% | 34.9% | 43.8% | 56.8% |
| Lexical, full | 512 | 80.5% | 68.5% | 80.2% | 66.4% | 71.1% | 82.0% |
| Lexical, full | 1,536 | 78.6% | 68.2% | 79.9% | 65.1% | 74.0% | 80.2% |

Source data · [refit.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/refit.csv)

We mapped wordings in order and refitted separately by wording, limit and instruction. The folds use the first and last six problems per topic. Vocabulary is fitted on the training replies at each text width. Extra content and vocabulary can both affect full-text accuracy.

**Table 22.** **The four-label determinant sign depends on wording.** Each row uses 384 replies, one per label and message. Bounds for three shared sources assume independent problems and use threshold 360. These data came from one batch.

| Cap | Instruction | Correct | Rate | Sign | Exception bound |
| --- | --- | --- | --- | --- | --- |
| 512 | Standard | 309 | 80.5% | 0.771 | 11.6% |
| 512 | Code first | 108 | 28.1% | 0.063 | 0.0% |
| 1,536 | Standard | 309 | 80.5% | 0.750 | 11.1% |
| 1,536 | Code first | 108 | 28.1% | 0.000 | 0.0% |

Source data · [code_transfer.csv](https://github.com/BrandeisPatrick/openbench/blob/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths/results/code_transfer.csv)

The initial ridge classifier clears the threshold only under standard wording. Failure on code-first requests leaves the routing question open.
