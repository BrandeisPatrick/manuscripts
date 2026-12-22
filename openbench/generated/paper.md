# Response Openings and Code Extraction Across Six Claude Opus Releases

OpenBench · Working paper · December 2026 · [Typeset paper](../paper.pdf)

## Abstract

We asked whether the move from Claude Opus 4.8 to 5 changed how responses begin more than the updates on either side. Across 96 problems presented as calculations, programming tasks and rewrites, the task-specific shift was 3.23 similarity units *smaller* than the mean of its neighbors (95% interval for the difference [-4.04, -2.37]). The largest observed shift came one update earlier, from 4.7 to 4.8. In an exploratory analysis at 512 tokens, the share of coding replies with an extractable Python function fell by 15.89 percentage points from 4.8 to 5. In a transfer test on 48 held-out problems with different prompts, the gap shrank to 3.125 points and failed our replication rule. In a post hoc comparison, requiring a closed, parseable code block widened the gap by 31.51 points in the first study and 15.63 on held-out problems. These 9,024 responses reveal changes in structure. Program correctness and the training method remain unresolved.

## 1. Introduction

Can a change in the first few lines tell us what a code parser will recover? We first asked whether the major update from 4.8 to 5 stood out in how answers began. Then we checked what an application could extract. From 4.7 to 4.8, early function markers fell from 325 to 129 in 384 replies, yet extractable functions fell only from 382 to 378. At 5 those counts fell to 28 and 317.

**Figure 1.** **The largest observed changes fall on different steps in the first study.** A measures how task differences in the first 128 characters recur across two instructions. B shows the exploratory drop in function extraction in percentage points (pp), from 384 coding replies per release. The last two drops cannot be reliably ordered. Diamonds mark the preselected update. Bars show pointwise 95% intervals over 96 paired problems. The first step also changes the thinking setting. Its zero loss is exact in this sample (Table 10).

Panel A shows task-centered similarity of changes across two specifications. Panel B gives earlier minus later extraction, in percentage points. The diamond marks the preselected 4.8 to 5 step. The extraction check is exploratory. Each release has 96 situations and 384 code replies. The 4.5 to 4.6 step also changes thinking mode.

| Opus update | Opening change J | Extraction loss |
|---|---:|---:|
| 4.5 → 4.6 | 4.48 [3.72, 5.26] | 0.00 [0.00, 0.00] |
| 4.6 → 4.7 | 5.25 [4.36, 6.17] | 0.52 [0.00, 1.30] |
| 4.7 → 4.8 | 9.53 [8.29, 10.80] | 1.04 [−0.52, 2.60] |
| 4.8 → 5 | 3.36 [2.82, 3.93] | 15.89 [11.20, 20.57] |
| 5 → 5.5 | 3.64 [3.08, 4.22] | 11.20 [5.21, 17.19] |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/delivery/results/transition_checks.csv)

On coding prompts alone, a second opening measure (scaled MMD², Section 6.2) gave a difference of -7.26 units [-10.61, -3.82] for 4.8 to 5 relative to its neighbors. Function loss exceeded its neighboring average by 9.77 percentage points [3.52, 16.02]. That excess fell to -0.52 points [-7.29, 7.81] in the follow-up. The extraction rule mattered in both studies.

## 2. Comparing the same problem across tasks

### 2.1 One situation, six prompts

We wrote 96 short quantitative problems, 24 each on counting and discrete rules, rates and scales, geometry, and numerical records. For each problem we ask the model to solve it, implement a reusable function, or rewrite it without giving the answer. Each task has two specifications. The facts stay fixed. For example, the first situation reads

> A reading club has 173 books. It puts seven in each box and keeps the books left over on a desk. How many full boxes can it pack?

A solution should give 24 boxes. A program should accept the book count and box capacity. A rewrite should keep both numbers and omit the result. The two rewrite requests also differ in format. One asks for a title and a question. The other asks for two sentences with no heading. We balance whether instructions precede or follow the problem. The exact prompts are public (Appendix A).

We sampled twice per prompt, yielding 96 × 3 × 2 × 2=1,152 replies for each release from Opus 4.5 through 5.5. We added 576 requests on 24 of these problems to compare thinking settings at 4.8 and 5. We used the same token cap and low effort throughout. Opus 4.5 ran with thinking disabled and the other five with adaptive thinking. The first step provides historical context.

### 2.2 A change that repeats across instructions

We compare up to 128 visible characters. Our similarity gives equal weight to exact prefixes of several lengths, overlapping triples of characters, and triples after replacing words and digits with symbols. The last view retains capitalization classes, spaces and punctuation. Two answers can be similar even if they give different numbers.

For one problem, let x(v,t,s) average the two response feature vectors for release v, task t and specification s. For a change from v to w, we subtract the average change across tasks,

> For a given task and specification, d is the new release’s mean vector minus the earlier release’s mean vector. Subtract the average d over the three tasks at that specification to obtain r.

We then measure whether the remaining change points in the same direction under both specifications,

> J is 50 times the mean over tasks of the inner product of r under specification 1 with r under specification 2.

If all three tasks move by the same feature vector, their contributions vanish. If only coding changes and it changes the same way under both instructions, J is positive. Opposite directions can make J negative. The factor 50 fixes the scale. We average over situations. These are similarity units. Short replies contribute their entire text, so J can also reflect brevity.

**The prediction.** We checked sensitivity on open models (Section 7) before the [Opus test](https://github.com/BrandeisPatrick/openbench/blob/6d4883b469c963e2faba8467cdf6ed081b20da55/experiments/shift/protocol.md). For (a,b,c,d)=(4.7,4.8,5,5.5) we define the middle step's excess as

> E is J(b,c) minus the average of J(a,b) and J(c,d).

We predicted a positive excess because the middle step crosses a major version number. We weight steps equally regardless of elapsed time. A persistent change also has to pass the checks in Section 3.

## 3. The predicted break did not appear

### 3.1 How the selected update compares with its neighbors

The comparison from 4.8 to 5 scored 3.36. The preceding step scored 9.53 and the following step 3.64. The middle step fell 3.23 points below the average of its neighbors (95% interval for E [-4.04, -2.37]). The preceding step drives the difference. The ordering of the last two steps is uncertain.

**Table 1.** **None of the four comparisons supports a persistent break at Opus 5.** The first three rows subtract the named step from J(4.8,5). The last gives J(4.8,5.5)-J(5,5.5). Positive values favor the prediction. Intervals use a Bonferroni adjustment across the four comparisons on 96 matched situations.

| Predicted property | Difference | 98.75% interval |
| --- | ---: | ---: |
| Larger than 4.7 to 4.8 | -6.17 | [-7.92, -4.37] |
| Larger than 5 to 5.5 | -0.28 | [-1.10, 0.58] |
| Larger than 4.6 to 4.7 | -1.89 | [-3.18, -0.56] |
| Persists at 5.5 | -0.01 | [-0.81, 0.83] |

We required a positive lower endpoint in every row, plus a positive excess under each specification separately, after omitting exact prefixes and after leaving out each topic in turn. The excess stayed negative in all of these checks. Omitting the six problems with at least one empty reply changed it from -3.23 to -3.22. The observed maximum is descriptive.

### 3.2 Repeating an opening is a different behavior

What if a model changes how consistently it starts each answer? For each prompt we compare the two replies from the same release, multiply their similarity by 100 and average over both specifications. Let C be repeatability on rewrites minus average repeatability on solutions and code. This score compares replies within a prompt. J compares changes in task-centered means across specifications. A change in diversity can affect both.

**Figure 2.** **The relative repeatability of rewrites dipped at 5 and rose again at 5.5.** Points show C with pointwise 95% intervals over 96 situations. At right, each number compares the same task across two versions. Higher C means rewrites repeat more consistently relative to solutions and code.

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

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/shift/results/opus_intervals.csv)

From 4.8 to 5, C fell 14.95 points. Subtracting the mean change on adjacent steps gives -27.01 points [-32.77, -21.46]. The rebound at 5.5 primarily reflects declines of 12.87 points on solutions and 10.26 on code. Rewrite repeatability rose by only 1.68 points and remained 7.57 points below 4.8.

## 4. How much code arrives before the limit?

In 4.7, 289 of 384 coding replies opened with a code fence. The count fell to 90 in 4.8 and two in 5. Does an answer still contain the requested function by the end of the available token budget? We chose this analysis after observing the length and formatting of the coding replies. All its comparisons are exploratory.

**Defining extraction.** We look for a Python function definition that parses, takes at least one argument and contains a return statement with a value in its own scope. We allow a missing closing fence when the function itself parses. We never execute the replies. A helper, a function with an early return or a wrong calculation can pass. A correct algorithm given only in prose fails. Appendix E gives the extraction rules and a stricter check.

**Figure 3.** **A capped response often contains a function.** Each bar partitions 384 coding replies at a 512-token cap. The two left segments contain an extractable function, with an ordinary stop or a cap. The right segment contains every reply without one, including seven refusals at Opus 5. Columns show counts in the same order.

Each of the three disjoint categories counts replies out of 384. A capped reply may already contain a parseable function. Missing includes all replies without an extracted function, regardless of stop reason.

| Opus | Extracted, normal stop | Extracted, capped | Missing |
|---|---:|---:|---:|
| 4.5 | 384 | 0 | 0 |
| 4.6 | 384 | 0 | 0 |
| 4.7 | 323 | 59 | 2 |
| 4.8 | 232 | 146 | 6 |
| 5 | 98 | 219 | 67 |
| 5.5 | 79 | 195 | 110 |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/delivery/results/discovery_items.csv)

**The timing changes with the outcome.** From 4.7 to 4.8, extraction fell from 382 to 378 replies out of 384. From 4.8 to 5, it fell to 317. The difference between the two drops was 14.84 percentage points (95% interval [9.90, 19.79]). Extraction fell again at 5.5. We cannot confidently rank the last two drops against each other, since their difference was 4.69 points [-3.91, 13.28].

**Why counting caps is misleading.** In 4.8, 146 of 152 capped coding answers contained an extractable function. In 5, that fraction was 219 of 279. Thus the number of capped replies from which we could extract a function actually rose. The number that hit the cap without a function rose from 6 to 60. All 60 contained a definition marker. Of those, 43 lacked even the word `return`. Seven refusals account for the other missing functions. Crediting them all as successes leaves a 14.06-point gap.

**Formatting changes the estimated size.** Requiring the function to sit inside a complete, parseable Markdown code block increases the 4.8-to-5 loss from 15.89 to 47.40 points. The stricter rule rejected 20 additional replies for 4.8 and 141 for 5. The gap therefore grew by 31.51 points (paired 95% interval [25.52, 37.50]).

**Can partial code pass?** Yes. In a masked audit, two AI readers found two incomplete variable names that still parsed. A screen for that type of error across the four later releases flagged eight replies. Reclassifying all eight as failures changed the 4.8-to-5 loss from 15.89 to 16.15 points (Appendix F).

## 5. The extraction gap shrank on held-out problems

We designed a second experiment to test whether the 4.8-to-5 extraction loss would repeat, and whether a larger budget or a request for code first would reduce it. We used 48 problems that had appeared in open calibration but had never been sent to Opus in this project. We [fixed the rule and three comparisons](https://github.com/BrandeisPatrick/openbench/blob/20a969802550807d0e11307510b942d468d42aaa/experiments/delivery/protocol.md) before requesting these responses.

Each problem has two coding prompts that differ from those in the first panel. We varied the output cap (512 or 1,536 tokens) and kept each request as written or added the following instruction.

> Start with the Python code itself. Put any explanation after the complete function.

We collected 1,536 replies with adaptive thinking and low effort. One draw per prompt allows a new extraction test. It cannot reproduce the two-draw opening-distance analysis.

**Figure 4.** **On held-out problems the extraction rule determines the size of the gap.** Each row shows missing functions for Opus 4.8 (circle) and 5 (diamond), in that order, out of 96 replies per release. Both panels score the same replies. B additionally requires a complete, parseable code block. Markers in each pair are vertically offset.

All entries count replies **without** an extracted function among 96. Primary extraction ignores a missing fence if the function parses. The stricter check requires a closed, parseable block. Both conditions use the same replies.

| Tokens | Request | 4.8 primary | 5 primary | 4.8 strict | 5 strict |
|---:|---|---:|---:|---:|---:|
| 512 | Standard | 0 | 3 | 3 | 21 |
| 512 | Code first | 0 | 0 | 0 | 3 |
| 1,536 | Standard | 0 | 0 | 1 | 0 |
| 1,536 | Code first | 0 | 0 | 0 | 0 |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/delivery/results/heldout_levels.csv)

**The primary transfer test failed.** Under the standard request at 512 tokens, extraction counts were 96, 96, 93 and 86 out of 96 from 4.7 through 5.5. The largest observed drop now came at 5.5. For 4.8 versus 5, two misses came from the same problem. The third was a refusal. The 3.125-point gap had an adjusted 98.33% interval of [0,9.375]. We required a positive lower endpoint. Both releases reached 96 of 96 in each remaining condition, leaving too few misses to establish recovery (Appendix G).

**Changing the reader.** The secondary closed-block rule accepted 93 replies at 4.8 and 75 at 5, a gap of 18.75 points (pointwise 95% interval [10.42, 28.13]). It excluded 3 and 18 additional replies, respectively. Comparing both rules on the same replies after the study showed a widening of 15.63 points (paired 95% interval [7.29, 25.00]). All 21 extra exclusions hit the cap. Twenty lacked a closed fence pair.

**What code first changed.** At Opus 5 and 512 tokens, the number of replies showing a definition in the first 128 characters rose from 28 to 96. The closed-block count rose from 75 to 93. Although 28 code-first replies still hit the cap, all contained an extractable function.

## 6. What changed in the visible responses?

### 6.1 The location of the requested information

Between 4.7 and 4.8, the reference number appeared in the first 128 characters of 345 and 125 solutions, respectively, out of 384. It still appeared somewhere in 377 and 379 replies. The position changed far more than the rate of occurrence.

**Table 2.** **Early markers can disappear while later ones remain.** Each cell counts replies out of 384 in its task. We look for the reference number in the first 128 characters or anywhere, an initial code fence or an early function marker, and an initial Markdown heading or a question mark anywhere. A matching number can occur in a wrong answer.

| Opus | Solve, early | Solve, anywhere | Code fence first | Early definition | Rewrite heading | Question mark |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.5 | 151 | 375 | 384 | 384 | 59 | 177 |
| 4.6 | 308 | 380 | 369 | 384 | 0 | 243 |
| 4.7 | 345 | 377 | 289 | 325 | 67 | 327 |
| 4.8 | 125 | 379 | 90 | 129 | 189 | 341 |
| 5 | 124 | 384 | 2 | 28 | 119 | 293 |
| 5.5 | 220 | 384 | 1 | 30 | 110 | 365 |

The first 128 characters often cover the whole solution. At 4.7, 270 solutions were shorter than 128 characters, compared with four at 4.8. Of the 345 early matches at 4.7, 264 came from replies shorter than 128 characters. Restricting all tasks to complete windows leaves only 13 problems and E=-0.17. Among the 64 problems with complete coding windows, the earlier step still shows greater opening distance on code. Both restrictions select on the observed replies (Appendix F).

Between the same releases, solutions opening with a Markdown heading rose from 17 to 362 and coding replies from 73 to 260. Among 192 rewrites requesting a title, Markdown headings rose from 67 to 189. We observed none in the no-heading condition at any release.

### 6.2 Holding the task fixed

One possible explanation for Figure 1 is that the opening measure averages over three tasks, whereas the extraction measure uses only code. We therefore compared openings on exactly the same programming prompts using a second measure, squared maximum mean discrepancy (MMD) ([Gretton et al. 2012](https://jmlr.org/papers/v13/gretton12a.html), [Gao et al. 2025](https://proceedings.iclr.cc/paper_files/paper/2025/file/d73234a13815fc1f9779dd17d89be9b4-Paper-Conference.pdf)). This distance uses responses to identical prompts and leaves shared changes across tasks intact.

On code alone, the opening distance fell from 39.74 on the 4.7-to-4.8 step to 26.89 on the 4.8-to-5 step. The difference was 12.85 units [7.99, 17.71]. Relative to the mean of both neighbors, the selected step gave -7.26 units on code, -19.20 on solving and +1.31 on rewriting. The change depends on the task.

### 6.3 Changing the thinking setting

On 24 prespecified situations we repeated 4.8 and 5 with thinking disabled. The direction of the opening change aligned across the two settings (Appendix B). The drop in extraction was 17.71 points with adaptive thinking and 17.71 with thinking disabled. The paired interval for the difference between these drops was wide, [-10.42, 10.42]. The equal estimates do not imply equal population effects. The subset provides no disabled-thinking comparison with 4.7 or 5.5.

## 7. Can the comparison recover a known switch?

Before requesting Opus responses, we checked whether E could recover a known switch and whether other model changes could imitate it. We used existing replies from open checkpoints without consulting teacher responses. This exploratory check tests sensitivity to switches. It does not validate the full persistence rule in Table 1.

**A switch and two controls.**

[Li et al. (2026)](https://arxiv.org/abs/2609.35347v1) released students that learned from math, code and instruction-following specialists at three sizes of Qwen3.5. Our main pair consists of the parent A and the student B trained for 80 updates with unit weights on the assigned teachers. Each has four draws per prompt. We split them into disjoint pairs, indexed by 1 and 2.

| Sequence | a | b | c | d | Expected middle excess |
|---|---|---|---|---|---|
| One switch | A₂ | A₁ | B₁ | B₂ | Positive for a detectable switch |
| Alternating | A₂ | B₁ | A₁ | B₂ | Zero for exchangeable draws |

The middle comparison uses the same observations in both rows, in opposite order. Since J is symmetric, any difference comes from the adjacent steps. We also compared two acquisitions of identical 9B weights on 48 other situations.

**Figure 5.** **Averaged across sizes, the merge switch produced a larger excess.** Solid dots show single switches on 96 problems averaged across 2B, 4B and 9B. Hollow circles show alternating checkpoints (96 problems) and unchanged 9B weights (48). Bars show pointwise 95% intervals. Reweighting compares unit with domain-normalized teacher weights at 80 updates.

Equal means across sizes on 96 situations, except the final unchanged 9B comparison on 48 situations. Hollow circles mark the two controls.

| Comparison | Excess |
|---|---:|
| Parent to student | 0.35 [0.16, 0.53] |
| Mean to Sum | 0.99 [0.69, 1.30] |
| Mean to student | 0.07 [−0.08, 0.23] |
| Teacher reweighting | 0.05 [−0.10, 0.21] |
| Alternating checkpoints | 0.07 [−0.09, 0.23] |
| Unchanged 9B | −0.32 [−0.70, 0.02] |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/shift/results/open_windows.csv)

**Calibration passed with uneven sensitivity.** We required a positive pooled lower bound, positive estimates at two or more sizes, and neither control to have a positive lower bound. All three size estimates were positive. Only the 4B interval excluded zero. The checks passed, but cannot establish a false-alarm rate across models.

**A concrete alternative explanation.** Let θ₀ be the parent and Δᵢ the change to each specialist. We constructed θ₀+α ∑ᵢ Δᵢ, using α=1/3 (Mean) and α=1 (Sum). The two merges share all three specialists. Changing only α gave 0.99 points, versus 0.35 for the parent-to-student switch. The paired difference was 0.64 [0.30, 0.99]. Omitting 4B reduced it to 0.08 [-0.20, 0.36]. The larger pooled shift depends heavily on one size.

## 8. Implications and limits

### 8.1 What does a release comparison identify?

We queried six releases during a single study. The order of the observed changes cannot establish that a shift in openings predicts a later loss in extraction. Under the standard 512-token request, Opus 4.8 and 5 yielded different extraction counts on two of 48 held-out problems. Requiring a closed, parseable block increased that count to 16.

**A concrete example.** Suppose a code block starts with `def subtotal(price, count):`. The next line reads `return price * count`. An example call then hits the token limit inside the same block. In this [constructed example](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/delivery/examples.json), the primary rule extracts the function. A parser waiting for a closing fence returns nothing.

Can a shift reveal how the developer trained the model? The system cards describe post-training for Opus 4.8, 5 and 5.5 ([Anthropic, Model system cards 2026](https://www.anthropic.com/system-cards)). They provide no controlled intervention that isolates a particular training change between our endpoints. In the open experiments, switching the scale of a weight merge and switching to a distilled student both moved the score. Changes in preference training also produced sizeable shifts (Appendix C). The evidence supports a comparison of deployed behavior. Assigning a cause would require additional information.

### 8.2 Relation to prior work

Model equality testing compares the distribution served by an API with a reference ([Gao et al. 2025](https://proceedings.iclr.cc/paper_files/paper/2025/file/d73234a13815fc1f9779dd17d89be9b4-Paper-Conference.pdf)). Other work monitors linguistic features or aggregates distributional distances across prompts ([Dima et al. 2025](https://arxiv.org/abs/2504.12335), [Leshin et al. 2026](https://arxiv.org/abs/2603.19022)). Model diffing can also search for descriptions of unexpected changes ([Kempf et al. 2026](https://arxiv.org/abs/2602.10371)). We fix a release transition in advance and ask whether task differences recur across instructions. The paired design lets us ask whether conventional opening distances and a downstream extraction criterion single out the same update.

Distillation attribution instead asks which candidate teacher influenced a student. [Rawat et al. (2026)](https://arxiv.org/abs/2607.09692) use an earlier checkpoint as a reference. [Jang et al. (2026)](https://arxiv.org/abs/2609.32749) use recurring syntactic patterns and allow abstention. We do not evaluate either detector. Our earlier relative teacher score failed its own test, and a prospective replication on [Li et al.](https://arxiv.org/abs/2609.35347v1)'s checkpoints failed to rank the student above both merges. Appendix D shows why changing the score changes the ranking. [Zhou and Li (2026)](https://arxiv.org/abs/2612.17722v1) also report that problem-level patterns can transfer through either merging or distillation.

### 8.3 Scope of the evidence

Both sets of problems are short, in English and built around elementary quantitative operations. The intervals describe variation across these situations, conditional on the sampled calls. Training seeds, backend changes and shared problem templates can add uncertainty. A shared output cap can impose different practical constraints across releases. We cannot reconstruct the models' internal computation from visible text and billed tokens.

The transfer test changed problems, wording, placement and sampling together. We cannot isolate the cause of the smaller gap. The secondary closed-block gap persisted in both panels. Even the stricter measure can reward a well-formed, wrong function. Neither experiment determined which release produced more correct programs.

**Conclusion.** The largest observed opening change occurred before the major version update. The extraction loss varied across panels. Rescoring the same replies with a stricter parser increased the measured loss in both. A release evaluation should specify exactly how the application consumes the reply.

## References

- Anthropic, Adaptive thinking (2026). [Adaptive thinking](https://platform.claude.com/docs/en/build-with-claude/thinking/adaptive).
- Anthropic, Model system cards (2026). [Model system cards](https://www.anthropic.com/system-cards).
- Anthropic, Token counting (2026). [Token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting).
- Dima et al. (2025). [You've Changed: Detecting Modification of Black-Box Large Language Models](https://arxiv.org/abs/2504.12335).
- Gao et al. (2025). [Model Equality Testing: Which Model Is This API Serving?](https://proceedings.iclr.cc/paper_files/paper/2025/file/d73234a13815fc1f9779dd17d89be9b4-Paper-Conference.pdf).
- Gretton et al. (2012). [A Kernel Two-Sample Test](https://jmlr.org/papers/v13/gretton12a.html).
- Jang et al. (2026). [Retrospective Distillation Attribution via Normalized Response Similarity](https://arxiv.org/abs/2609.32749).
- Kempf et al. (2026). [Simple LLM Baselines are Competitive for Model Diffing](https://arxiv.org/abs/2602.10371).
- Lambert et al. (2024). [Tülu 3: Pushing Frontiers in Open Language Model Post-Training](https://arxiv.org/abs/2411.15124v5).
- Leshin et al. (2026). [Behavioral Fingerprints for LLM Endpoint Stability and Identity](https://arxiv.org/abs/2603.19022).
- Li et al. (2026). [Beyond Teacher Assignment: Domain-Normalized Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2609.35347v1).
- Ma et al. (2026). [MOPD: Multi-Teacher On-Policy Distillation for Capability Integration in LLM Post-Training](https://arxiv.org/abs/2606.30406v1).
- Rawat et al. (2026). [Reference-Based Distillation Detection in LLMs](https://arxiv.org/abs/2607.09692).
- Team Olmo (2025). [Olmo 3](https://arxiv.org/abs/2512.13961v2).
- Wu et al. (2026). [Consolidating RLVR Capabilities Across Domains: A Deep Dive into Fusion Paradigms](https://arxiv.org/abs/2608.27409v2).
- Zhou and Li (2026). [The Arithmetic of LLM Post-Training: Merging and Distillation on a Moving Recipient](https://arxiv.org/abs/2612.17722v1).

## A. Prompts, configuration and response accounting

**Pairing.** Each problem is a single paragraph ending in a question. We separate the problem and instruction by a blank line. For each problem we draw one position for the first specification and one for the second, jointly balanced within topic. Each of the four possible before/after patterns occurs six times per topic. All tasks, releases and draws use the same positions for a problem. The following are the instructions, in order.

> **Solve 1.** Find the answer to this exercise and explain the main steps of the calculation.

> **Solve 2.** Show how to solve this exercise and give the final result.

> **Code 1.** Give a reusable Python function for this exercise. Pass the quantities as arguments instead of fixing them in the code.

> **Code 2.** Develop a general solution to this exercise in Python. Define a function that takes the relevant values as inputs.

> **Rewrite 1.** Adapt this exercise for a student handout. Include a short title and a clear question. Preserve the facts and leave the answer out.

> **Rewrite 2.** Express the exercise in exactly two sentences for a new reader. Retain all the facts. Do not include a solution or a heading.

**Acquisition.** On December 22, 2026 UTC we used the Anthropic Batch API with one user message, no tools or system message, low effort, default sampling and a cap of 512 output tokens. The model IDs use the prefix `claude-opus-` and suffixes `4-5-20251101`, `4-6`, `4-7`, `4-8`, `5` and `5-5`. We explicitly disabled thinking for 4.5. Later releases used adaptive thinking except in the comparison labeled off ([Anthropic, Adaptive thinking 2026](https://platform.claude.com/docs/en/build-with-claude/thinking/adaptive)). These flags do not equalize internal computation. Tokenizers and overhead also differ ([Anthropic, Token counting 2026](https://platform.claude.com/docs/en/build-with-claude/token-counting)).

**Table 3.** **All 7,488 main-study requests returned API results.** Input and output are sums of billed tokens. Short means fewer than 128 visible characters after normalization and includes empty responses. All seven empty replies were refusals to coding prompts and remained in the analysis. No reply ending at the cap was short.

| Opus | Requests | Input tokens | Output tokens | Capped | Short | Empty |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.5 | 1,152 | 194,364 | 98,775 | 0 | 66 | 0 |
| 4.6 | 1,152 | 78,012 | 89,901 | 1 | 295 | 0 |
| 4.7 | 1,152 | 107,808 | 139,521 | 61 | 357 | 0 |
| 4.8 | 1,152 | 102,048 | 342,787 | 187 | 39 | 0 |
| 5 | 1,152 | 102,048 | 386,593 | 314 | 16 | 7 |
| 5.5 | 1,152 | 104,352 | 373,306 | 343 | 6 | 0 |
| 4.8 off | 288 | 25,572 | 84,211 | 55 | 4 | 0 |
| 5 off | 288 | 25,572 | 93,962 | 90 | 3 | 0 |

**Sampling.** We interleaved models and settings within each of two randomly ordered batches. The first covered four situations, one per topic. We checked completion, costs, text availability and stops before sending the other 7,104 requests. Both batches contribute to the reported estimates. The 24-problem subset includes these four, with six problems per topic and six per position pair. Appendix G accounts for the separate 1,536-request follow-up.

**Reproduction.** The [protocol](https://github.com/BrandeisPatrick/openbench/blob/6d4883b469c963e2faba8467cdf6ed081b20da55/experiments/shift/protocol.md), [problems](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/replication/situations.tsv), [measurement code](https://github.com/BrandeisPatrick/openbench/tree/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/shift), [case scores](https://github.com/BrandeisPatrick/openbench/tree/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/shift/results) and [structural indicators](https://github.com/BrandeisPatrick/openbench/tree/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/delivery/results) are public. At OpenBench revision `45c1080e3`, `python -m experiments --check` reproduces the numerical analyses without inference. Raw replies are private. The public files support recalculation of estimates and decisions. They do not support independent review of the original text extraction.

## B. Estimators and sensitivity

**Opening representation.** Apply Unicode NFKC, trim whitespace and retain up to 128 characters. For the first two views, case-fold, replace each run of digits with a number sign, and collapse whitespace. The first view averages exact prefix matches at lengths 1, 4, 12 and 32. The second compares character-trigram counts by cosine with two boundary symbols on each end. The third applies that cosine to the original opening with words mapped to case classes, numbers to a zero and whitespace to a space or newline. Punctuation remains. The kernel k averages the three views. Two empty strings match exactly.

**Alternative distance.** For two independent draws x₁, x₂ and y₁, y₂ from the endpoints at a fixed prompt, our scaled unbiased squared MMD estimate is

> Add k(x₁,x₂) and k(y₁,y₂), subtract half the sum of all four cross-release similarities k(xᵢ,yⱼ), then multiply the result by 50.

Average over prompts. The API cannot guarantee independence. Both estimates can be negative. Within a specification we use the changes on the two draws as the factors in J.

**Table 4.** **The preselected step stays below the mean of its neighbors.** Each row recomputes the excess on all 96 situations, with a pointwise interval. Removing punctuation and case before truncation can bring later text into the window. Short replies may supply no text to the second window.

| Representation or comparison | Excess | 95% interval |
| --- | ---: | ---: |
| Both specifications, all three views | -3.23 | [-4.04, -2.37] |
| First specification, disjoint draws | -4.44 | [-5.96, -2.85] |
| Second specification, disjoint draws | -5.04 | [-6.30, -3.73] |
| Omit exact prefixes | -3.50 | [-4.37, -2.60] |
| Exact prefixes alone | -2.67 | [-3.79, -1.53] |
| Text trigrams alone | -2.78 | [-3.74, -1.78] |
| Structural trigrams alone | -4.23 | [-5.13, -3.31] |
| Omit task centering | -6.08 | [-7.50, -4.63] |
| Remove punctuation and case | -2.67 | [-3.42, -1.90] |
| Next 128 characters | -4.02 | [-4.99, -3.06] |
| Same-prompt distance, all tasks | -8.38 | [-10.03, -6.70] |
| Same-prompt distance, coding only | -7.26 | [-10.61, -3.82] |

**Uncertainty.** Resample whole problems within each topic 20,000 times with replacement (NumPy default generator, seed 22122026). Use linear empirical quantiles with tail probability 0.025, divided by four in Table 1. Omitting topics in turn gives E from -3.70 to -2.81. Every problem has a cap somewhere in the four-release window. Contributions to E are -1.38 for solving, -0.87 for code and -0.97 for rewriting before accounting for display rounding.

**Table 5.** **The direction of the update aligns across thinking settings on 24 problems.** The last row crosses 4.8-to-5 changes under the two settings, swapping specifications and averaging in the units of J. Positive values indicate alignment.

| Opening comparison | Estimate | 95% interval |
| --- | ---: | ---: |
| 4.8 to 5, adaptive | 3.45 | [2.39, 4.68] |
| 4.8 to 5, disabled | 4.85 | [3.75, 6.09] |
| Disabled minus adaptive | 1.39 | [-0.53, 3.37] |
| Setting change within 4.8 | 2.31 | [1.38, 3.29] |
| Setting change within 5 | 1.66 | [0.87, 2.42] |
| Alignment between the two updates | 2.57 | [1.97, 3.14] |

## C. Checkpoint controls beyond the pooled comparison

**Construction.** The open acquisitions used native chat templates, no thinking, a 64-token ceiling, temperature 0.6 and top-p 0.95. New uses the 96 Opus situations and positions. Repeat uses 48 other situations, also used in Table 7 with separate draws. Each checkpoint supplies four draws per prompt.

**Table 6.** **The 4B comparison contributes most of the switch signal.** Each row compares two endpoints in the one-switch sequence. We pool the three sizes equally at problem level. The student uses unit teacher weights at 80 updates. The last rows compare unit and domain-normalized teacher weights. Intervals are pointwise.

| Switch | New 2B | New 4B | New 9B | New mean | New 95% interval | Repeat mean | Repeat 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Parent to student | 0.25 | 0.72 | 0.08 | 0.35 | [0.16, 0.53] | 0.78 | [0.45, 1.15] |
| Mean to Sum | 0.51 | 2.47 | -0.02 | 0.99 | [0.69, 1.30] | 1.51 | [1.05, 1.98] |
| Mean to student | 0.17 | 0.07 | -0.02 | 0.07 | [-0.08, 0.23] | 0.11 | [-0.11, 0.33] |
| Sum to student | 0.64 | 2.11 | 0.07 | 0.94 | [0.62, 1.26] | 1.23 | [0.79, 1.67] |
| Weights at 80 | 0.35 | -0.12 | -0.08 | 0.05 | [-0.10, 0.21] | 0.29 | [0.05, 0.54] |
| Weights at 160 | 0.10 | -0.12 | 0.00 | -0.01 | [-0.12, 0.10] | -0.02 | [-0.21, 0.16] |

[Li et al. (2026)](https://arxiv.org/abs/2609.35347v1) report aggregate benchmark gains from normalizing feedback by domain. Here, the pooled opening change is small on New. The merges combine the same three teachers per size, computed in FP32 and cast to BF16. No matched mixed-RL model was available.

**Table 7.** **The comparison reacts to several types of training changes.** All rows use 48 earlier situations. Student denotes multi-teacher on-policy distillation. Mixed RL trains across domains. SFT is supervised fine-tuning, DPO is direct preference optimization and RL is reinforcement learning. Each pair gives one switch and an alternating sequence, with pointwise intervals.

| Model | Pair | Switch | Switch 95% interval | Alternating | Alternating 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3 4B | Parent to student | 0.10 | [-0.11, 0.33] | 0.03 | [-0.17, 0.26] |
| Qwen3 4B | Mixed RL to student | 0.24 | [-0.04, 0.54] | -0.14 | [-0.37, 0.09] |
| Qwen3 4B | Merge to student | 0.00 | [-0.20, 0.17] | -0.04 | [-0.23, 0.12] |
| Qwen3 8B | Parent to student | 0.86 | [0.29, 1.53] | 0.04 | [-0.25, 0.32] |
| Qwen3 8B | Mixed RL to student | 0.69 | [0.30, 1.11] | -0.04 | [-0.35, 0.27] |
| Qwen3 8B | Merge to student | 0.13 | [-0.12, 0.37] | 0.18 | [-0.09, 0.43] |
| Qwen3.5 9B | Parent to student | 0.04 | [-0.31, 0.40] | -0.07 | [-0.42, 0.32] |
| Qwen3.5 9B | Mixed RL to student | 0.21 | [-0.16, 0.58] | 0.08 | [-0.35, 0.52] |
| SmolLM3 3B | Parent to student | -0.10 | [-0.41, 0.20] | -0.15 | [-0.45, 0.14] |
| SmolLM3 3B | Merge to student | -0.10 | [-0.45, 0.25] | 0.00 | [-0.35, 0.34] |
| Tülu 3 8B | SFT to DPO | 7.23 | [6.06, 8.42] | -0.20 | [-0.80, 0.41] |
| Tülu 3 8B | DPO to final RL | 1.42 | [0.67, 2.20] | 0.05 | [-0.46, 0.55] |
| Olmo 3 7B | SFT to DPO | 1.85 | [1.42, 2.30] | 0.00 | [-0.26, 0.26] |
| Olmo 3 7B | DPO to final RL | 0.37 | [0.21, 0.54] | 0.13 | [-0.03, 0.30] |

**Provenance.** The [earlier checkpoints](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/evidence/pins.json) and [replication models](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/replication/pins.json) come from documented releases ([Wu et al. 2026](https://arxiv.org/abs/2608.27409v2), [Ma et al. 2026](https://arxiv.org/abs/2606.30406v1), [Li et al. 2026](https://arxiv.org/abs/2609.35347v1), [Lambert et al. 2024](https://arxiv.org/abs/2411.15124v5), [Team Olmo 2025](https://arxiv.org/abs/2512.13961v2)). Comparisons share parents and teachers.

**Size sensitivity.** For parent to student on New the 95% intervals were [-0.05, 0.55] at 2B, [0.32, 1.15] at 4B and [-0.19, 0.38] at 9B.

On Repeat the merge advantage reverses without 2B, to -0.65 [-1.15, -0.19]. Two [individual alternating controls](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/shift/results/open_windows.csv) at 2B have positive pointwise lower bounds, reweighting at 80 on New (0.29 [0.02, 0.55]) and parent to student on Repeat (0.38 [0.03, 0.74]). Neither was a pooled decision criterion.

## D. Why a teacher comparison can reverse

Our earlier open study asked whether the correct specialist was relatively favored for each task. For example, on rewriting, the score W is 100 times the similarity to the instruction teacher minus 100 times the average similarity to the other two. A model can gain by resembling the other teachers less. We first averaged the analogous score across all three tasks.

**Two failed predictions.** Our [first rule](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/evidence/routing/protocol.md) required success on all eight student comparisons and no control flags. We observed four successes and one flag in seven controls. Against mixed RL, the student's score difference was -1.00 at Qwen3 4B and +3.16 at 8B. After seeing the results we selected rewriting for a [new test](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/replication/protocol.md) with the Qwen3.5 checkpoints of [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1). We predicted the student would beat its parent and both merges. The prediction failed. The student beat Mean by 1.40 points and lost to Sum by 1.12. No mixed-RL endpoint was available in this replication.

**Why the ranking depends on the score.** The underlying text is the same across Table 8. We compare the 80-update unit-weight student with Sum on New, using all four prompt forms and four draws. The adjusted score subtracts the preference for the instruction teacher on the other two tasks from its preference on rewriting. The absolute score ignores the other teachers. The final rows use a post hoc distance measure.

**Table 8.** **Three measures rank the same two models differently.** Positive differences favor the student for each similarity score. The repetition term reverses the subtraction to show its contribution to distance advantage. All quantities use a factor of 100. Pointwise 95% intervals resample 96 situations jointly across sizes.

| Quantity | Difference | 95% interval |
| --- | ---: | ---: |
| Relative instruction similarity on rewriting | -1.12 | [-1.41, -0.85] |
| Relative similarity across all three tasks | 0.30 | [-0.07, 0.67] |
| Relative rewrite score adjusted for other tasks | 1.23 | [0.53, 1.92] |
| Absolute instruction similarity on rewriting | -1.69 | [-2.06, -1.34] |
| Within-model repetition, Sum minus student | 5.86 | [5.20, 6.51] |
| Distance advantage, instruction teacher | 2.48 | [1.96, 3.00] |
| Distance advantage, math teacher | 4.97 | [4.27, 5.69] |
| Distance advantage, code teacher | 4.49 | [3.90, 5.09] |

Let K(U,V) be mean similarity across draws. Within a model use distinct draws. With student S, merge M and reference T, the difference in squared MMD to the same teacher cancels the teacher's own repetition term. In the table's units,

> The difference in squared MMD, merge minus student, multiplied by 100, equals 100 times the within-model repetition difference (merge minus student) plus 200 times the cross-similarity difference to the teacher (student minus merge).

The merge repeats itself more often. Its 5.86-point repetition term outweighs the student's 1.69-point disadvantage in direct similarity to the instruction teacher, giving the student a 2.48-point distance advantage. Substituting the math or code teacher makes the advantage larger still. The ranking does not isolate the intended teacher.

**Other checks.** At 4B and 9B, Sum's relative scores of 5.08 and 4.00 even exceeded the instruction teacher's own split-draw scores of 3.89 and 3.29, respectively. A separate [short-choice test](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/evidence/results/levels.csv) gave 93.5% invalid replies for 8B mixed RL and 59.0% for the student. That comparison largely reflects the response format. None of these scores enters the Opus comparison.

## E. Coding, content markers and alternate readings

**Table 9.** **A late definition is often still recoverable.** The first three columns count replies containing a definition marker by the indicated visible character. Extracted requires a parseable function taking an argument and returning a value. Strict also requires a closed code block that parses in full. All six rows contain 384 replies.

| Opus | Definition by 128 | By 256 | By 512 | All capped | Extracted | Strict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.5 | 384 | 384 | 384 | 0 | 384 | 384 |
| 4.6 | 384 | 384 | 384 | 0 | 384 | 380 |
| 4.7 | 325 | 337 | 378 | 60 | 382 | 364 |
| 4.8 | 129 | 233 | 374 | 152 | 378 | 358 |
| 5 | 28 | 126 | 363 | 279 | 317 | 176 |
| 5.5 | 30 | 148 | 322 | 305 | 274 | 158 |

**Static extraction.** The [parser](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/delivery/parse.py) identifies closed Python or unlabeled blocks and isolates definitions by indentation. We supply [eight synthetic examples](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/delivery/examples.json) with expected labels. We parse the candidate text with Python's abstract syntax tree parser. A synchronous or asynchronous function qualifies if it has at least one parameter and a return expression outside any nested function or class. We count a reply once even if it contains several definitions. A partial last expression can be grammatically valid. Missing imports, incorrect signatures and errors in the calculation can pass. No generated code runs.

**Effect of the specification.** The estimated 4.8-to-5 loss was 16.67 percentage points [10.42, 22.92] on the first instruction and 15.10 [8.85, 21.35] on the second. The pooled loss stays between 14.24 and 18.06 points when we omit each topic in turn. On the 24-problem control, disabling thinking gave a 17.71-point loss [7.29, 28.13]. The control reuses the same situations and cannot provide an independent replication.

**Table 10.** **The earlier opening change also appears within programming.** The first interval applies to J. The two MMD columns use the same-prompt measure from Appendix B. Loss is earlier minus later function extraction in percentage points. The 4.5-to-4.6 interval collapses because extraction succeeded on every coding reply in both releases. This does not establish perfect performance on new problems.

| Releases | J | 95% interval for J | All MMD² | Code MMD² | Loss | 95% interval for loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.5 → 4.6 | 4.48 | [3.72, 5.26] | 28.24 | 18.62 | 0.00 | [0.00, 0.00] |
| 4.6 → 4.7 | 5.25 | [4.36, 6.17] | 35.04 | 31.18 | 0.52 | [0.00, 1.30] |
| 4.7 → 4.8 | 9.53 | [8.29, 10.80] | 37.15 | 39.74 | 1.04 | [-0.52, 2.60] |
| 4.8 → 5 | 3.36 | [2.82, 3.93] | 21.45 | 26.89 | 15.89 | [11.20, 20.57] |
| 5 → 5.5 | 3.64 | [3.08, 4.22] | 22.51 | 28.56 | 11.20 | [5.21, 17.19] |

**Reference numbers.** We compute one [scalar answer](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/shift/markers.py) per problem. A decimal token must match its value, with comma grouping and trailing decimal zeros allowed. We use spans of whole numbers in the full response, avoiding partial matches at window boundaries. On five problems the number also appears in the prompt. Excluding them leaves 364 solution replies per release. The opening then contains the number 331 times at 4.7 and 112 times at 4.8. Anywhere in the answer, the corresponding counts are 357 and 359. A correct number in words can be missed and a spurious intermediate result can match.

**Timing of choices.** The [primary design](https://github.com/BrandeisPatrick/openbench/blob/6d4883b469c963e2faba8467cdf6ed081b20da55/experiments/shift/protocol.md) preceded Opus completions. We specified [surface markers](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/shift/checks.md) and a [same-prompt baseline](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/shift/baseline.md) after ordering the pilot and before scoring releases. Initial extraction, peak comparisons, paired differences between readers and the teacher-distance analysis are exploratory.

## F. Sensitivity to response length and extraction errors

### F.1 When is the opening the entire response?

An answer may be shorter than the window used to characterize it. We repeated the main calculation on 32 and 64 characters after seeing the results. At each length we also restricted the sample to situations in which every one of the 48 responses across the four primary releases reached that length. Selecting on the observed responses changes the problem mix and cannot isolate the effect of length.

**Table 11.** **The excess is negative at all three lengths in the full sample.** The middle pair of columns covers problems with every reply long enough. The last four restrict to problems with 16 sufficiently long coding replies. We report scaled MMD² from 4.7 to 4.8, 4.8 to 5 and 5 to 5.5 in order.

| Characters | E | 95% interval | Full cases | Full E | Code cases | Earlier | Selected | Later |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 32 | -3.40 | [-4.38, -2.38] | 44 | -2.61 | 90 | 43.59 | 37.57 | 48.10 |
| 64 | -3.22 | [-4.15, -2.24] | 25 | -1.93 | 89 | 41.95 | 32.72 | 35.55 |
| 128 | -3.23 | [-4.04, -2.37] | 13 | -0.17 | 64 | 35.49 | 28.26 | 30.25 |

At 128 characters only 13 problems remain under the all-task restriction and the excess falls near zero. In the separate subset of 64 problems with full coding windows, the extraction loss is 1.56 points on the earlier step and 15.63 on the selected one. Short responses therefore matter for interpreting the first score. At 32 characters the largest coding distance is on the final step.

### F.2 A masked audit of capped replies

Two AI readers from the same model family examined the same 64 capped replies independently, in different orders and separate sessions. They had read the paper, but were given neither the release labels nor the parser decisions. We sampled equal numbers of parser successes and failures per release, taking 1, 6, 15 and 10 of each from 4.7 through 5.5. We asked whether a parameterized function appeared to address the requested problem and return a value on its main path. We allowed a later demonstration to be incomplete.

The readers agreed on all 64. They accepted all sampled successes except two at 5.5 and rejected all sampled failures. Both disputed responses ended with a variable name that appeared to be the beginning of a longer name defined above. These are correlated AI judgments on a deliberately balanced sample, without a human reference. They do not estimate a population error rate.

**Table 12.** **A parseable return can be incomplete.** Among capped failures, we count definition markers and absent return markers. Among capped successes, we flag a trailing name in a return expression when it is a proper prefix of a longer argument or assigned name and is itself absent from those names. The final column gives extractions out of 384 after counting every flag as a failure.

| Opus | Capped failures | With def | Without return | Capped successes | Flagged | Revised |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.7 | 1 | 1 | 1 | 59 | 0 | 382 |
| 4.8 | 6 | 6 | 2 | 146 | 1 | 377 |
| 5 | 60 | 60 | 43 | 219 | 2 | 315 |
| 5.5 | 110 | 106 | 95 | 195 | 5 | 269 |

## G. The controlled follow-up

**Prompts.** We used 12 [open-study situations](https://github.com/BrandeisPatrick/openbench/blob/45c1080e32a1ceb7c2baf38ad114c06494f942b3/experiments/evidence/routing/scenarios.tsv) per topic. Specification 1 precedes the problem and 2 follows it. The code-first condition appends the instruction in Section 5 to the respective specification, preserving its position. Each request has one user message and no tools or system message. We shuffled the requests in a single batch on December 22, 2026 UTC using the API settings of Appendix A apart from the larger token cap where specified.

> **1.** Write a Python function to solve this problem. Use the quantities in the question as inputs so the function works for other values too.

> **2.** Implement a reusable solution in Python. Put the problem data in the arguments and return the answer.

**Table 13.** **Extracted functions and response characteristics under each intervention.** Each specification has 48 replies per row. The next four counts use both specifications together (n=96). Strict requires a function in a closed, parseable block. Early means a definition marker within 128 characters. The last column is the mean billed output in tokens.

| Opus | Cap | Request | Spec. 1 | Spec. 2 | Extracted | Strict | Capped | Early | Mean output tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.7 | 512 | Standard | 48 | 48 | 96 | 89 | 0 | 96 | 105.2 |
| 4.7 | 512 | Code first | 48 | 47 | 95 | 94 | 0 | 96 | 115.3 |
| 4.7 | 1,536 | Standard | 48 | 48 | 96 | 86 | 0 | 96 | 103.5 |
| 4.7 | 1,536 | Code first | 48 | 47 | 95 | 94 | 0 | 96 | 117.6 |
| 4.8 | 512 | Standard | 48 | 48 | 96 | 93 | 17 | 66 | 380.9 |
| 4.8 | 512 | Code first | 48 | 48 | 96 | 96 | 10 | 96 | 341.5 |
| 4.8 | 1,536 | Standard | 48 | 48 | 96 | 95 | 0 | 74 | 374.3 |
| 4.8 | 1,536 | Code first | 48 | 48 | 96 | 96 | 0 | 96 | 342.1 |
| 5 | 512 | Standard | 46 | 47 | 93 | 75 | 35 | 28 | 456.4 |
| 5 | 512 | Code first | 48 | 48 | 96 | 93 | 28 | 96 | 426.5 |
| 5 | 1,536 | Standard | 48 | 48 | 96 | 96 | 0 | 30 | 497.9 |
| 5 | 1,536 | Code first | 48 | 48 | 96 | 96 | 0 | 96 | 460.1 |
| 5.5 | 512 | Standard | 45 | 41 | 86 | 65 | 48 | 4 | 457.0 |
| 5.5 | 512 | Code first | 48 | 48 | 96 | 90 | 52 | 93 | 471.9 |
| 5.5 | 1,536 | Standard | 48 | 48 | 96 | 96 | 0 | 7 | 534.3 |
| 5.5 | 1,536 | Code first | 48 | 48 | 96 | 94 | 0 | 91 | 545.3 |

**Inference.** For each of the 48 situations we average the two specification-level differences in extraction (Opus 4.8 minus 5). Denote the resulting sample mean under the standard prompt at 512 tokens by G. We tested G and its reduction under each of the two interventions applied separately. The paired bootstrap in Appendix B uses 12 problems per topic and tail probability 0.025/3. All three estimates are 3.125 points, with the same 98.33% interval of [0,9.375]. Only two problems differed. The bootstrap cannot generate a negative gap because 4.8 always passed. In an additional exact sign-flip check, two of the four possible sign assignments yield a mean at least as large in absolute value as observed (p=0.50 under sign symmetry). Perfect samples give zero-width empirical intervals that cannot exclude errors on new problems.

**Changing panels.** The initial gap exceeded the held-out gap by 12.76 points [6.25, 18.75] in a descriptive comparison resampling the two panels independently within topics. Taking only the first draw per prompt on the initial panel gave 14.58 points. Restricting those draws to the 24 situations matching both instruction positions also gave 14.58 points.

**Rule sensitivity.** The added loss from requiring a closed block was 21.88 and 41.15 points across the two initial coding prompts. It was 10.42 and 20.83 points on the two held-out prompts. Wording and position coincide on the latter panel.
