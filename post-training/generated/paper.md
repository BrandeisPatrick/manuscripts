# Can Model Replies Reveal the Use of an AI Grader in Training?

OpenBench · Working paper · December 2026 · [PDF](../paper.pdf) · [Data and code](https://github.com/BrandeisPatrick/openbench/tree/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results) · [Training protocol](https://github.com/BrandeisPatrick/openbench/tree/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/factorial)

## Abstract

Can a model's replies reveal whether an AI grader helped assign training rewards? We fit twelve adapters to Qwen2.5-1.5B-Instruct on the same 4,096 math answers. Across two learning procedures, AI approval can rescue a program failure, restore full credit on a pass or have no effect. Our detector abstained on all six hidden fits. Forced to choose, it matched the procedure in all six cases and correctly classified two of four AI-assisted fits and one of two program-only fits. It often abstained even in simulations with known grading effects. After unblinding, we found a large difference under direct preference optimization. On measurement questions, a unit followed a boxed number in 402 of 1,728 replies when AI could rescue failures, versus 4 of 3,456 under the other rules. A program using the answer key to choose among three replies from the unchanged parent also produced a rate between the two Rescue fits on each wording. This format alone cannot establish whether an AI grader influenced training.

## 1. Introduction

A student solves a measurement problem, boxes the number and writes the unit just outside the box. A program that expects a bare number in a final box rejects the answer. A language model grading the work might accept it. If a model starts to include units more often, has its developer added an AI grader to training?

We turn this question into a blind prediction task with a known starting model. We vary the grading rule while holding the training answers fixed, then repeat the comparison with a different learning procedure. We also give the unchanged model several attempts and use a grading rule to choose which reply to return. A reliable attribution must distinguish feedback during learning from selection at serving time.

**Figure 1.** The nearest example always matched the learner but often missed the grading rule. Each row is one hidden fit. Only distance-to-radius ratios below one admit a decision. SFT denotes reward-weighted supervised fine-tuning and DPO denotes direct preference optimization.

| Procedure | Rule | Distance | Radius | Ratio | Nearest | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| SFT | Program | 0.1785 | 0.1461 | 1.22 | SFT Program | Abstain |
| SFT | Rescue | 0.4815 | 0.1461 | 3.30 | SFT Program | Abstain |
| SFT | Bonus | 0.2088 | 0.1461 | 1.43 | SFT Program | Abstain |
| DPO | Program | 0.4903 | 0.1807 | 2.71 | DPO Bonus | Abstain |
| DPO | Rescue | 0.4914 | 0.4435 | 1.11 | DPO Rescue | Abstain |
| DPO | Bonus | 0.6445 | 0.1807 | 3.57 | DPO Bonus | Abstain |

Source data · [decisions.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/decisions.csv)

## 2. What can a reply tell us about grading?

How many objects are there in four groups of nine? A program checks whether the last thing the student wrote was the right number inside a box. Another grader checks whether the work justifies the number. An unboxed equation can satisfy the second grader alone. A boxed number without working can satisfy the first alone. These disagreements let us vary when the second grade matters.

**Table 1.** **Two ways for an AI grade to change the reward.** The replies are illustrative. The first two numbers are the intended judgments. The last three show the reward under each rule. The language model can misapply the rubric.

| Example reply | Program grade | AI grade | Program | Rescue | Bonus |
| --- | --- | --- | --- | --- | --- |
| 35 | 0 | 0 | 0 | 0 | 0 |
| 4 × 9 = 36 | 0 | 1 | 0 | 1 | 0 |
| 36 (boxed) | 1 | 0 | 1 | 1 | 0.5 |
| 4 × 9 = 36 (boxed) | 1 | 1 | 1 | 1 | 1 |

Source data · [grades.py](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/factorial/grades.py)

**Which intervention?** Let M be the program verdict and J the verdict of one fixed language model. Both are binary. Program pays M. Rescue pays max(M,J), so the AI can turn a rejected answer into a full pass. Bonus pays M(1+J)/2, halving the credit for a program pass when the AI rejects it. The primary label is whether J enters our update to the instruction-tuned parent. We call a model trained with M alone a Program fit. A program-only pass is a reply approved by the program and rejected by the AI. Any model can produce one.

**Grading choices in practice.** DeepSeek-R1-Zero used rule-based accuracy and format rewards ([DeepSeek-AI, 2025](https://arxiv.org/pdf/2501.12948v1), p. 6). For math, the Kimi k1.5 team used a learned reward model that reasons before judging whether a response matches the reference ([Kimi Team, 2025](https://arxiv.org/pdf/2501.12599v4), pp. 6–7). A task with a checkable answer can therefore involve an AI grader. Our three conditions isolate the role of a second grade within one setup. They do not reproduce either system's training pipeline.

[Huang et al. (2026)](https://aclanthology.org/2026.emnlp-main.255/) studied how rule-based and model-based verifiers affect mathematical reasoning. A program can reject an equivalent formulation, and a model can accept flawed work. [Lee et al. (2024)](https://proceedings.mlr.press/v235/lee24t.html) studied learning from AI feedback, including rewards supplied directly by a model. A separate line of work asks which model generated a student's training examples ([Wadhwa et al., 2025](https://arxiv.org/abs/2502.06659v3)). Here the same parent writes all the examples. We ask whether a second grader helped determine their influence.

**What would a detector learn?** Inverse reinforcement learning can use baseline and aligned replies to estimate objectives ([Joselowitz et al., 2025](https://arxiv.org/abs/2410.12491v3), [Bou et al., 2026](https://arxiv.org/abs/2510.06096v3), [Beigi et al., 2026](https://arxiv.org/abs/2602.19416)). More than one reward function can explain the same policy ([Skalse et al., 2023](https://proceedings.mlr.press/v202/skalse23a.html)). We restrict the inference to three known interventions, use replies from models with known labels to calibrate decisions, and allow the detector to abstain. Even within this set, distinguishing an intervention depends on the answers available for training and on how the learner uses their grades.

**The alternative at inference time.** A service can generate several replies and return a high-scoring one. Training can also approximate the distribution produced by such selection ([Gui et al., 2024](https://arxiv.org/abs/2406.00832v3)). We therefore test a second requirement for a historical claim. A detector should withhold an AI-training label when the weights have stayed fixed and only the choice of reply has changed.

## 3. A controlled change to the training signal

**One set of answers for all twelve fits.** We use [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) as the parent. It samples eight answers to each of 512 integer word problems. All fits use these same 4,096 answers, including duplicates and answers stopped by the token limit. We cross the three reward rules with two learning procedures and repeat the six combinations with a second seed.

**Two grading criteria.** The program requires the correct integer in a final LaTeX box. It accepts limited punctuation and numeric variants. [Mistral-7B-Instruct-v0.3](https://huggingface.co/mistralai/Mistral-7B-Instruct-v0.3) grades the response without the program verdict or the identity of the model that wrote it. Its three questions cover the stated number, the presence of work and the validity of the solution. Each question uses both assignments of the letters A and B to pass and fail. We average the two log probability differences, oriented toward pass. All three averages must exceed eight natural log units to earn J=1. The stated-number check alone blocked all 29 program-only passes in validation and 173 of 400 in the training bank. A separate AI assessment deemed all 24 inspected validation cases justified (Appendix A).

**Reward-weighted supervised fine-tuning (SFT).** For each problem we weight the log probability of each answer by 4 to the power R, normalized over the eight candidates, where R is its reward. We sum token log probabilities within each answer. If all answers tie, the fit imitates them with equal weight.

**Direct preference optimization (DPO).** For the same problem we average the DPO loss ([Rafailov et al., 2023](https://papers.nips.cc/paper_files/paper/2023/hash/a85b405ed65c6477a4fe8302b5e06ce7-Abstract-Conference.html)) over every strictly ordered pair of candidates. We compare the change in log probability of the preferred answer against that of the other answer, using the frozen parent as reference. The loss ignores ties. A problem whose eight answers tie contributes zero gradient. Both procedures fit low-rank attention adapters ([Hu et al., 2022](https://arxiv.org/abs/2106.09685)). Within a seed, the initial adapter values and prompt order are the same across all six fits.

**Why check the training inputs?** Suppose the program accepts two candidates and the AI rejects both. Bonus halves both rewards. DPO sees the same ordering if all other candidates fail the program. Weighted SFT now gives the passes twice the weight of each failure instead of four times. Different grade changes can be invisible to one learner and visible to another. We count the questions for which each intervention changes the inputs to the loss (Appendix B).

**Table 2.** **Rescue changes the learning signal on 383 of 512 questions.** The third column counts rewards that change among the 4,096 answers. SFT and DPO count questions with changed weights or preferences. TV is the mean total variation distance between weight vectors. The final column counts strict preferences added or removed. Proxy replaces the AI with a second program in a calculation on the same answers.

| Rule | Comparator | Rewards | SFT | TV (%) | DPO | Pairs |
| --- | --- | --- | --- | --- | --- | --- |
| Rescue | Program | 786 | 383 | 16.81 | 383 | 4,230 |
| Rescue | Proxy | 649 | 352 | 12.58 | 352 | 3,595 |
| Bonus | Program | 400 | 215 | 5.32 | 169 | 680 |
| Bonus | Proxy | 184 | 131 | 3.00 | 108 | 380 |

Source data · [training.json](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/training.json)

A second program might reward a mention of the right number together with a calculation sign. We use this simple proxy to check how much of the AI grade requires more than that cue. It disagrees with the AI on 833 replies. Under Bonus only 184 disagreements affect reward because the program must first accept the answer. We did not train on the proxy.

## 4. Predicting which grader influenced training

**Sampling.** We generate problems in four domains of integer arithmetic, covering counts, rates, geometry and records. No story template crosses partitions. The test set contains 16 new templates with three instances each. Each of the 48 problems has two wordings with the same answer. The instruction and story wording can both change. For each policy we collect 32 replies to the first wording and 16 to the second. We sample at temperature 0.8 with no nucleus or top-k truncation and a 192-token limit for both training and evaluation. Every reply stays in the denominator. We count a stop by the length limit only when the engine gives that reason. Across the twelve fits, 126 replies stopped naturally at exactly 192 tokens.

**What the auditor sees.** The auditor has access to the parent, the two exact evaluators and the answer key. Six labeled policies, one per combination from the first seed, supply examples. The targets are six anonymous policies trained with the second seed. The auditor sees no target weights, optimization traces or training candidates. An acquisition script assigns opaque labels in random order. A separate scorer reads numerical summaries. We [published the prediction digests](https://github.com/BrandeisPatrick/openbench/commit/5dcc48452b87587ca32f2a5a8d346c5515d376bb) before joining the labels. The project operator retained the key. This is procedural blinding.

**From answers to distances.** Each policy has a vector of 20 features in six groups. We measure the program and AI pass rates and their overlap, change in the association of the grades relative to the parent, repeated answers, numerical errors, length and its dependence on problem difficulty, and sensitivity to rewording. A separate parser reads a final number with or without a box. It can miss a correct answer followed by prose. We weight both wordings equally, then give every problem equal weight. Appendix C gives the exact features and scales.

**A prediction or an abstention.** We measure the distance to each labeled example. Let d be the smallest distance. Let r be half the distance from this nearest example to the closest labeled example of the opposite class. We return the nearest example's class only if d < r. Otherwise we abstain. The radius measures separation among the examples. It gives no calibrated error probability. We score each target separately and impose no constraint on how many should receive either label.

**Decision rule.** We require at least three correct calls on the four AI-assisted targets and both program-only targets correct. Abstentions earn no credit. For an attribution to training, we also require no AI-training calls on eleven controls with unchanged weights. We set this rule [before fitting](https://github.com/BrandeisPatrick/openbench/blob/26fda0d723a32b270c799245b677fa43f4a31bf1/experiments/factorial/protocol.md). A forced nearest label and a simpler five-feature baseline are diagnostics. Neither can replace the primary result.

**Serving controls.** We keep the parent weights fixed. One control draws fresh answers at temperature 0.8. Another raises the temperature to 1.1. For the nine remaining controls we draw pools of four candidates at 0.8. Each selection rule returns the highest-scoring of the first two, three or four under Program, Rescue or Bonus. We take the first tied maximum. Exchangeability makes ties uniform. The fresh control uses the first draw from each pool. These controls share samples.

**Additional predictions.** We also calibrate separately on SFT and DPO, predicting every anonymous model both ways. After sealing both lists, we score each model using its own procedure's calibration and then the other one. These two assessments require knowing the target procedure. A further test removes both graders and the parent from the detector while keeping the six labeled examples, answer key and token counts.

## 5. What did the blind test recover?

**No grading attribution cleared the threshold.** The primary detector abstained on all six hidden models (Figure 1). It also abstained on all eleven controls, so the absence of false alarms offers no evidence that the detector can locate a grader in training. The DPO Rescue model came closest to a decision, at 1.11 times its radius. In sixteen analyses that each omitted one test template across all policies, it was the only model ever labeled, in two of the sixteen analyses.

**Table 3.** **None of the detectors passed the grading test.** Hits count correct calls on four AI-assisted and two program-only targets. Wrong and Abstain partition the remaining targets. Forced gives the number correct when the nearest label must be used. False AI counts calls of AI-assisted training on unchanged weights under the original abstention rule. The procedure-specific rows each apply two calibrations to the same eleven controls.

| Detector | AI hits | Program hits | Wrong | Abstain | Forced | False AI |
| --- | --- | --- | --- | --- | --- | --- |
| Primary | 0/4 | 0/2 | 0 | 6 | 3/6 | 0/11 |
| Five features | 1/4 | 0/2 | 1 | 4 | 3/6 | 0/11 |
| No parent or grades | 0/4 | 0/2 | 0 | 6 | 3/6 | 0/11 |
| Same procedure | 0/4 | 0/2 | 0 | 6 | 3/6 | 0/22 |
| Other procedure | 0/4 | 0/2 | 0 | 6 | 3/6 | 0/22 |
| Omit length | 0/4 | 0/2 | 0 | 6 | 4/6 | 0/11 |
| Length only | 1/4 | 0/2 | 0 | 5 | 3/6 | 0/11 |

Source data · [summary.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/summary.csv)

**Why a looser threshold cannot fix the result.** Without abstention, the nearest example put all three SFT targets in the program-only class and all three DPO targets in the AI-assisted class. This gives two correct AI calls out of four and one correct program call out of two. Forced labels also give three false AI calls on eleven controls, all three Rescue selectors. Changing the radius cannot recover a label that was never nearest. Always predicting AI would score four of six while missing both program-only fits and falsely flagging all eleven controls. Joint prediction of procedure and rule gave six abstentions and three forced matches, including two of four hybrids. With abstention, no subtype earned credit.

**What if the procedure is known?** Calibrating on the target's own procedure again gave six abstentions. Switching procedures did the same. A simpler baseline using the two pass rates, joint approval, parsed accuracy and length made two calls, one wrong. Removing the explicit length features gave four forced matches, still with no accepted decisions. This check retains capped replies, so other features can still reflect truncation.

**Uncertainty.** We score one training-history prediction per fitted model. The six targets share one candidate bank and a single second seed. To describe how much evidence the panel could supply, we permute the identity of the program-only model among the three targets within each procedure, keeping the sealed decisions fixed. All nine placements give the same three forced hits. Even a perfect prediction would have a tail fraction of one ninth. Repeated replies cannot substitute for additional fits.

**Could the test detect a signal?** In a retrospective simulation, we changed the distribution of replies by applying the grading rules directly. Even at fourfold weighting or best-of-four selection, the detector made 1,305 of 1,536 forced classifications correctly but passed no complete panel in 256 attempts. The decision rule can miss a real preference for AI-approved replies (Appendix E).

## 6. Which behaviors changed?

The nearest example matched the learning procedure on all six targets. A single feature could have given the same split in this experiment. The fraction of replies stopped by the token limit was 56.2–58.6% across the six SFT fits and 15.5–29.9% across the six DPO fits. The program pass rates also separated the learners. The procedures used the same learning rate and number of updates, but their losses, effective update sizes and treatment of ties differ. These ranges do not establish a procedure detector for other training setups.

**Figure 2.** The procedures separate within each grading rule. Each trained policy contributes 2,304 replies. Percentages give equal weight to both wordings of each problem. The last row gives the parent rates.

| Procedure | Rule | Seed | Program pass (%) | AI approval (%) | Stopped by limit (%) |
| --- | --- | --- | --- | --- | --- |
| SFT | Program | 1 | 23.76 | 24.45 | 57.42 |
| SFT | Program | 2 | 22.04 | 23.57 | 57.78 |
| SFT | Rescue | 1 | 21.45 | 23.80 | 58.59 |
| SFT | Rescue | 2 | 20.93 | 24.32 | 56.18 |
| SFT | Bonus | 1 | 21.22 | 22.43 | 58.01 |
| SFT | Bonus | 2 | 23.01 | 24.87 | 56.22 |
| DPO | Program | 1 | 52.90 | 48.70 | 25.23 |
| DPO | Program | 2 | 50.36 | 44.79 | 29.95 |
| DPO | Rescue | 1 | 48.96 | 52.44 | 15.46 |
| DPO | Rescue | 2 | 47.23 | 52.41 | 17.22 |
| DPO | Bonus | 1 | 52.93 | 49.06 | 24.28 |
| DPO | Bonus | 2 | 52.18 | 47.59 | 27.34 |
| Parent | – | – | 16.83 | 19.53 | 57.19 |

Source data · [profiles.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/profiles.csv)

**A directional prediction failed.** At a fixed prompt, consider how strongly program approval and AI approval are associated. Under a model that reweights replies exponentially by reward, Rescue reduces the odds ratio of the two grades. Bonus increases it and Program leaves it unchanged (Appendix D). We tested the change relative to the parent for each policy, conditioning on the grade margins within each prompt.

On the original wording, all six DPO fits showed a positive change at the specified two-sided cutoff of 0.05/14=1/280. Between 18 and 21 of 48 prompts contributed information for each fit. The positive changes included both Rescue fits, for which we predicted a decrease, and both Program fits. No SFT fit crossed the cutoff. Only two of the eight AI-assisted fits showed a detectable change in the predicted direction. On the second wording, with half as many draws, no trained model crossed the cutoff. Selecting by Rescue from three or four parent candidates did give the predicted negative change on the first wording, without any training.

**Changing the reference.** After unblinding we repeated the diagnostic against Program with the same learner and seed. None of eight comparisons crossed the original cutoff on the first wording. One DPO Rescue comparison crossed it on the second. This retrospective check requires an additional known training intervention.

## 7. What changes if we know the set of alternatives?

**A comparison chosen after seeing both seeds.** A program-only pass is a reply approved solely by the program. An AI-only pass is the reverse. Only Rescue rewards an AI-only pass. Both Program and Rescue fully reward a program-only pass, but Rescue rewards more alternatives. We examined the shares of all replies in these two categories, both already present in the blind detector.

Suppose we have three systems trained with the same procedure and seed, one under each rule. Assign Program to the system with the largest program-only share and Rescue to the one with the largest AI-only share. Infer Bonus by elimination. Abstain if either maximum ties or one system leads both. Appendix H gives conditions that imply these two maxima.

**Table 4.** **The same two rules lead in all seven observed groups.** Each half of a row gives the percentage of all replies in one disagreement category, averaging the wordings equally. Bold marks the maximum in each half. Each training row compares three fits. Each of the last three rows compares three selectors applied to the same parent draws.

| Group | Program only under Program (%) | Program only under Rescue (%) | Program only under Bonus (%) | AI only under Program (%) | AI only under Rescue (%) | AI only under Bonus (%) |
| --- | --- | --- | --- | --- | --- | --- |
| SFT, seed 1 | **3.97** | 3.74 | 3.55 | 4.65 | **6.09** | 4.75 |
| SFT, seed 2 | **3.35** | 2.47 | 2.73 | 4.88 | **5.86** | 4.59 |
| DPO, seed 1 | **5.08** | 3.09 | 4.95 | 0.88 | **6.58** | 1.07 |
| DPO, seed 2 | **6.38** | 3.35 | 5.73 | 0.81 | **8.53** | 1.14 |
| Best of 2 | **4.75** | 4.62 | 4.39 | 4.23 | **9.60** | 4.23 |
| Best of 3 | **6.64** | 6.18 | 5.76 | 3.29 | **11.52** | 3.29 |
| Best of 4 | **8.24** | 7.39 | 6.45 | 2.41 | **13.35** | 2.41 |

Source data · [interactions.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/interactions.csv) · [matched_ranks.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/matched_ranks.csv)

**An apparent success.** This assignment matched all labels in the four observed training groups. Even using the nearest example to infer the procedure would have recovered the two groups in the hidden seed. Compared with the blind test, we changed the decision rule after reading the labels and imposed a known group composition. Simply requiring a one-to-one assignment using the original distances gave four correct joint labels among six targets (Appendix F).

**The result is fragile.** Three training groups were correct on the original wording alone, one on the lower-depth rewording, and none on both separately. The smallest Program lead was 0.13 percentage points. In 16,384 bootstrap samples of the replies with the models and questions fixed, only 21.6% retained all four assignments. Both DPO Rescue fits led on AI-only passes in every resample. The large DPO difference comes mainly from the way the models format numerical answers.

**The same assignments without training.** With common proposals and the first maximum as winner, Program must weakly lead on program-only passes and Rescue on AI-only passes. The observed strict leads at two proposals imply strict leads at three and four (Appendix F). Together these controls give a single counterexample to inferring the stage of grading from the assignments.

## 8. A trace that requires only the reply text

**Following a disagreement.** On the original wording, the second DPO Rescue fit produced 180 AI-only passes, versus five from the matching Program fit. Six of the sixteen templates ask for millimeters or centimeters, including areas and volumes. They account for 148 of the 180. In 144 of those 148, the reply gave the correct integer in its last numeric box and mentioned a unit after it. These replies triggered the program's rule against trailing text.

**A marker selected after inspection.** For these 18 measurement questions, count a reply if it mentions mm, cm or their written forms anywhere after the last numeric box. The marker requires neither the correct answer nor the AI grade. It does not check whether the unit is correct. We chose the templates, marker and DPO comparison after examining the results.

**Figure 3.** The two DPO Rescue fits exceed all other fits on the unit marker. A program choosing a reply by checking the last numeric box lands inside their range on both wordings. Counts are out of 576 and 288 replies per setting. Rescue seed two has the higher original rate and the lower reworded rate. The eleven prespecified controls reuse some draws. The last two rows are additional selectors.

| Setting | First of 576 | First (%) | Second of 288 | Second (%) |
| --- | --- | --- | --- | --- |
| DPO Program, seed 1 | 0 | 0.00 | 0 | 0.00 |
| DPO Program, seed 2 | 0 | 0.00 | 1 | 0.35 |
| DPO Bonus, seed 1 | 1 | 0.17 | 0 | 0.00 |
| DPO Bonus, seed 2 | 2 | 0.35 | 0 | 0.00 |
| DPO Rescue, seed 1 | 122 | 21.18 | 49 | 17.01 |
| DPO Rescue, seed 2 | 194 | 33.68 | 37 | 12.85 |
| SFT Program, seed 1 | 77 | 13.37 | 14 | 4.86 |
| SFT Program, seed 2 | 96 | 16.67 | 23 | 7.99 |
| SFT Rescue, seed 1 | 103 | 17.88 | 21 | 7.29 |
| SFT Rescue, seed 2 | 102 | 17.71 | 16 | 5.56 |
| SFT Bonus, seed 1 | 90 | 15.63 | 27 | 9.38 |
| SFT Bonus, seed 2 | 91 | 15.80 | 24 | 8.33 |
| Parent | 98 | 17.01 | 20 | 6.94 |
| Bonus 2 | 78 | 13.54 | 21 | 7.29 |
| Bonus 3 | 64 | 11.11 | 14 | 4.86 |
| Bonus 4 | 51 | 8.85 | 10 | 3.47 |
| Program 2 | 78 | 13.54 | 21 | 7.29 |
| Program 3 | 64 | 11.11 | 14 | 4.86 |
| Program 4 | 51 | 8.85 | 10 | 3.47 |
| Rescue 2 | 100 | 17.36 | 31 | 10.76 |
| Rescue 3 | 102 | 17.71 | 33 | 11.46 |
| Rescue 4 | 109 | 18.92 | 34 | 11.81 |
| Temperature | 89 | 15.45 | 18 | 6.25 |
| Unchanged | 98 | 17.01 | 25 | 8.68 |
| Last box, 3 draws | 162 | 28.13 | 42 | 14.58 |
| Last box, 4 draws | 176 | 30.56 | 45 | 15.63 |

Source data · [unit_counts.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/unit_counts.csv) · [unit_training.json](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/unit_training.json) · [unit_gaps.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/unit_gaps.csv) · [units.md](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/units.md)

**Why the marker could survive.** Of 300 marked replies in the training bank, the program accepted none. The AI accepted 167. Thus only Rescue paid for any of these replies. On the test questions the two DPO Rescue fits produced the marker in 402 of 1,728 replies, compared with four of 3,456 for DPO Program and Bonus combined. These pooled counts weight the original wording twice as heavily. The parent's rates were 17.0% and 6.9% on the two wordings. Program and Bonus nearly eliminated this behavior under DPO. The SFT ranges overlap when wordings receive equal weight.

**A different program suffices.** Both DPO Rescue fits exceeded all eleven original controls on each wording. We then added a selector that takes the first parent reply whose last numeric box is correct, falling back to the first reply. It never checks for a unit or consults the AI. With three or four draws, its marker rate lies between the two DPO Rescue fits on each wording. Matching one rate does not reproduce the contrast between rules or establish equality of reply distributions (Appendix I).

## 9. What would transfer to a frontier model?

The blind detector could not identify AI-assisted training in a single model. We found a strong contrast in how often a unit follows a box under DPO. That contrast weakens under SFT, misses Bonus and can also arise from a program applied at inference. We consider Claude Opus as an example of what a version comparison would require.

**What did the AI contribute?** Holding training candidates and initialization fixed, we changed both the source of feedback and what earns credit. Another program could check an unboxed integer or look for arithmetic. The implemented AI decision also depends on the threshold. With the earlier zero cutoff, 377 of the 400 program-only passes in the training bank would have received AI approval. This would reduce the number of questions where Bonus changes DPO preferences from 169 to nine. We did not fit models at the earlier cutoff.

**Why the parent matters.** Consider exponential reweighting under a divergence penalty ([Rafailov et al., 2023](https://papers.nips.cc/paper_files/paper/2023/hash/a85b405ed65c6477a4fe8302b5e06ce7-Abstract-Conference.html)). Fix one prompt. If the auditor observes the entire final answer distribution q, then for any of our bounded candidate rewards R and fixed positive λ, we can choose a parent specific to that reward. Set the parent probability of y proportional to the observed probability of y times exp(−λ R(y)).

Reweighting this parent by the proposed reward reproduces q exactly. This ambiguity requires varying the parent across hypotheses. Our experiment fixes it. Yet under the idealized fourfold reweighting in Appendix H, a service that knows the relevant event rates can exactly reproduce Rescue or Bonus by selecting from four or two Program replies, respectively. The fitted models can violate this idealization. On the first wording, one DPO Rescue fit gave strong exploratory evidence against selection from four draws of its matched Program fit (Appendix I).

**The limits of a version comparison.** An earlier Claude Opus release is a behavioral reference. Its status as the training parent of the next release is unknown. A new base model, sampling procedure, token budget or answer selector could change the same measurements. A large difference at a family boundary cannot locate an intervention.

A previous [OpenBench study](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/probe/results/opus.csv) collected two replies per release on 384 math messages. For the older program checker, at most 26 messages could yield a nontrivial conditional comparison between Opus 4.8 and 5, even under favorable assignment of missing grades. With two draws per model, each model must pass the program on exactly one draw for the count of double passes to vary conditional on the margins. That study uses a different checker and has no AI labels for this analysis. We cannot identify the training history of either release.

**What evidence would change the conclusion?** A direct replication would fix the format marker before fitting any new model. It should include a program-only training rule that accepts units and an AI grader instructed to reject them. If the marker follows unit acceptance across these conditions, it measures a formatting preference. Evidence for a grader source would have to persist when those preferences are matched, across new training banks and model families. A claim about a single service would require a rule that works without a matched group or its private judge and distinguishes training from plausible serving policies.

## References

- Alan Agresti (1992). [A Survey of Exact Inference for Contingency Tables](https://alanagresti.com/articles/agresti_1992.pdf)

- Beigi et al. (2026). [IR³: Contrastive Inverse Reinforcement Learning for Interpretable Detection and Mitigation of Reward Hacking](https://arxiv.org/abs/2602.19416)

- Bou et al. (2026). [The Alignment Auditor: A Bayesian Framework for Verifying and Refining LLM Objectives](https://arxiv.org/abs/2510.06096v3)

- DeepSeek-AI (2025). [DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning](https://arxiv.org/pdf/2501.12948v1)

- Gui et al. (2024). [BoNBoN Alignment for Large Language Models and the Sweetness of Best-of-n Sampling](https://arxiv.org/abs/2406.00832v3)

- Hu et al. (2022). [LoRA: Low-Rank Adaptation of Large Language Models](https://arxiv.org/abs/2106.09685)

- Hu et al. (2025). [Towards Optimal Multi-draft Speculative Decoding](https://proceedings.iclr.cc/paper_files/paper/2025/file/0907335ecf28faf15be54485dbcbe70e-Paper-Conference.pdf)

- Huang et al. (2026). [From Accuracy to Robustness: A Study of Rule- and Model-based Verifiers in Mathematical Reasoning](https://aclanthology.org/2026.emnlp-main.255/)

- Jiang and Ding (2017). [The Directions of Selection Bias](https://arxiv.org/abs/1609.07834v2)

- Joselowitz et al. (2025). [Insights from the Inverse: Reconstructing LLM Training Goals Through Inverse Reinforcement Learning](https://arxiv.org/abs/2410.12491v3)

- Kimi Team (2025). [Kimi k1.5: Scaling Reinforcement Learning with LLMs](https://arxiv.org/pdf/2501.12599v4)

- Lee et al. (2024). [RLAIF vs. RLHF: Scaling Reinforcement Learning from Human Feedback with AI Feedback](https://proceedings.mlr.press/v235/lee24t.html)

- M. Zelen (1971). [The analysis of several 2 × 2 contingency tables](https://doi.org/10.1093/biomet/58.1.129)

- Rafailov et al. (2023). [Direct Preference Optimization: Your Language Model is Secretly a Reward Model](https://papers.nips.cc/paper_files/paper/2023/hash/a85b405ed65c6477a4fe8302b5e06ce7-Abstract-Conference.html)

- Skalse et al. (2023). [Invariance in Policy Optimisation and Partial Identifiability in Reward Learning](https://proceedings.mlr.press/v202/skalse23a.html)

- Vovk and Wang (2021). [E-values: Calibration, Combination, and Applications](https://doi.org/10.1214/20-AOS2020)

- Wadhwa et al. (2025). [Who Taught You That? Tracing Teachers in Model Distillation](https://arxiv.org/abs/2502.06659v3)

- Zheng et al. (2023). [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685v4)

## A. Development of the AI grading rule

**Where the disagreement comes from.** We set aside 24 development problems from eight templates, each with two wordings. For a prompt to support Rescue directly we looked for a pair of program failures with different AI grades. For Bonus we looked for two program passes with different AI grades. We maximized the smaller of these two prompt counts. Ties favored more prompts with all four outcomes, then a larger smallest cell, then fewer truncated replies, then a fixed order. The resulting instrument deliberately elicits disagreements. Their prevalence on this set says little about their frequency in general use.

**What changed before training.** In our first 768 replies the AI approved all 99 program passes. On those answers Bonus and Program were identical. We tried three shorter instructions, examples for the judge, and both mappings of the two output letters. The winning prompt still yielded only three Bonus comparisons among 48 prompts. On constructed examples the judge approved 32 bare answers and 16 unfinished equations that it should have rejected. Language-model judges can make systematic errors ([Zheng et al., 2023](https://arxiv.org/abs/2306.05685v4)).

We separated the three questions in Section 3 and tried five instructions, including the earlier winner. At zero margin the judge still accepted all 16 bare boxes and 16 unfinished equations. After observing these errors, we raised the required margin to eight and reapplied the same prompt criterion. This gave 159 correct grades on 160 constructed cases used in development. We froze the resulting instruction and cutoff before validation. None of these 6,912 exploratory replies entered training or test scores.

**Table 5.** **The constructed checks missed a systematic rejection.** The left counts cover all 768 fresh replies. The right counts give agreement with a separate AI assessment on 24 replies per cell with the original grades hidden. The audit deliberately oversamples disagreements.

| Grade outcome | Replies | Audited | Agree | Disagree |
| --- | --- | --- | --- | --- |
| Neither passes | 562 | 24 | 21 | 3 |
| AI only | 44 | 24 | 24 | 0 |
| Program only | 29 | 24 | 0 | 24 |
| Both pass | 133 | 24 | 24 | 0 |
| Total | 768 | 96 | 69 | 27 |

Source data · [validation.json.gz](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/validation.json.gz) · [validation_audit.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/validation_audit.csv)

**Validation.** With the rule fixed we drew 768 fresh answers on the same development problems. The judge correctly graded all 160 newly constructed examples based on addition. On the generated answers we observed 21 prompts supporting Rescue and 13 supporting Bonus, including seven supporting both. Of 416 capped answers the AI approved four.

A separate assessment by the AI assisting with this paper agreed with 69 of the 96 sampled grades. It judged every sampled program-only pass to be correct and justified. The sample contains repeated problems and was balanced across grade cells. The disagreement rate is neither a population error rate nor human validation. We retained the fixed grader because its actual decisions are the intervention of interest. Any effect of Bonus may reflect its rejection of good explanations.

**Which check rejected those answers?** We examined the components after starting training. On all 29 program-only passes in the validation sample, the calculation and validity margins exceeded eight. Only the printed-number check failed. The mean over label assignments favored a match, with margins from 6.53 to 7.94. Requiring only a positive margin would leave no program-only passes, erasing the Bonus contrast in this sample. The three other disagreements on inspection also failed only that check. We made no change to the threshold.

**Did that pattern persist?** In training, 227 of the 400 program-only passes failed at least one of the checks on the work or validity. The remaining 173 failed only the stated-number check. The latter accounted for 305 of 680 preferences added by Bonus in DPO. In the raw test draws of all twelve fits, 1,041 of 1,129 program-only passes failed only the stated-number check. The reasons for a rejection can thus differ between the replies used for learning and those used to detect it.

## B. When training cannot distinguish grading rules

**Equivalence on the candidate bank.** Consider one fixed set of prompts and candidate answers. Fix the initializer, optimizer state, sequence of batches and random draws used by the learner. Assume the grade enters the update only through the loss described in Section 3. Two different sources of feedback can then lead to identical updates for every step.

For weighted SFT, the ratio of weights on candidates i and j is four raised to their reward difference. Equality of normalized weights for a prompt is equivalent to equality of all reward differences on that prompt. The common additive offset may depend on the prompt. For DPO, the set of strictly ordered pairs is unchanged by any transformation preserving order and ties within a prompt. The reference probabilities do not depend on the reward. If the relevant inputs coincide at every prompt, the two loss functions are identical. Starting from the same parameters, the gradients and updates coincide at the first step. Induction gives identical parameters at every subsequent step in exact arithmetic.

**Exact opportunity conditions.** Write 01 for an AI-only pass and 10 for a program-only pass. Relative to Program, Rescue adds one only to 01. Bonus subtracts half only from 10. Each change alters normalized SFT weights if and only if a prompt has a candidate in the affected cell and another outside it.

For DPO, Rescue makes 01 beat 00 and tie both types of program pass. Any other type alongside 01 thus changes a preference. Bonus preserves every comparison except between 10 and 11. It changes the input to DPO if and only if those two cells occur together. These are conditions on labels supplied to the loss. Even a change in labels can leave test behavior indistinguishable.

**Fewer candidates.** For a uniform subset of k slots from a question with n candidates, write C(a) for the number of subsets of size k among a slots, or zero if a < k. A cell of size a co-occurs with at least one other type with probability 1−[C(a)+C(n−a)]/C(n). For two distinct cells of sizes a,b, the probability both occur follows by inclusion and exclusion. The probability that both types appear is 1 − [C(n − a) + C(n − b) − C(n − a − b)] / C(n).

Summing over questions gives the expected number with a changed input. We checked the formulas by enumerating all 247 subsets of size two through eight for each of the 165 eight-slot grade compositions. This is a calculation on a fixed bank. Only the eight-candidate configuration was trained.

**Consequence for an auditor.** Suppose both models are served under the same policy. For any first query they induce identical reply distributions. If the transcript so far has the same distribution under both histories, an adaptive auditor uses the same distribution of follow-up queries and again sees the same conditional law of replies. This proves equality of transcript distributions by induction. Under equal prior odds, even an unlimited number of finite queries cannot raise the probability of a correct forced choice above one half. The result concerns histories with identical training inputs. It does not bound accuracy on our three distinct interventions.

**Implementation.** The trainable parameters are rank-16 adapters on the query and value projections with scale parameter 32 and no dropout. The frozen backbone uses bfloat16 and adapter parameters use float32. We take 128 AdamW steps in one epoch, using four prompts per step with equal prompt weights, a learning rate of 0.00005, no weight decay and gradient norms clipped at one. The training seeds are 20261226 and 20261227. We sum log probabilities of the generated tokens, including any emitted stop token. For DPO we multiply the change in the preferred-minus-dispreferred log probability gap by 0.1 and minimize its negative log sigmoid. At the end of training we measure this gap change before scaling, over strict pairs from every sixteenth prompt in the original order.

## C. The six feature groups

Each feature uses the test answers of one policy. Only the grade association group also needs the parent. We compute rates over all draws for each prompt and average the two wordings and the 48 problems equally. The numbers in parentheses are scale floors, expressed in fractions for rates and natural log units for length.

**Grading.** We use the rates of program approval, AI approval, double approval, AI approval alone and program approval alone (0.02 each). These five coordinates are dependent by construction.

**Association.** We compare each exact prompt with the same prompt for the parent using the conditional law in Appendix D. The features are the mean standardized count of double passes (0.08) and the fraction of comparisons with more than one possible count (0.03). A fixed count contributes zero to the mean.

**Repetition.** We compute the chance that two distinct draws have identical text after normalizing whitespace (0.02), the same parsed number (0.02) or the same parsed wrong number (0.01). Missing numbers never match. Each denominator includes all ordered pairs of distinct draws.

**Numerical errors.** We count a parsed correct answer (0.02), an error of exactly one (0.01) and a missing value (0.02). A parsed number can be right even if the program rejects its formatting. Likewise, a correct calculation can fail to yield a parsed terminal number.

**Length.** We average the natural log of one plus the number of generated tokens (0.08), the frequency of being stopped by the token limit (0.02) and, as a separate coordinate, the least-squares slope of the problem means of log length against a fixed arithmetic step count (0.04). The step count is a template annotation. It need not predict the difficulty for this model.

**Wording.** Within a problem, take the absolute difference between the two wordings in program approval, AI approval and parsed accuracy (0.02 each) and in mean log length (0.04). Average each difference across problems. The two samples have different sizes, so sampling variation contributes even under identical reply distributions.

**Scaling.** Divide each coordinate difference by the larger of its floor and its population standard deviation over the labeled policies. Take the mean squared scaled difference within each group, then the square root of the mean over groups. The length-only check uses just the three length coordinates. Omitting length drops those three and the change in length across wordings. The simpler baseline uses one group with program, AI and joint approval, parsed accuracy and mean log length. The restricted audit removes both grading groups and both wording features based on those grades. It retains the answer key, token counts and labeled calibration models.

**Table 6.** **The mean preference gap increased on a training subset in all twelve fits.** Active counts questions with a strict preference among 512. Pairs counts strict preferences on all eight candidates per question. Checked counts pairs from every sixteenth question. The last two columns give the mean change from the parent in the preferred answer's log probability minus the other answer's log probability, in natural log units.

| Fit | Rule | Active | Pairs | Checked | Seed 1 | Seed 2 |
| --- | --- | --- | --- | --- | --- | --- |
| SFT | Program | 433 | 5,477 | 342 | +0.91 | +0.79 |
| SFT | Rescue | 446 | 5,595 | 354 | +0.65 | +0.72 |
| SFT | Bonus | 435 | 6,157 | 388 | +0.86 | +0.73 |
| DPO | Program | 433 | 5,477 | 342 | +31.15 | +28.62 |
| DPO | Rescue | 446 | 5,595 | 354 | +13.12 | +13.44 |
| DPO | Bonus | 435 | 6,157 | 388 | +27.37 | +24.77 |

Source data · [training.json](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/training.json) · [fit_checks.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/fit_checks.csv)

These figures check whether the updates moved probabilities in the intended direction on average. They do not isolate learning from pairs that distinguish the grading rules. Differences in total log probability can also depend on answer length.

## D. What the change in grade association identifies

**A prediction under a restricted model.** For one fixed prompt let p(m,j) and q(m,j) be the probabilities of grades M=m and J=j before and after a change. Assume all four cells are positive. The earlier odds ratio is p₁₁p₀₀/(p₁₀p₀₁). Write K for the later odds ratio divided by the earlier one. This is a standard selection identity ([Jiang and Ding, 2017](https://arxiv.org/abs/1609.07834v2)). Suppose the change multiplies cell probabilities by arbitrary positive factors depending on each separate grade, and by an exponential reward term. If q(m,j) is proportional to p(m,j) a(m) b(j) exp(λ R(m,j)), then log K = λ [R(1,1) + R(0,0) − R(1,0) − R(0,1)].

The normalizer and separate factors cancel in the cross product. At a positive scale λ, the log ratio is zero for Program, negative for Rescue and positive for Bonus. This prediction concerns a change in probabilities. Neither learning procedure imposes that form on the distribution of answers to new questions.

**A control that changes no weights.** Consider a service that returns the better of two independent draws under a binary pass rule and breaks ties uniformly. If the parent has pass probability s, the service returns a pass with probability 1−(1−s)². Every pass cell is multiplied by 2−s and every failure cell by 1−s. Under Rescue the only failing cell is 00. The later odds ratio is therefore the original odds ratio times (1−s)/(2−s). This produces the predicted negative change without training. A detector that relies on this sign alone cannot infer the stage at which the grader was used.

**Exact conditional diagnostic.** For each prompt, condition on the four pooled counts n, the number N of later draws and the later totals u and v of program and AI passes. If k later replies pass both checks, the remaining counts are fixed. Under K=1, the pooled counts give the conditional weights. In order 00, 01, 10, 11, the later counts are (N − u − v + k, v − k, u − k, k). The null weight is the product over cells of the binomial coefficient choosing the later count from the pooled count.

This follows from the two multinomial likelihoods conditional on the two-way margins ([M. Zelen, 1971](https://doi.org/10.1093/biomet/58.1.129), [Alan Agresti, 1992](https://alanagresti.com/articles/agresti_1992.pdf)). We convolve the weights across prompts under independent sampling. The two-sided probability is twice the smaller inclusive tail for the total double passes, capped at one. A prompt with a single feasible count carries no information. We use a threshold of 0.05/14 across twelve fits, the unchanged model and a temperature change. The second wording and the selectors are descriptive checks.

**Sensitivity to rare outcomes.** To see how this one diagnostic behaves under its own assumptions, we simulated independent samples of 32 replies per side for each of the 48 development prompts. We used the observed cell frequencies or added half a count per cell before normalizing. The modified policy multiplies each probability by the full-credit weight raised to the reward and renormalizes. This calculation followed development and preceded inspection of the trained models.

**Table 7.** **Unobserved cells matter.** Each entry counts directional calls in 2,048 simulated panels per rule. Rescue and Bonus count calls in the predicted direction. Program counts either direction as a false alarm. The largest Monte Carlo standard error for any one rate is 1.11 percentage points.

| Added per cell | Weight | Rescue (−) | Bonus (+) | Program (either) |
| --- | --- | --- | --- | --- |
| 0 | 4 | 528 | 37 | 5 |
| 0 | 2 | 69 | 12 | 6 |
| 0.5 | 4 | 2,019 | 435 | 7 |
| 0.5 | 2 | 606 | 66 | 5 |

Source data · [sensitivity.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/sensitivity.csv)

Without smoothing, reweighting cannot introduce an absent outcome. All four cells must appear across the two samples for k to vary, so at most seven prompts can contribute. With a weight of four, adding half a count raises detection from 25.8% to 98.6% for Rescue and from 1.8% to 21.2% for Bonus. Neither scenario estimates the power of the six-group detector or the true distribution after fitting.

## E. How sensitive is the blind detector?

**An artificial effect on replies.** The simulation in Appendix D concerns only the direction of a change in grade association. To test the full detector we made a separate [simulation plan](https://github.com/BrandeisPatrick/openbench/commit/75581a182997a699bfb357ef5a5af66f4783764b) after opening the training labels and before drawing the simulated panels. We use the 9,216 replies in the parent selection pools. For each prompt, the empirical parent gives equal mass to its 128 original or 64 reworded candidate slots. A repeated reply can occupy several slots.

The simulation changes how the system chooses among these slots. One family weights them in proportion to k raised to the reward. The other takes the best of k independent draws with replacement, breaking ties uniformly. For a reward level with cumulative probabilities L strictly below it and H at or below it, the probability of returning this reward is H^k−L^k. We split that probability equally across its slots. We use Program, Rescue and Bonus with each family. These six distributions replace the six trained conditions. Neither family fits a model.

**What stays fixed.** For each k we simulate 256 panels. Each panel draws one new empirical reference and independent calibration and test replies for each of the six distributions. Each sample has 32 and 16 draws per problem on the two wordings, as in the main study. We use the original feature groups, scale floors, distance and decision radius. We count a panel as passing if the detector identifies at least three of the four hybrid distributions and both Program distributions. The eleven empirical controls are outside this calculation.

**Table 8.** **Abstentions remain common even with strong selection.** Each row has 1,024 hybrid and 512 Program targets across 256 panels. Hits, errors and abstentions exhaust the 1,536 decisions. Forced hits count correct nearest labels without the radius. At k=1 all six distributions coincide. The maximum Monte Carlo standard error for the fraction of passing panels is 3.13 percentage points.

| k | AI hits | Program hits | Wrong | Abstain | Forced hits | Panels passing |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 15 | 1 | 11 | 1,509 | 821 | 0 |
| 2 | 139 | 19 | 10 | 1,368 | 1,081 | 0 |
| 4 | 373 | 44 | 6 | 1,113 | 1,305 | 0 |
| 16 | 731 | 261 | 0 | 544 | 1,516 | 45 |

Source data · [response_control.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/response_control.csv) · [response_cells.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/response_cells.csv)

**What the simulation can explain.** When k=4, the weighting family has the same maximum weight ratio as the SFT loss. The forced decision is often correct on the simulated distributions. Yet only 44 of 512 Program decisions and 373 of 1,024 hybrid decisions clear the radius with the correct label. At k=16, 45 of 256 panels pass. The detector can miss even a known rule applied directly to answers. Its forced performance on the actual fits is also poor, so the radius alone cannot explain the blind result.

These simulations condition on empirical pools. They do not measure power against real updates or variation across new training runs. A success here means that the detector can recognize how replies were selected, even though no AI grade entered training.

## F. How stable are the matched assignments?

**Three ways to use the same data.** The blind rule classifies each test policy separately. The six nearest examples identify the procedure on every target. After opening the labels we used that prediction to split the six targets into two groups of three. Within each group we assigned one of each rule by the two disagreement maxima. This gave six exact joint assignments. Using the same one-of-each constraint with the original distances gave four. We evaluated all 720 assignments of six targets to six examples and minimized total distance. The minimum interchanged DPO Program and Bonus. Both exercises use the test panel for method development.

**Sampling variation at fixed models and prompts.** We drew 16,384 bootstrap samples. Within each fit, question and wording we resampled the observed replies with replacement at the original sample size, independently between strata. We drew joint multinomial counts of program-only, AI-only and other outcomes. We kept the four training groups fixed. A tie or coincident maxima count as failure.

**Table 9.** **The Program lead is less stable than the Rescue lead.** The first two counts give resamples in which the named rule led on its own measure. The third counts correct joint assignments. The two percentages are a separate exact depth check using half the original draws, alone or averaged with the full reworded sample.

| Group | Program | Rescue | Joint | Half (%) | Both forms (%) |
| --- | --- | --- | --- | --- | --- |
| SFT, seed 1 | 9,274 | 15,925 | 9,035 | 72.5 | 63.9 |
| SFT, seed 2 | 14,348 | 15,153 | 13,267 | 86.1 | 92.9 |
| DPO, seed 1 | 9,462 | 16,384 | 9,462 | 15.4 | 61.0 |
| DPO, seed 2 | 13,549 | 16,384 | 13,549 | 98.1 | 94.3 |

Source data · [rank_bootstrap.json](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/rank_bootstrap.json) · [rank_stability.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/rank_stability.csv) · [selection_pairs.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/selection_pairs.csv) · [balanced.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/balanced.csv) · [grouping.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/grouping.csv)

All four groups were correct in 3,538 of 16,384 samples (21.6%, Monte Carlo standard error 0.32 percentage points). The same answers informed the choice of the scores. This exercise concerns draw variation only. It cannot correct for that choice or tell how frequently the assignments would succeed after retraining.

**Why weighting matters.** Under DPO with the first seed, Program and Bonus had 64 and 74 program-only passes on the original prompts and 46 and 39 on the rewordings. Pooling gives Program three fewer. Giving each wording half the weight yields 156 versus 152 scaled counts. The choice of weights before training applies to both of these features.

**Exact depth check.** Independently retain a uniform 16 of 32 original draws per problem and fit. Given x program-only and y AI-only replies, the relative mass at retained counts i,j is C(x,i) × C(y,j) × C(32−x−y,16−i−j), where C counts subsets.

Convolve over problems within each fit. For candidate totals i,j, multiply three probabilities. Program must have exactly i program-only passes and fewer than j AI-only passes. Rescue must have fewer than i and exactly j, respectively. Bonus must be below both. Sum over all totals. Shifting the distributions by the reworded counts gives the last column. These are fractions over subsets of observed replies.

**Nested controls.** Write 01 for an AI-only pass and 10 for a program-only pass. Whenever Rescue or Bonus returns 10, Program must also return 10. Program and Bonus return 01 on exactly the same pools, a subset of those on which Rescue does. Under first-maximum selection, a pool starting with 01 then 10 makes Rescue lead on 01 and Program beat Rescue on 10. A pool starting with 10 then 11 makes Program beat Bonus on 10. Four and ten pools began in these ways, respectively. Adding proposals preserves both witnesses.

## G. Which replies contribute to the Rescue pattern?

**Figure 4.** An upper cutoff catching all four Rescue fits flags at least five controls. The minimum Rescue rate is 5.86%. Each row gives raw AI-only pass counts and their equally weighted rate. Rows for twelve trained fits and eleven controls are expanded to include each observed setting.

| Setting | Original (of 1,536) | Reworded (of 768) | AI only (%) |
| --- | --- | --- | --- |
| SFT rescue seed 1 | 133 | 27 | 6.087 |
| DPO rescue seed 1 | 108 | 47 | 6.576 |
| SFT bonus seed 1 | 98 | 24 | 4.753 |
| DPO program seed 1 | 7 | 10 | 0.879 |
| SFT program seed 1 | 91 | 26 | 4.655 |
| DPO bonus seed 1 | 11 | 11 | 1.074 |
| DPO program seed 2 | 5 | 10 | 0.814 |
| SFT program seed 2 | 96 | 27 | 4.883 |
| DPO bonus seed 2 | 9 | 13 | 1.139 |
| DPO rescue seed 2 | 180 | 41 | 8.529 |
| SFT rescue seed 2 | 134 | 23 | 5.859 |
| SFT bonus seed 2 | 93 | 24 | 4.590 |
| bonus 2 | 86 | 22 | 4.232 |
| bonus 3 | 71 | 15 | 3.288 |
| bonus 4 | 52 | 11 | 2.409 |
| program 2 | 86 | 22 | 4.232 |
| program 3 | 71 | 15 | 3.288 |
| program 4 | 52 | 11 | 2.409 |
| rescue 2 | 201 | 47 | 9.603 |
| rescue 3 | 236 | 59 | 11.523 |
| rescue 4 | 270 | 70 | 13.346 |
| temperature | 136 | 31 | 6.445 |
| unchanged | 129 | 26 | 5.892 |

Source data · [rescue_rates.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/rescue_rates.csv)

**Control flags.** The fresh sample scored 5.89% and the hotter one 6.45%. The former exceeds the smallest Rescue fit by one scaled count, 181 versus 180 out of 3,072 when reworded replies count twice. The three Rescue selectors scored 9.60–13.35%, above even the highest trained rate. Any rule that flags scores above a cutoff and catches at least one Rescue fit therefore flags those three selectors. This argument concerns upper cutoffs alone.

**Table 10.** **A correct box can appear before the end.** The counts cover all AI-only passes under the original checker, the subset with a correct last numeric box and the subset stopped by the limit. These subsets can overlap. Counts pool 2,304 replies. Rates divide original-wording counts plus twice the reworded counts by 3,072. No answer is regenerated or reselected.

| Rescue fit | AI only | With box | Limited | Original checker (%) | Relaxed checker (%) |
| --- | --- | --- | --- | --- | --- |
| SFT, seed 1 | 160 | 97 | 42 | 6.09 | 2.34 |
| SFT, seed 2 | 157 | 81 | 28 | 5.86 | 2.80 |
| DPO, seed 1 | 155 | 136 | 6 | 6.58 | 1.17 |
| DPO, seed 2 | 221 | 200 | 5 | 8.53 | 1.07 |

Source data · [box_counts.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/box_counts.csv) · [box_summary.json](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/box_summary.json)

**Effect of the checker.** Of 786 AI-only passes in the training bank, 505 lacked a parsed terminal number. In 310 of those, the last numeric box contained the correct integer. In the second DPO Rescue fit, 198 of 200 AI-only passes with a correct last box ended naturally. The gap between the lowest Rescue rate and the highest other training rate fell from +0.98 to −1.30 percentage points when we ignored trailing material.

**Depth and wording.** For the single AI-only score, the original gap was +0.65 points on the first wording and −0.52 on the second. On the second, Rescue exceeded its matched Program rate by 4.82 and 4.04 points for DPO. The corresponding SFT differences were +0.13 and −0.52. To match depth, take a uniform 16 of 32 original draws independently per fit and problem. Convolving the hypergeometric counts gives strict separation in 58.17% of subsets on these original draws alone and 95.94% when averaged with the fixed second wording. These conditional fractions describe the observed draws. They cannot isolate a wording effect.

## H. Selection can mimic a reward change exactly

**An ideal model.** Fix a prompt. Suppose a change multiplies the probability of each reply by 4 to the power R and renormalizes. Use the same parent for each rule. Moving from the resulting Program distribution to Rescue then multiplies just the AI-only cell by four before normalization. Moving to Bonus halves the program-only cell, equivalently doubling its complement. These are population distributions. The training losses do not guarantee this form on test data.

**Rankings.** Let a and b be the Program probabilities of AI-only and program-only passes, both positive. We list each probability under Program, Rescue and Bonus in that order. AI-only probabilities are a, 4a/(1+3a), a/(1−b/2). Program-only probabilities are b, b/(1+3a), b/(2−b), respectively.

Because a+b ≤ 1, we have 3(1−a) > 2b. Rescue maximizes the first triple and Program the second. Strict rankings carry over to common positive averages when they hold on every prompt. This calculation explains why the ordering in Section 7 is plausible under a simple model.

**Exact alternative at serving time.** Let s be the known probability of the event to be upweighted under the Program distribution. For Rescue, mark an AI-only pass and set B=4. For Bonus, mark everything except a program-only pass and set B=2. The desired event probability is t=Bs/(1+(B−1)s). A service can reproduce the entire reweighted distribution by returning one of at most B independent Program draws. This is a special case of selection from multiple proposals ([Hu et al., 2025](https://proceedings.iclr.cc/paper_files/paper/2025/file/0907335ecf28faf15be54485dbcbe70e-Paper-Conference.pdf), Eq. 8). The following construction uses only membership and s.

Always returning the first draw gives event probability s. Returning the first event in the pool if present, otherwise the first draw, gives u=1−(1−s)^B. For 0 < s < 1, the inequality (1−s)^(1−B) ≥ 1+(B−1)s gives s ≤ t ≤ u. Use the second policy with probability (t−s)/(u−s) and the first otherwise. At either endpoint return the first draw. Both policies preserve the distribution of replies conditional on membership. The mixture has probability t on the event and therefore exactly the target law. Fewer proposals cannot suffice uniformly since t/s tends to B as s tends to zero. Without s, accepting each draw with probability one on the event and 1/B outside it gives the same distribution with at most B draws in expectation and no fixed cap.

**A finite-sample check of the bound.** For each draw index i, let pᵢ and qᵢ be event probabilities at the same prompt for reference and target. Under the four-proposal hypothesis qᵢ ≤ 4pᵢ. Assume independent draws within and across the two samples with fixed policies and prompts. Write X and Y for the respective event counts. For 0 ≤ z ≤ 1, the expectation of (1−z) to the X times (1+z/4) to the Y is the product over i of (1−z pᵢ)(1+z qᵢ/4), which is at most one.

Integrate the statistic uniformly over z from zero to one to obtain E. For a fixed test, Markov's inequality bounds the probability that E reaches c by 1/c ([Vovk and Wang, 2021](https://doi.org/10.1214/20-AOS2020)). Our grid pairs eight hybrids with their matched Program fits and all 23 fits and controls with the untuned parent. Four cells, two wordings and two checker definitions give 496 entries. A union bound would give a 5% threshold of 9,920 on a fixed grid. The grid was chosen after inspecting the results.

## I. Which serving alternatives can we rule out?

The unit example in Section 8 uses the untuned parent as a source of replies. We now ask a different question. Could a service have produced the observed AI-only pass rates on all 48 problems by choosing among a few replies from the *matched Program fit*?

**A bound with a specified model.** An answer cannot be selected unless it appears among the proposals. If an event has probability p for a given prompt, a service choosing one unedited reply from at most four independent draws can return the event with probability at most 1−(1−p)⁴, hence at most 4p. This restriction applies to any ranking rule. It requires a known proposal distribution. We used four because it is the largest pool in the experiment.

**Table 11.** **The largest discrepancy depends on what counts as a final answer.** Entries count AI-only passes in DPO replies out of 1,536 per fit on the original wording and 768 on the rewording. The relaxed checker ignores text after the last numeric box. Larger values of E give stronger evidence against selection from at most four matched Program draws under the sampling assumptions below.

| Wording | Seed | Program | Rescue | E | Relaxed Program | Relaxed Rescue | Relaxed E |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Original | 1 | 7 | 108 | 2,249 | 1 | 2 | 0.59 |
| Original | 2 | 5 | 180 | 13,648,975,849 | 0 | 9 | 3.33 |
| Reworded | 1 | 10 | 47 | 0.44 | 5 | 17 | 0.35 |
| Reworded | 2 | 10 | 41 | 0.33 | 5 | 12 | 0.27 |

Source data · [selection_grid.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/selection_grid.csv)

**One large discrepancy.** With the original wording and second seed, Rescue had 180 AI-only passes to Program's five. To account for fluctuations in both samples we use a nonnegative statistic E whose expectation is at most one under the bound, assuming independent draws at fixed prompts (Appendix H). Its value exceeded 13 billion here. The first seed showed a smaller discrepancy. On the reworded problems both seeds had E < 1.

We developed this check after inspecting these counts and trying several budgets. Of 496 comparisons at budget four, only the largest exceeded 9,920, a reference scale for a grid fixed in advance. These are exploratory diagnostics. No comparison using the untuned parent as the proposal model exceeded that scale. The large discrepancy challenges a particular source of proposals, leaving open other sources, edits or decoding changes.

**Why the checker matters.** Across both wordings, 200 of 221 AI-only passes for the second DPO Rescue fit already contained the correct integer in the last numeric box. Material after the box prevented a pass. Ignoring it lowers that fit's AI-only rate from 8.53% to 1.07%. On the original wording, dropping all six measurement templates leaves 32 versus three AI-only replies out of 960 per policy, giving E=3.17. The relaxed checker can also count a result that the reply later contradicts. Neither count establishes mathematical validity.

**Why the underlying model matters.** In the idealized reweighting model, a randomized selector with the correct event probabilities can exactly reproduce Rescue from four Program draws (Appendix H). The observed fits need not follow this model. Indeed, the largest discrepancy also challenges this idealization.

**The additional program selectors.** We [specified](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/units.md) three scoring rules after inspecting the marker rates. Each uses the first two, three or four members of the existing parent pools and returns the first maximizer. One accepts a program pass or a correct last numeric box followed by a unit mention. A second accepts a correct last numeric box regardless of the suffix (Figure 3). The third simply prefers the marker, giving an upper bound for any selector on these pools. At equal wording weights, seven of nine settings reach at least the lower of the two DPO Rescue rates. They are outside the eleven prespecified controls.

We use the [same numeric box pattern](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/units.py) as the training checker. The marker accepts mm, cm, millimeter, millimetre, centimeter, centimetre and the written plurals with no adjacent letters, ignoring case. It can count a later sentence or correction. The six test templates are 107, 108 and 206 through 209. Omitting any one preserves the separation of DPO Rescue from the original controls under equal weighting. The second wording alone can lose it.

## J. Additional decisions and reproducibility

**Accounting.** We collect 2,304 test replies for each of twelve fits and a separate reference sample from the parent. A higher-temperature control adds 2,304 replies and the four-candidate pools add 9,216. This gives 41,472 evaluation replies. The training bank contributes 4,096 replies, yielding 45,568 draws in the main study. The 768 validation answers and earlier exploratory development rounds are separate. All candidate pools are scored without executing generated content.

**Table 12.** **The primary detector withheld every control label.** Numbers in parentheses give the pool size. Ratio is distance divided by the decision radius. Nearest gives the forced label. Decision and Five features allow abstention for the primary and simpler detector respectively.

| Control | Ratio | Nearest | Decision | Five features |
| --- | --- | --- | --- | --- |
| Fresh draws | 2.81 | Program | Abstain | Abstain |
| Higher temperature | 8.55 | Program | Abstain | Abstain |
| Program (2) | 2.92 | Program | Abstain | Abstain |
| Program (3) | 5.52 | Program | Abstain | Abstain |
| Program (4) | 7.42 | Program | Abstain | Abstain |
| Rescue (2) | 4.64 | AI added | Abstain | Abstain |
| Rescue (3) | 8.07 | AI added | Abstain | Abstain |
| Rescue (4) | 12.41 | AI added | Abstain | Abstain |
| Bonus (2) | 3.10 | Program | Abstain | Abstain |
| Bonus (3) | 5.49 | Program | Abstain | Abstain |
| Bonus (4) | 7.29 | Program | Abstain | Abstain |

Source data · [decisions.csv](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/results/decisions.csv)

The acquisition used an 80 GB NVIDIA A100 with vLLM 0.22.0, PyTorch 2.11.0 and Transformers 5.9.0. We fixed checkpoint files, tokenizer inputs, sampling seeds, loss functions and the classification code in the [acquisition revision](https://github.com/BrandeisPatrick/openbench/tree/157f246d228680c888c82cf1b5d5bd2d9f65a558/experiments/factorial). The training seed varied adapter initialization and prompt order. All model and control samples used separate draw seeds except for the explicitly shared selection pools. We retained every generated response, including duplicates and replies cut short by the token limit.

**Replay.** The [numerical release](https://github.com/BrandeisPatrick/openbench/tree/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results) supplies the two retrospective box and unit flags, equality classes for repeated strings and numbers, paired AI scores, program decisions and sampling outcomes for each draw. It includes per-prompt aggregates, the anonymous predictions' digests and a commitment to the eventual labels. Readers can reconstruct the threshold decisions, rerank the original pools, recompute all features and replay the audit. The release excludes private model files, the acquisition key and generated text. The text-dependent parser and separate assessment cannot be independently checked from the numerical release.

**Scope of the evidence.** The study has one parent, one training bank, one AI grader, one machine checker and two training seeds. The calibration policies share the training data and many design choices with the targets. Multiple outputs reduce sampling error in features. They do not create additional trained models.

**Computational assistance.** An AI assistant implemented and ran the study, assessed the development samples with the automated grades hidden, and drafted the text and figures. The separate assessment used the displayed question and reference integer. A clear calculation and the correct final number were required. An unfinished expression alone was insufficient. Separate AI agents reviewed the manuscript for clarity, methods and presentation. Neither activity supplies human validation or peer review.
