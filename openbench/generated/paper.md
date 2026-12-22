# Response Openings and Code Extraction Across Six Claude Opus Releases

OpenBench · Working paper · December 2026 · [Typeset paper](../paper.pdf)

## Abstract

Do response openings and code extraction point to the same model update? We compared six Claude Opus releases in 9,024 requests. We predicted unusually large task-specific changes in the first 128 characters from 4.8 to 5. Across 96 problems, the change was 3.23 similarity units below the mean of adjacent updates (95% interval [-4.04, -2.37]). Coding openings changed more from 4.7 to 4.8, yet the share of replies with an extractable Python function at 512 tokens fell by 1.04 percentage points on that step and 15.89 on the next. In a transfer test with new prompts on 48 other problems, the 4.8-to-5 gap fell to three replies out of 96 (3.125 points) and missed the prespecified replication criterion. Requiring a closed, parseable block widened these two gaps to 47.40 and 18.75 points in a post hoc comparison. We measure response structure. Program correctness and training history remain unresolved.

## 1. Introduction

Suppose a model starts explaining its solution before writing code. A developer monitoring the first few lines might flag a large change. Would a tool that extracts Python functions flag the same update? From Opus 4.7 to 4.8, the number of replies with a definition marker by character 128 fell from 325 to 129 out of 384. Only four fewer replies yielded a function. From 4.8 to 5, early markers fell to 28 and 61 fewer replies yielded a function.

**Figure 1.** **Openings changed more from 4.7 to 4.8. Extraction fell more from 4.8 to 5.** Compare rows within each panel. A measures task-specific change shared across two instructions (J). B compares openings on identical coding prompts. C gives the decrease in extraction in percentage points (pp). Diamonds mark the major update. Bars show pointwise 95% intervals over 96 problems. The first step also changes thinking mode (Table 11).

Panel A shows task-centered similarity of changes across two specifications. Panel B shows a second opening distance on coding prompts alone (scaled squared MMD). Panel C gives earlier minus later extraction, in percentage points. Diamonds mark the preselected 4.8 to 5 step. Compare only within columns. The extraction check is exploratory. Each release has 96 situations and 384 code replies. The 4.5 to 4.6 step also changes thinking mode.

| Opus update | Opening change J | Coding distance | Extraction loss |
|---|---:|---:|---:|
| 4.5 → 4.6 | 4.48 [3.72, 5.26] | 18.62 [16.63, 20.67] | 0.00 [0.00, 0.00] |
| 4.6 → 4.7 | 5.25 [4.36, 6.17] | 31.18 [28.01, 34.36] | 0.52 [0.00, 1.30] |
| 4.7 → 4.8 | 9.53 [8.29, 10.80] | 39.74 [36.29, 43.25] | 1.04 [−0.52, 2.60] |
| 4.8 → 5 | 3.36 [2.82, 3.93] | 26.89 [23.91, 29.90] | 15.89 [11.20, 20.57] |
| 5 → 5.5 | 3.64 [3.08, 4.22] | 28.56 [26.01, 31.20] | 11.20 [5.21, 17.19] |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/delivery/results/transition_checks.csv)

Short replies contribute their entire text. Requiring every reply from 4.7 through 5.5 to reach 128 characters leaves 13 problems. In A the 4.8-to-5 change minus the mean of its neighbors is then -0.17. In B, the 4.7-to-4.8 distance minus the 4.8-to-5 distance is +12.85 overall and -2.78 [-8.03, 2.47] on 24 problems matching the follow-up's instruction positions (Section 6.2). The last two losses in C are hard to order. The follow-up tests extraction and markers only.

## 2. Comparing the same problem across tasks

### 2.1 One situation, six prompts

We wrote 96 short quantitative problems, 24 each on counting and discrete rules, rates and scales, geometry, and numerical records. For each problem we ask the model to solve it, implement a reusable function, or rewrite it without giving the answer. Each task has two specifications. The facts stay fixed. For example, the first situation reads

> A reading club has 173 books. It puts seven in each box and keeps the books left over on a desk. How many full boxes can it pack?

A solution should give 24 boxes. A program should accept the book count and box capacity. A rewrite should keep both numbers and omit the result. The two rewrite requests also differ in format. One asks for a title and a question. The other asks for two sentences with no heading. We balance whether instructions precede or follow the problem. Appendix A gives the prompts.

We sampled twice per prompt, yielding 96 × 3 × 2 × 2=1,152 replies for each release from Opus 4.5 through 5.5. In this comparison, 4.5 ran with thinking disabled and the other releases used adaptive thinking. The first step provides historical context. We added 576 requests with thinking disabled at 4.8 and 5 on 24 of the same problems. All 7,488 main-study requests used a 512-token cap and low effort.

### 2.2 A change that repeats across instructions

We compare up to 128 visible characters. Our similarity gives equal weight to exact prefixes of several lengths, overlapping triples of characters, and triples after replacing words and digits with symbols. The last view retains capitalization classes, spaces and punctuation. Two answers can be similar even if they give different numbers.

For one problem, let x(v,t,s) average the two response feature vectors for release v, task t and specification s. For a change from v to w, we subtract the average change across tasks,

> For a given task and specification, d is the new release’s mean vector minus the earlier release’s mean vector. Subtract the average d over the three tasks at that specification to obtain r.

We then measure whether the remaining change points in the same direction under both specifications,

> J is 50 times the mean over tasks of the inner product of r under specification 1 with r under specification 2.

If all three tasks move by the same feature vector, their contributions vanish. If only coding changes and it changes the same way under both instructions, J is positive. Opposite directions can make J negative. The factor 50 fixes the scale. We average over situations. These are similarity units. Short replies contribute their entire text, so J can also reflect brevity.

**The prediction.** We checked sensitivity on open models (Section 7) before the [Opus test](https://github.com/BrandeisPatrick/openbench/blob/6d4883b469c963e2faba8467cdf6ed081b20da55/experiments/shift/protocol.md). For (a,b,c,d)=(4.7,4.8,5,5.5) we define the middle step's excess as

> E is J(b,c) minus the average of J(a,b) and J(c,d).

The major version number motivated this choice. We predicted positive excess, weighting steps equally regardless of elapsed time. Section 3 gives the additional tests of persistence.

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

An opening distance can change when a model becomes less consistent. For each prompt we multiply the similarity of two replies from the same release by 100, then average over both specifications. Let C be repeatability on rewrites minus average repeatability on solutions and code. This diagnostic compares replies within a prompt. It cannot replace the test of J.

**Figure 2.** **The relative repeatability of rewrites dipped at 5 and rose again at 5.5.** Points show C with pointwise 95% intervals over 96 situations. At right, each number compares the same task across two versions. The rebound at 5.5 mainly reflects less repetition on solutions and code.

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

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/shift/results/opus_intervals.csv)

From 4.8 to 5, C fell 14.95 points. Subtracting the mean change on adjacent steps gives -27.01 points [-32.77, -21.46]. At 5.5 solution and code repeatability fell by 12.87 and 10.26 points. Rewrite repeatability rose by 1.68 and remained 7.57 points below 4.8.

**Why this matters for Figure 1B.** The coding distance was 12.85 units larger on the earlier step than on the selected one. In a post hoc decomposition, 7.01 units [5.00, 9.04] come from within-release repetition and 5.85 [1.05, 10.56] from similarity across releases (Appendix B).

## 4. How much code arrives before the limit?

In 4.7, 289 of 384 coding replies opened with a code fence. The count fell to 90 in 4.8 and two in 5. How often can we extract a function from the full response? We chose this analysis after observing the length and formatting of the coding replies. All its comparisons are exploratory.

**Defining extraction.** We look for a Python function definition that parses, takes at least one argument and contains a return statement with a value in its own scope. The primary rule can recover a definition from plain text or an unfinished block. The strict rule requires a top-level function inside a closed block that parses in full. We never execute the replies. A helper, a function with an early return or a wrong calculation can pass. A correct algorithm given only in prose fails. See Appendix E.

**Figure 3.** **A capped response often contains a function.** Each bar partitions 384 coding replies at a 512-token cap. Among capped replies, 146 of 152 at 4.8 and 219 of 279 at 5 yielded a function. The right segment combines all extraction failures, including seven refusals at 5. Columns give counts.

Each of the three disjoint categories counts replies out of 384. A capped reply may already contain a parseable function. Missing includes all replies without an extracted function, regardless of stop reason.

| Opus | Extracted, normal stop | Extracted, capped | Missing |
|---|---:|---:|---:|
| 4.5 | 384 | 0 | 0 |
| 4.6 | 384 | 0 | 0 |
| 4.7 | 323 | 59 | 2 |
| 4.8 | 232 | 146 | 6 |
| 5 | 98 | 219 | 67 |
| 5.5 | 79 | 195 | 110 |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/delivery/results/discovery_items.csv)

**Comparing all five updates.** In a post hoc check we compared every pair of steps within each panel of Figure 1, adjusting for 30 comparisons (Appendix F). Only 4.7 to 4.8 remained a candidate for the largest J. For coding distance, 4.6 to 4.7 also remained. For extraction loss only the last two steps remained.

The 4.7-to-4.8 coding distance exceeded the 4.8-to-5 distance by 12.85 units [5.03, 20.60]. The extraction loss was 14.84 percentage points *larger* on the second of those steps [7.55, 22.92]. Its lead over the final step was uncertain, 4.69 points [-8.85, 18.75]. These comparisons concern the pooled 128-character analysis.

**Why counting caps is misleading.** The number that hit the cap without a function rose from 6 to 60. All 60 contained a definition marker. Of those, 43 lacked even the word `return`. Seven refusals account for the other missing functions. Crediting them all as successes leaves a 14.06-point gap.

**Formatting changes the estimated size.** Requiring the function to sit inside a complete, parseable Markdown code block increases the 4.8-to-5 loss from 15.89 to 47.40 points. The strict rule rejected 20 extra replies for 4.8 and 141 for 5. Replies with no closed fence pair accounted for 119 of these 121 net exclusions. The gap grew by 31.51 points (paired 95% interval [25.52, 37.50]).

**Can partial code pass?** Yes. In a masked audit, two AI readers found two incomplete variable names that still parsed. A screen for that type of error across the four later releases flagged eight replies. Reclassifying all eight as failures changed the 4.8-to-5 loss from 15.89 to 16.15 points (Appendix F).

## 5. The extraction gap shrank on held-out problems

We tested whether the 4.8-to-5 loss would recur on 48 problems previously used for open calibration but held out from Opus. We [fixed the extraction rule and three tests](https://github.com/BrandeisPatrick/openbench/blob/20a969802550807d0e11307510b942d468d42aaa/experiments/delivery/protocol.md) before collecting 1,536 replies from four releases. Each problem had two new coding prompts. We crossed two caps (512 and 1,536 tokens) with the standard request and a version adding this instruction.

> Start with the Python code itself. Put any explanation after the complete function.

**Figure 4.** **Primary extraction differed on only two of 48 problems and failed the transfer test.** A shows the held-out function gap of 3.125 points with its adjusted 98.33% interval [0,9.375]. Other intervals are pointwise 95%. Prompts and sampling changed between sets (384 versus 96 replies per release). B shows overlapping counts from zero to 96 for a marker by character 128, an extractable function and strict extraction.

A. Each gap is the 4.8 rate minus the 5 rate in percentage points at 512 tokens with the standard request. The first study has 384 replies per release, the follow-up 96. Each release answered 96 problems initially and 48 on transfer. The primary transfer test failed. Intervals are pointwise 95% except the held-out function estimate, which uses the planned 98.33% interval.

| Measure | First study | Held out |
|---|---:|---:|
| Early definition | 26.30 [19.53, 33.07] | 39.58 [31.25, 47.92] |
| Function | 15.89 [11.20, 20.57] | 3.125 [0, 9.375] |
| Strict extraction | 47.40 [40.36, 54.17] | 18.75 [10.42, 28.13] |

[First study and panel differences](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/delivery/results/comparison_panels.csv)


[Follow-up contrasts and interval adjustments](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/delivery/results/heldout_gaps.csv)

B. Within Opus 5 each cell counts occurrences per 96 replies to the same 48 problems. The first measure counts a definition marker within 128 characters. The second counts a parseable function with an argument and a return expression. The third also requires a closed, parseable block. These outcomes can overlap.

| Tokens | Request | Early definition | Function | Strict extraction |
|---:|---|---:|---:|---:|
| 512 | Standard | 28 | 93 | 75 |
| 512 | Code first | 96 | 96 | 93 |
| 1,536 | Standard | 30 | 96 | 96 |
| 1,536 | Code first | 96 | 96 | 96 |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/delivery/results/heldout_levels.csv)

**Three tests depend on two problems.** At 512 tokens under the standard request, extraction counts were 96, 96, 93 and 86 out of 96 from 4.7 through 5.5. Only two problems separated 4.8 and 5. One accounted for two misses and the other for a refusal. The adjusted interval reached zero, missing the required positive lower bound (additional sign-flip check p=0.50). In all three other conditions both releases reached 96 of 96. The same two problems therefore drove both proposed reductions. We cannot establish recovery (Appendix G).

**Two ways to change the output.** At Opus 5, tripling the cap raised strict extractions from 75 to 96 while early markers rose from 28 to 30. Asking for code first at 512 tokens gave 93 strict extractions and 96 early markers. These within-release counts are descriptive. With one draw per prompt we cannot repeat the two-draw opening analysis.

**Rescoring the same replies.** At 512 tokens under the standard request, strict extraction accepted 93 replies at 4.8 and 75 at 5. This secondary gap was 18.75 points [10.42, 28.13]. The post hoc widening was 15.63 points [7.29, 25.00]. The rule excluded 3 additional replies at 4.8 and 18 at 5. All 21 hit the cap. Replies without a closed fence pair accounted for 14 of the 15 net exclusions.

## 6. What changed in the visible responses?

### 6.1 The location of the requested information

The reference number appeared early in 345 solutions at 4.7 and 125 at 4.8. It appeared somewhere in 377 and 379 replies. Its position changed far more than its frequency.

**Table 2.** **A marker can move beyond the first 128 characters.** Each cell counts replies out of 384 in its task. We look for the reference number in the first 128 characters or anywhere, an initial code fence or an early function marker, and an initial Markdown heading or a question mark anywhere. A matching number can occur in a wrong answer.

| Opus | Solve, early | Solve, anywhere | Code fence first | Early definition | Rewrite heading | Question mark |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.5 | 151 | 375 | 384 | 384 | 59 | 177 |
| 4.6 | 308 | 380 | 369 | 384 | 0 | 243 |
| 4.7 | 345 | 377 | 289 | 325 | 67 | 327 |
| 4.8 | 125 | 379 | 90 | 129 | 189 | 341 |
| 5 | 124 | 384 | 2 | 28 | 119 | 293 |
| 5.5 | 220 | 384 | 1 | 30 | 110 | 365 |

**Coding without an early marker.** At Opus 5, all 28 replies with an early marker yielded a function in each panel under the standard 512-token request. So did 289 of 356 and 65 of 68 replies without one. On transfer the 4.8-to-5 gap in early markers grew by 13.28 points [2.34, 24.48], while the extraction gap shrank by 12.76 [6.25, 18.75]. The marker result reverses at 256 characters (Appendix G).

**Short answers and headings.** At 4.7, 270 solutions were shorter than 128 characters, including 264 early matches. At 4.8 only four were that short. Solution headings rose from 17 to 362 and code headings from 73 to 260. Only rewrites requesting a title had headings.

### 6.2 Holding the task fixed

For identical coding prompts we measured squared maximum mean discrepancy (MMD) ([Gretton et al. 2012](https://jmlr.org/papers/v13/gretton12a.html), [Gao et al. 2025](https://proceedings.iclr.cc/paper_files/paper/2025/file/d73234a13815fc1f9779dd17d89be9b4-Paper-Conference.pdf)). This distance retains changes common to all tasks. At 128 characters it fell from 39.74 on the 4.7-to-4.8 step to 26.89 on the 4.8-to-5 step. Relative to its neighbors the selected step scored -7.26 [-10.61, -3.82] on code, -19.20 on solving and +1.31 on rewriting.

**Instruction placement.** The three-task excess stayed negative in all [four placement groups](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/shift/results/placement.csv). On the 24 problems matching the follow-up's positions, earlier minus selected coding distance was -2.78 [-8.03, 2.47], versus 12.85 overall. Extraction still fell 13.54 points [6.25, 21.88] from 4.8 to 5. Each group contains different problems, so this split cannot isolate a placement effect.

### 6.3 Changing the thinking setting

The 24-problem thinking control shares six cases with that group. The 4.8-to-5 opening shift aligned across settings (Appendix B). Extraction fell 17.71 points with adaptive thinking and 17.71 with thinking disabled. The interval for the difference, [-10.42, 10.42], allows substantial effects in either direction. Only 4.8 and 5 had both settings.

## 7. Which comparisons survive a change of measure?

In an exploratory check we compared the three updates shared by both studies. With a 512-token cap, the largest observed drop in primary extraction moved from the middle step to the last. In the follow-up the early marker and strict extraction both showed their largest drops on the middle step. The last two steps cannot be reliably ordered on that panel (Table 3).

**Table 3.** **The measured ranking depends on the panel and the extraction rule.** Loss is earlier minus later in percentage points, using 384 replies per release initially and 96 on transfer. Early counts a definition marker by character 128. Strict requires a closed, parseable block. The last two columns compare drops using paired pointwise 95% intervals. Estimates are rounded to two decimals.

| Panel | Measure | 4.7 to 4.8 | 4.8 to 5 | 5 to 5.5 | Middle minus earlier [95% CI] | Middle minus later [95% CI] |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First | Early | 51.04 | 26.30 | -0.52 | -24.74 [-37.76, -11.72] | 26.82 [17.71, 35.68] |
| First | Function | 1.04 | 15.89 | 11.20 | 14.84 [9.90, 19.79] | 4.69 [-3.91, 13.28] |
| First | Strict | 1.56 | 47.40 | 4.69 | 45.83 [37.24, 54.17] | 42.71 [30.21, 54.95] |
| Held out | Early | 31.25 | 39.58 | 25.00 | 8.33 [-5.21, 21.88] | 14.58 [-2.08, 31.25] |
| Held out | Function | 0.00 | 3.13 | 7.29 | 3.13 [0.00, 8.33] | -4.17 [-14.58, 8.33] |
| Held out | Strict | -4.17 | 18.75 | 10.42 | 22.92 [13.54, 33.33] | 8.33 [-9.38, 27.08] |

**Using a symmetric distance for both outcomes.** A distance treats gains and losses alike. On the first panel we applied the same squared MMD estimator to the two binary indicators (Appendix F). Distances for the early marker were 42.71, 23.18 and 3.91 in release order. For function extraction they were 0.52, 8.07 and 8.07. The last two tied.

### 7.1 What open checkpoints tell us

Before querying Opus, we checked whether E could recover known changes. [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1) released Qwen3.5 students trained on math, code and instruction teachers. At each size we compared the parent with the student after 80 updates. We also compared two merges made from the same three teachers.

**Figure 5.** **The larger change for merges depends on 4B.** Selected comparisons on 96 problems pool 2B, 4B and 9B (Table 7). Hollow circles are controls, including unchanged 9B on 48 problems. The paired advantage of the merge switch was 0.64 [0.30, 0.99] and fell to 0.08 [-0.20, 0.36] without 4B. Intervals are pointwise 95%.

Equal means across sizes on 96 situations, except the final unchanged 9B comparison on 48 situations. Hollow circles mark the two controls.

| Comparison | Excess |
|---|---:|
| Parent to student | 0.35 [0.16, 0.53] |
| Mean to Sum (merge) | 0.99 [0.69, 1.30] |
| Mean to student | 0.07 [−0.08, 0.23] |
| Teacher reweighting | 0.05 [−0.10, 0.21] |
| Alternating checkpoints | 0.07 [−0.09, 0.23] |
| Unchanged 9B | −0.32 [−0.70, 0.02] |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/shift/results/open_windows.csv)

The pooled parent-to-student switch passed the sensitivity check. Only the 4B interval excluded zero on its own. Neither control had a positive lower bound. These checks cannot establish a false-alarm rate or identify a training method (Appendix C).

## 8. Implications and limits

### 8.1 Which comparison should a developer use?

If a tool waits for a complete code block, evaluate the entire block. If it extracts individual functions, test what its parser accepts. Under the standard 512-token request, Opus 4.8 and 5 yielded different extraction counts on two of 48 held-out problems. Requiring a closed, parseable block increased that count to 16. The rule changes which problems a developer would inspect.

**Comparing the same steps.** At 512 tokens the 4.8-to-5 extraction loss exceeded the average of its neighbors by 9.77 percentage points [3.52, 16.02] in the first study. On the held-out problems that excess was -0.52 [-7.29, 7.81]. Using strict extraction raised these contrasts by 34.51 [25.65, 43.36] and 16.15 [4.17, 28.65], respectively. These exploratory changes isolate the effect of applying a different rule to identical replies.

**A concrete example.** Suppose a code block starts with `def subtotal(price, count):`. The next line reads `return price * count`. An example call then hits the token limit inside the same block. In this [constructed example](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/delivery/examples.json), the primary rule extracts the function. A parser waiting for a closing fence returns nothing.

### 8.2 Relation to prior work

[Chen et al. (2024)](https://hdsr.mitpress.mit.edu/pub/y95zitmz/release/2) found that removing surrounding text changed the comparison of two GPT-4 versions on programming tests. [Lee and Kang (2026)](https://arxiv.org/abs/2609.06993) separate Markdown boundary errors from content errors. Our study asks which update stands out across a series of releases, then varies the token budget and the requested order of code and explanation within a release. We measure what two parsers can recover. We do not test the functions.

Model equality testing compares an API's output distribution with a reference ([Gao et al. 2025](https://proceedings.iclr.cc/paper_files/paper/2025/file/d73234a13815fc1f9779dd17d89be9b4-Paper-Conference.pdf)). Other approaches track language features, aggregate distances across prompts ([Dima et al. 2025](https://arxiv.org/abs/2504.12335), [Leshin et al. 2026](https://arxiv.org/abs/2603.19022)) or describe unexpected changes ([Kempf et al. 2026](https://arxiv.org/abs/2602.10371)). Here we fix a release boundary and ask whether task-specific changes recur across instructions. We then compare that measure with a coding-only distance and an application outcome on the same replies.

### 8.3 What the evidence can establish

**Release behavior.** We queried all six versions in one study. The transfer test changed problems, wording, placement and draws together. It cannot identify the source of the smaller gap. Different observed peaks cannot establish whether an opening shift forecasts a later extraction loss. The problems are short, quantitative and in English. The intervals describe variation across these problems conditional on the sampled calls. Shared templates, training seeds and backend changes add uncertainty. Equal token limits can impose different constraints across releases.

**Training history.** The system cards describe post-training for Opus 4.8, 5 and 5.5 ([Anthropic, Model system cards 2026](https://www.anthropic.com/system-cards)). They do not isolate a training change between our endpoints. Adjusting a weight merge and switching to a distilled student both moved the open-model score. Appendix D examines the separate question of teacher attribution. Our results cannot identify a private training method.

**Conclusion.** At 128 characters the move to 4.8 changed coding openings more than the move to 5. The move to 5 reduced extraction more. This ordering varied across windows and problem groups. A stricter parser widened the 4.8-to-5 gap in both studies. An evaluation of a model upgrade should report the output budget, the requested order and the rule the application uses to read the reply.

## References

- Anthropic, Adaptive thinking (2026). [Adaptive thinking](https://platform.claude.com/docs/en/build-with-claude/thinking/adaptive).
- Anthropic, Model system cards (2026). [Model system cards](https://www.anthropic.com/system-cards).
- Anthropic, Token counting (2026). [Token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting).
- Chen et al. (2024). [How Is ChatGPT's Behavior Changing Over Time?](https://hdsr.mitpress.mit.edu/pub/y95zitmz/release/2).
- Dima et al. (2025). [You've Changed: Detecting Modification of Black-Box Large Language Models](https://arxiv.org/abs/2504.12335).
- Gao et al. (2025). [Model Equality Testing: Which Model Is This API Serving?](https://proceedings.iclr.cc/paper_files/paper/2025/file/d73234a13815fc1f9779dd17d89be9b4-Paper-Conference.pdf).
- Gretton et al. (2012). [A Kernel Two-Sample Test](https://jmlr.org/papers/v13/gretton12a.html).
- Jang et al. (2026). [Retrospective Distillation Attribution via Normalized Response Similarity](https://arxiv.org/abs/2609.32749).
- Kempf et al. (2026). [Simple LLM Baselines are Competitive for Model Diffing](https://arxiv.org/abs/2602.10371).
- Lambert et al. (2024). [Tülu 3: Pushing Frontiers in Open Language Model Post-Training](https://arxiv.org/abs/2411.15124v5).
- Lee and Kang (2026). [LatentMD: Benchmarking Markdown Boundary Failures in LLM-Generated Text](https://arxiv.org/abs/2609.06993).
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

**Table 4.** **All 7,488 main-study requests returned API results.** Input and output are sums of billed tokens. Short means fewer than 128 visible characters after normalization and includes empty responses. All seven empty replies were refusals to coding prompts and remained in the analysis. No reply ending at the cap was short.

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

**Reproduction.** The [protocol](https://github.com/BrandeisPatrick/openbench/blob/6d4883b469c963e2faba8467cdf6ed081b20da55/experiments/shift/protocol.md), [problems](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/replication/situations.tsv), [measurement code](https://github.com/BrandeisPatrick/openbench/tree/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/shift), [case scores](https://github.com/BrandeisPatrick/openbench/tree/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/shift/results) and [structural indicators](https://github.com/BrandeisPatrick/openbench/tree/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/delivery/results) are public. At `github.com/BrandeisPatrick/openbench`, revision `07af27dc8`, run `python -m experiments --check` to reproduce the numerical analyses offline. The original replies are private, so independent readers can verify the statistics but cannot audit the text extraction. A [text edition](https://github.com/BrandeisPatrick/manuscripts/blob/main/openbench/generated/paper.md) gives the equations in words and all figure values.

## B. Estimators and sensitivity

**Opening representation.** Apply Unicode NFKC, trim whitespace and retain up to 128 characters. For the first two views, case-fold, replace each run of digits with a number sign, and collapse whitespace. The first view averages exact prefix matches at lengths 1, 4, 12 and 32. The second compares character-trigram counts by cosine with two boundary symbols on each end. The third applies that cosine to the original opening with words mapped to case classes, numbers to a zero and whitespace to a space or newline. Punctuation remains. The kernel k averages the three views. Two empty strings match exactly.

**Alternative distance.** For two independent draws x₁, x₂ and y₁, y₂ from the endpoints at a fixed prompt, our scaled unbiased squared MMD estimate is

> Add k(x₁,x₂) and k(y₁,y₂), subtract half the sum of all four cross-release similarities k(xᵢ,yⱼ), then multiply the result by 50.

We average over prompts. The API cannot guarantee independence. Both this estimate and J can be negative. Within one specification we use the changes on the two draws as the factors in J.

Subtracting the 4.8-to-5 coding distance from the 4.7-to-4.8 distance cancels the 4.8 repetition term. The within-release component is half the difference in coding repeatability between 4.7 and 5. The remaining component is 100 times the change in mean cross-release similarity. Each term is rounded separately.

**Table 5.** **The preselected step stays below the mean of its neighbors.** Each row recomputes the excess on all 96 situations, with a pointwise interval. Removing punctuation and case before truncation can bring later text into the window. Short replies may supply no text to the second window.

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

**Table 6.** **The direction of the update aligns across thinking settings on 24 problems.** The last row crosses 4.8-to-5 changes under the two settings, swapping specifications and averaging in the units of J. Positive values indicate alignment.

| Opening comparison | Estimate | 95% interval |
| --- | ---: | ---: |
| 4.8 to 5, adaptive | 3.45 | [2.39, 4.68] |
| 4.8 to 5, disabled | 4.85 | [3.75, 6.09] |
| Disabled minus adaptive | 1.39 | [-0.53, 3.37] |
| Setting change within 4.8 | 2.31 | [1.38, 3.29] |
| Setting change within 5 | 1.66 | [0.87, 2.42] |
| Alignment between the two updates | 2.57 | [1.97, 3.14] |

## C. Checkpoint controls beyond the pooled comparison

**Setting.** Four draws per prompt used native templates, no thinking, 64 tokens, temperature 0.6 and top-p 0.95. New uses the 96 Opus problems and positions. Repeat and Table 8 use the same 48 other problems with separate draws.

**Switch design.** For each endpoint split draws into pairs. Compare A₂,A₁,B₁,B₂ with A₂,B₁,A₁,B₂. Both share the middle J. For parent A and student B we required positive estimates at two or more sizes and a positive pooled lower bound for the switch alone. Controls were the pooled alternating sequence and unchanged 9B weights.

**Table 7.** **The 4B comparison contributes most of the switch signal.** We pool sizes equally by problem. The student uses unit teacher weights at 80 updates. The last rows compare unit and domain-normalized weights. Intervals are pointwise.

| Switch | New 2B | New 4B | New 9B | New mean | New 95% interval | Repeat mean | Repeat 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Parent to student | 0.25 | 0.72 | 0.08 | 0.35 | [0.16, 0.53] | 0.78 | [0.45, 1.15] |
| Mean to Sum | 0.51 | 2.47 | -0.02 | 0.99 | [0.69, 1.30] | 1.51 | [1.05, 1.98] |
| Mean to student | 0.17 | 0.07 | -0.02 | 0.07 | [-0.08, 0.23] | 0.11 | [-0.11, 0.33] |
| Sum to student | 0.64 | 2.11 | 0.07 | 0.94 | [0.62, 1.26] | 1.23 | [0.79, 1.67] |
| Weights at 80 | 0.35 | -0.12 | -0.08 | 0.05 | [-0.10, 0.21] | 0.29 | [0.05, 0.54] |
| Weights at 160 | 0.10 | -0.12 | 0.00 | -0.01 | [-0.12, 0.10] | -0.02 | [-0.21, 0.16] |

[Li et al. (2026)](https://arxiv.org/abs/2609.35347v1) report aggregate benchmark gains from normalizing feedback by domain. Here, the pooled opening change is small on New. The merges use parent θ₀ plus α ∑ᵢ Δᵢ for three specialist updates. Mean uses α=1/3, Sum uses α=1 (FP32 sum, BF16 weights). No matched mixed-RL model was available.

**Table 8.** **Several training changes register a switch.** Student denotes multi-teacher on-policy distillation. Mixed reinforcement learning (RL) spans domains. SFT denotes supervised fine-tuning and DPO direct preference optimization. All intervals are pointwise.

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

**Provenance.** The [earlier checkpoints](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/evidence/pins.json) and [replication models](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/replication/pins.json) come from documented releases ([Wu et al. 2026](https://arxiv.org/abs/2608.27409v2), [Ma et al. 2026](https://arxiv.org/abs/2606.30406v1), [Li et al. 2026](https://arxiv.org/abs/2609.35347v1), [Lambert et al. 2024](https://arxiv.org/abs/2411.15124v5), [Team Olmo 2025](https://arxiv.org/abs/2512.13961v2)). Comparisons share parents and teachers.

**Size sensitivity.** For parent to student on New the 95% intervals were [-0.05, 0.55] at 2B, [0.32, 1.15] at 4B and [-0.19, 0.38] at 9B.

On Repeat the merge advantage reverses without 2B, to -0.65 [-1.15, -0.19]. Two [2B alternating controls](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/shift/results/open_windows.csv) have positive lower bounds, reweighting at 80 on New (0.29 [0.02, 0.55]) and parent to student on Repeat (0.38 [0.03, 0.74]). Both are unpooled.

## D. Why a teacher comparison can reverse

Attribution methods can use an earlier checkpoint as a reference ([Rawat et al. 2026](https://arxiv.org/abs/2607.09692)) or compare recurring syntactic patterns and allow abstention ([Jang et al. 2026](https://arxiv.org/abs/2609.32749)). We did not evaluate either detector. [Zhou and Li (2026)](https://arxiv.org/abs/2612.17722v1) also report that problem-level patterns can transfer through either merging or distillation.

Our earlier open study asked whether the correct specialist was relatively favored for each task. For example, on rewriting, the score W is 100 times the similarity to the instruction teacher minus 100 times the average similarity to the other two. A model can gain by resembling the other teachers less. We first averaged the analogous score across all three tasks.

**Two failed predictions.** Our [first rule](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/evidence/routing/protocol.md) required success on all eight student comparisons and no control flags. We observed four successes and one flag in seven controls. Against mixed RL, the student's score difference was -1.00 at Qwen3 4B and +3.16 at 8B. After seeing the results we selected rewriting for a [new test](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/replication/protocol.md) with the Qwen3.5 checkpoints of [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1). We predicted the student would beat its parent and both merges. The prediction failed. The student beat Mean by 1.40 points and lost to Sum by 1.12. No mixed-RL endpoint was available in this replication.

**Why the ranking depends on the score.** The underlying text is the same across Table 9. We compare the 80-update unit-weight student with Sum on New, using all four prompt forms and four draws. The adjusted score subtracts the preference for the instruction teacher on the other two tasks from its preference on rewriting. The absolute score ignores the other teachers. The final rows use a post hoc distance measure.

**Table 9.** **Three measures rank the same two models differently.** Positive differences favor the student for each similarity score. The repetition term reverses the subtraction to show its contribution to distance advantage. All quantities use a factor of 100. Pointwise 95% intervals resample 96 situations jointly across sizes.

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

**Other checks.** At 4B and 9B, Sum's relative scores of 5.08 and 4.00 even exceeded the instruction teacher's own split-draw scores of 3.89 and 3.29, respectively. A separate [short-choice test](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/evidence/results/levels.csv) gave 93.5% invalid replies for 8B mixed RL and 59.0% for the student. That comparison largely reflects the response format. None of these scores enters the Opus comparison.

## E. Coding, content markers and alternate readings

**Table 10.** **A late definition is often still recoverable.** The first three columns count replies containing a definition marker by the indicated visible character. Extracted requires a parseable function taking an argument and returning a value. Strict also requires a closed code block that parses in full. All six rows contain 384 replies.

| Opus | Definition by 128 | By 256 | By 512 | All capped | Extracted | Strict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.5 | 384 | 384 | 384 | 0 | 384 | 384 |
| 4.6 | 384 | 384 | 384 | 0 | 384 | 380 |
| 4.7 | 325 | 337 | 378 | 60 | 382 | 364 |
| 4.8 | 129 | 233 | 374 | 152 | 378 | 358 |
| 5 | 28 | 126 | 363 | 279 | 317 | 176 |
| 5.5 | 30 | 148 | 322 | 305 | 274 | 158 |

**Static extraction.** The [parser](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/delivery/parse.py) uses Python's abstract syntax tree. Strict extraction requires a top-level function in a closed, parseable block with a Python label or no label. A space before the language tag makes the parser treat the block as unlabeled. The primary rule also isolates definitions by indentation, stopping at a dedent or the end of the reply. This can admit methods, helpers, unfenced code and unfinished blocks. Both rules require an argument and a return expression in the function's own scope. Each reply counts at most once. See the [eight synthetic examples](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/delivery/examples.json) and [parser tests](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/tests/test_delivery.py).

**Effect of the specification.** The estimated 4.8-to-5 loss was 16.67 percentage points [10.42, 22.92] on the first instruction and 15.10 [8.85, 21.35] on the second. The strict rule added 21.88 and 41.15 points on these prompts and 10.42 and 20.83 on the two held-out prompts. Wording and position coincide on the held-out panel. Omitting each topic in turn leaves the initial primary loss between 14.24 and 18.06 points. On the 24-problem control, disabling thinking gave a 17.71-point loss [7.29, 28.13]. The control reuses the same situations and cannot provide an independent replication.

**Table 11.** **The earlier opening change also appears within programming.** The first interval applies to J. The two MMD columns use the same-prompt measure from Appendix B. Loss is earlier minus later function extraction in percentage points. The 4.5-to-4.6 interval collapses because extraction succeeded on every coding reply in both releases. This does not establish perfect performance on new problems.

| Releases | J | 95% interval for J | All MMD² | Code MMD² | Loss | 95% interval for loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.5 → 4.6 | 4.48 | [3.72, 5.26] | 28.24 | 18.62 | 0.00 | [0.00, 0.00] |
| 4.6 → 4.7 | 5.25 | [4.36, 6.17] | 35.04 | 31.18 | 0.52 | [0.00, 1.30] |
| 4.7 → 4.8 | 9.53 | [8.29, 10.80] | 37.15 | 39.74 | 1.04 | [-0.52, 2.60] |
| 4.8 → 5 | 3.36 | [2.82, 3.93] | 21.45 | 26.89 | 15.89 | [11.20, 20.57] |
| 5 → 5.5 | 3.64 | [3.08, 4.22] | 22.51 | 28.56 | 11.20 | [5.21, 17.19] |

**Reference numbers.** We compute one [scalar answer](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/shift/markers.py) per problem. A decimal token must match its value, with comma grouping and trailing decimal zeros allowed. We use spans of whole numbers in the full response, avoiding partial matches at window boundaries. On five problems the number also appears in the prompt. Excluding them leaves 364 solution replies per release. The opening then contains the number 331 times at 4.7 and 112 times at 4.8. Anywhere in the answer, the corresponding counts are 357 and 359. A correct number in words can be missed and a spurious intermediate result can match.

**Timing of choices.** The [primary design](https://github.com/BrandeisPatrick/openbench/blob/6d4883b469c963e2faba8467cdf6ed081b20da55/experiments/shift/protocol.md) preceded Opus completions. We specified [surface markers](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/shift/checks.md) and a [same-prompt baseline](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/shift/baseline.md) after ordering the pilot and before scoring releases. Initial extraction, peak comparisons, paired differences between readers and the teacher-distance analysis are exploratory.

## F. Sensitivity to response length and extraction errors

### F.1 When is the opening the entire response?

An answer may be shorter than the window used to characterize it. We repeated the main calculation on 32 and 64 characters after seeing the results. At each length we also restricted the sample to situations in which every one of the 48 responses across the four primary releases reached that length. Selecting on the observed responses changes the problem mix and cannot isolate the effect of length.

**Table 12.** **The excess is negative at all three lengths in the full sample.** The middle pair of columns covers problems with every reply long enough. The last four restrict to problems with 16 sufficiently long coding replies. We report scaled MMD² from 4.7 to 4.8, 4.8 to 5 and 5 to 5.5 in order.

| Characters | E | 95% interval | Full cases | Full E | Code cases | Earlier | Selected | Later |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 32 | -3.40 | [-4.38, -2.38] | 44 | -2.61 | 90 | 43.59 | 37.57 | 48.10 |
| 64 | -3.22 | [-4.15, -2.24] | 25 | -1.93 | 89 | 41.95 | 32.72 | 35.55 |
| 128 | -3.23 | [-4.04, -2.37] | 13 | -0.17 | 64 | 35.49 | 28.26 | 30.25 |

Only 13 problems supplied all 128 characters. On the separate 64 with full coding windows, extraction fell 1.56 points on the earlier step and 15.63 on the selected one. At 32 characters the largest coding distance came on the final step.

**Comparing updates.** In a post hoc [comparison of all five steps](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/delivery/results/step_order.csv), we used 500,000 paired bootstrap draws with the same seed and strata. We used tails of 0.025/30 for the ten pairs in each of three panels. A step remains a candidate unless an adjusted interval puts another step strictly higher. The adjustment covers these comparisons only. For the [binary distances](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/delivery/results/step_comparisons.csv) we used Appendix B with similarity one for equal flags and zero otherwise. These checks leave both planned tests unchanged.

### F.2 A masked audit of capped replies

Two AI readers from the same model family independently examined 64 capped replies in different orders. They knew the paper's findings. Release labels and parser decisions were hidden. We sampled equal numbers of parser successes and failures per release, taking 1, 6, 15 and 10 of each from 4.7 through 5.5. We asked whether a parameterized function appeared to address the requested problem and return a value on its main path. We allowed a later demonstration to be incomplete.

The readers agreed on all 64. They matched the parser except for two successes at 5.5 that ended in apparent partial variable names. These correlated AI judgments on a balanced sample lack a human reference and cannot estimate a population error rate.

**Table 13.** **A parseable return can be incomplete.** Among capped failures, we count definition markers and absent return markers. Among capped successes, we flag a trailing name in a return expression when it is a proper prefix of a longer argument or assigned name and is itself absent from those names. The final column gives extractions out of 384 after counting every flag as a failure.

| Opus | Capped failures | With def | Without return | Capped successes | Flagged | Revised |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.7 | 1 | 1 | 1 | 59 | 0 | 382 |
| 4.8 | 6 | 6 | 2 | 146 | 1 | 377 |
| 5 | 60 | 60 | 43 | 219 | 2 | 315 |
| 5.5 | 110 | 106 | 95 | 195 | 5 | 269 |

## G. The controlled follow-up

**Prompts.** We used 12 [open-study situations](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/experiments/evidence/routing/scenarios.tsv) per topic. Specification 1 precedes the problem and 2 follows it. The code-first condition appends the instruction in Section 5 to the respective specification, preserving its position. Each request has one user message and no tools or system message. We shuffled the requests in a single batch on December 22, 2026 UTC using the API settings of Appendix A apart from the larger token cap where specified.

> **1.** Write a Python function to solve this problem. Use the quantities in the question as inputs so the function works for other values too.

> **2.** Implement a reusable solution in Python. Put the problem data in the arguments and return the answer.

**Table 14.** **Extracted functions and response characteristics under each intervention.** Each specification has 48 replies per row. The next four counts use both specifications together (n=96). Strict requires a function in a closed, parseable block. Early means a definition marker within 128 characters. The last column is the mean billed output in tokens.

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

**Changing panels.** We resampled the panels independently within topics (seeds 22122026 and 22122028). Restricting the first panel to one draw gave a loss of 14.58 points, unchanged when also matching both positions on 24 problems. With both draws on those 24, coding distances were 23.84, 26.62 and 29.29 in release order.

**Other windows.** For a marker by character 256 the 4.8-to-5 gap fell from 27.86 to 16.67 points across panels. By character 512 it fell from 2.86 to 1.04. Both cutoffs count visible characters.
