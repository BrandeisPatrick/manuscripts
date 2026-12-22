# Which Code Block Counts? Comparing Claude Opus 4.8 and 5

OpenBench · Working paper · December 2026 · [Typeset paper](../paper.pdf)

## Abstract

A coding assistant may put a function in one block and an example call in another. We asked how the choice of block affects comparisons between Claude Opus 4.8 and 5. We rescored existing replies to 96 problems at a 512-token limit. We applied a static function test to the first or last closed block labeled Python or left unlabeled. A passing block must parse and define a function with an argument and a return expression. Averaged over two instructions, the first rule favored 4.8 by 50.00 percentage points. The last favored 5 by 11.72. The gap shifted by 61.72 points (adjusted 98.33% interval [54.43, 69.01]). Only one instruction showed the reversal on its own. Requiring a Python label removed the pooled reversal and left a 34.64-point shift. Asking for code first narrowed the difference on 48 other problems. These exploratory results concern function extraction. We did not test program correctness.

## 1. Introduction

Suppose an evaluator takes the last code block on the assumption that the model puts its final solution there. If a function comes first and an example call comes last, the evaluator can discard exactly what the user requested. The effect on a comparison depends on how often *each* model structures replies this way.

**Figure 1.** **Matched panel, opposite positions.** We moved each instruction from before the facts to after them or vice versa. Both rules scored the same 384 replies per release (96 problems, two instructions, two draws). Positive gaps favor 4.8. The 98.33% intervals cover three comparisons declared after collection but before scoring first and last. Earlier scores that allowed any qualifying block were already known (Section 2).

Opus 4.8 minus Opus 5, in percentage points. A positive number means more successes at 4.8. A success requires an accepted function in the selected complete Python or unlabeled block. Each release has 384 responses to the same 96 problems. These replies used the opposite placement of each instruction. Each interval uses 20,000 paired whole-problem bootstrap draws with tail area 0.025/3.

| Block | Opus 4.8 | Opus 5 | Difference [98.33% interval] |
|---|---:|---:|---:|
| First | 352 | 160 | 50.00 [42.97, 57.03] |
| Last | 98 | 143 | −11.72 [−21.61, −1.82] |
| First minus last | 254 | 17 | 61.72 [54.43, 69.01] |

[Counts](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/stress_counts.csv)


[Paired intervals](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/stress_intervals.csv)


[Three decisions](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/stress_decision.json)

In Figure 1, the first block passed and the last failed in 255 replies at 4.8. At Opus 5 this happened 18 times. The reverse happened once per release. The 237 extra first-only successes in 384 replies account for the entire 61.72-point shift.

Block selection is a practical choice. The [CADGenBench baseline](https://github.com/huggingface/cadgenbench/blob/33304cf771fc5639144b1df9611e347251052cf8/src/cadgenbench/baseline/agent.py#L733-L744) takes the first tagged block. A [LiveCodeBench selector](https://github.com/LiveCodeBench/LiveCodeBench/blob/28fef95ea8c9f7a547c8329f2cd3d32b92c1fa24/lcb_runner/utils/extraction_utils.py#L3-L16) uses the final pair of delimiter lines ([Jain et al. 2024](https://arxiv.org/abs/2403.07974v2)). Their rules also differ in how they recognize blocks. We first isolate position, then examine labels, wording and the two published selectors on our own prompts.

## 2. The same reply under two reading rules

### 2.1 Selecting a block before testing its contents

We asked for reusable Python functions. Neither instruction prescribes Markdown or a block count. We accept closed fences labeled Python or unlabeled, then select the first or last eligible block *before* testing its contents. No eligible block means both rules fail. A single block gets the same score under both.

The parser reads a label immediately after the opening fence. A preceding space makes it treat the block as unlabeled. We [checked 2,835 closed fences](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/fallback_counts.csv) on 2,496 replies across the standard comparisons. Ignoring leading whitespace changed no labels.

Consider this constructed two-block reply to the reading-club problem in Appendix A.1.

> **First block** `def boxes(n, size): return n // size`

> **Last block** `print(boxes(173, 7))`

**Static acceptance.** Both blocks parse. Only the first defines a function. We require a parseable block containing a top-level function with an argument and a return expression in its own scope. Wrong answers can pass. We count at most one success per reply and never run the code (Appendix C).

### 2.2 Which replies entered the comparison?

**Table 1.** **The block audit reuses 5,568 distinct replies from three studies.** Calls include all tasks and controls. Audited replies are the union of the reader comparisons, counting overlapping uses once. Draws are per prompt and release.

| Panel | Problems | Draws per prompt | API calls | Audited replies | Design |
| --- | ---: | ---: | ---: | ---: | ---: |
| Initial | 96 | 2 | 7,488 | 1,728 | Six releases and a thinking control |
| Transfer | 48 | 1 | 1,536 | 1,536 | Two caps and two requests |
| Matched | 96 | 2 | 6,144 | 2,304 | Original wording on new problems |

**Initial and transfer panels.** We compared six releases on short quantitative problems. The audit uses 1,536 coding replies from Opus 4.7 through 5.5 and 192 thinking controls. Transfer contributes four conditions on different problems. We kept refusals, empty replies and replies stopped at the token limit.

**Matched panel.** We reused the original wording on 96 new problems, with 24 per topic. Each problem received two coding instructions in separate prompts. We assigned each instruction to appear before or after the facts. Each pair of positions occurred six times per topic. Call these the *assigned* prompts. They contributed 1,536 coding replies across four releases. We also queried each instruction on the opposite side of the facts. Figure 1 uses these *opposite* prompts at 4.8 and 5 (768 additional replies).

**What was known.** We had collected all replies before discovering the reversal on assigned prompts. On opposite prompts we already knew that accepting a function in any complete block gave 353 versus 161 successes. The first-block rule differs from those decisions on just two of 768 replies. We [specified three comparisons](https://github.com/BrandeisPatrick/openbench/blob/34190dce320cde8171fb9feaed706b1c1bf3941b/experiments/confirm/stress.md) before scoring first and last on the opposite prompts. This is an exploratory check within the same study.

## 3. Why the measured advantage changes sides

For each reading rule, the gap is the acceptance rate at 4.8 minus the rate at 5, in percentage points. We subtract the last-block gap from the first-block gap and call the result H. A positive H means that switching to the first block improves the comparison for 4.8. It need not mean that the two rules favor different releases.

**Table 2.** **Selecting the first block favored 4.8 more in all three panels.** Counts use 384 replies per release in Initial and Matched, 96 in Transfer. All three use standard requests at 512 tokens. Matched uses assigned positions. These are post hoc comparisons. The intervals for H adjust for 63 estimates. All three adjusted intervals for the last-block gap alone include zero.

| Panel | First 4.8 | First 5 | Last 4.8 | Last 5 | First gap | Last gap | Difference | Adjusted interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Initial | 356 | 175 | 105 | 142 | 47.14 | -9.64 | 56.77 | [44.79, 68.49] |
| Transfer | 93 | 75 | 46 | 58 | 18.75 | -12.50 | 31.25 | [12.50, 50.00] |
| Matched | 334 | 157 | 98 | 136 | 46.09 | -9.90 | 55.99 | [45.57, 66.41] |

**Accounting for every change of verdict.** On the assigned matched replies, the first rule accepted 237 replies from 4.8 that the last rejected. The opposite occurred once. At Opus 5 these counts were 21 and zero. Switching rules therefore changed the gap by 100 × (236-21)/384=55.99 points. Only replies with multiple eligible blocks can contribute to this difference.

**Table 3.** **The rules disagree much more often at 4.8.** Each row covers 384 replies. Multiple counts replies with at least two eligible blocks. First only and Last only count disagreements. Net is First only minus Last only.

| Position | Opus | Multiple | First | Last | First only | Last only | First minus last |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Assigned | 4.8 | 240 | 334 | 98 | 237 | 1 | 236 |
| Assigned | 5 | 26 | 157 | 136 | 21 | 0 | 21 |
| Opposite | 4.8 | 256 | 352 | 98 | 255 | 1 | 254 |
| Opposite | 5 | 21 | 160 | 143 | 18 | 1 | 17 |

**Opposite positions.** Here we predicted a positive first-block gap, a negative last-block gap and a positive H. All three adjusted intervals excluded zero in the specified direction (Figure 1). The estimate for H changed by 5.73 points relative to assigned positions (pointwise 95% interval [-1.30, 12.76]). The selectors disagreed on 256 of the 256 multi-block replies at 4.8 and on 19 of 21 at 5.

**Neighboring releases.** On the assigned matched panel, selecting the first block instead of the last gave 29, 236, 21 and 33 additional successes out of 384 at Opus 4.7, 4.8, 5 and 5.5, respectively. The effect was largest at 4.8 ([all counts](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/selection_counts.csv)).

**Uncertainty.** We bootstrap whole problems within topic, carrying all releases, rules, positions and draws together. Table 2 uses 200,000 draws and a Bonferroni adjustment across six gaps and 15 differences per panel. Figure 1 uses 20,000 draws with tail probability 0.025/3. The adjustments cover the stated comparisons within each analysis. They cannot undo selection based on earlier results. The intervals condition on the observed calls.

## 4. What do the selectors discard?

Two distinct effects contribute to Figure 1. At 4.8 many replies have a function near the start and another block at the end. At 5 many replies never supply an eligible closed block. Counting both outcomes over the original 384 replies per release separates them.

**Table 4.** **Replies with one block account for 43 of the 45 extra last-block successes at Opus 5.** Matched panel, opposite positions. The left columns partition replies by the number of eligible blocks. The right columns count accepted replies within those groups.

| Opus | None | One | Multiple | One, accepted | Multiple, first accepted | Multiple, last accepted |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.8 | 31 | 97 | 256 | 97 | 255 | 1 |
| 5 | 221 | 142 | 21 | 140 | 20 | 3 |

**One block.** At 4.8 the two rules accepted all 97 single-block replies. At 5 they accepted 140 of 142. The 43 extra successes at 5 reflect more single-block replies, despite a slightly lower acceptance rate within that group. Choosing the last block in multi-block replies adds just two to this lead. Choosing the first instead gives 4.8 an advantage of 235 on multi-block replies, more than offsetting the 43.

**No block.** Of the 252 replies without an eligible block, 250 reached the output limit and two were refusals. A reply that ends before a closing fence can still contain a complete function. We therefore count these as failures of the two closed-block rules without inferring how a longer reply would end.

### 4.1 A syntax audit of all 275 disagreements

In a [post hoc audit](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/scope.md), we examined the block that failed when the other passed. Was the rejected block invalid as Python? If it parsed, did it call a function defined in the accepted block? We compared syntax trees without executing any code.

**Table 5.** **All 163 syntax failures involved an unlabeled block.** The remaining 112 blocks parsed, including 95 with a direct call by name to a qualifying function in the accepted block. The final three columns partition disagreements.

| Opus | Disagreements | Syntax failure | Matching call | Other parseable block |
| --- | ---: | ---: | ---: | ---: |
| 4.8 | 256 | 153 | 87 | 16 |
| 5 | 19 | 10 | 8 | 1 |

All 95 matching calls came from tagged final blocks. In 93, the only top-level statements were expressions, assertions or assignments. A bare function name matched a qualifying definition in the first block. The name may have been rebound. These observations are consistent with example calls, without establishing what would run.

**How much does each category contribute?** At each release, the first block failed to parse in the one reply that passed only under the last-block rule. The signed contribution of syntax failures to H is therefore 100 × [(152-1)-(9-1)]/384=37.24 points. Matching calls contribute 100 × (87-8)/384=20.57 points and other parseable blocks contribute 3.91. These add to 61.72. Changing the eligibility rule can also change which block is selected.

The [public indicators](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/scope_flags.csv) allow readers to recompute these counts. The original responses remain private, so an outside reader cannot independently inspect the classified text.

## 5. When does the ranking reverse?

We split the opposite-position replies by instruction and then required an explicit Python label. These post hoc checks retain every reply, including those without an eligible block.

**Figure 2.** **The pooled ranking reversal disappears when a Python tag is required.** The first two columns show 4.8 minus 5 in percentage points. Circles indicate a 4.8 advantage and diamonds a 5 advantage. The third shows H, their difference. Each row includes the same 96 problems, with 384 replies per release for Both and 192 per individual instruction. Intervals are pointwise 95%.

On the matched problems with opposite positions, positive values favor 4.8. Each gap is 4.8 minus 5 in percentage points. The final column is the first-block gap minus the last-block gap. The first group allows unlabeled blocks. The next requires explicit Python labels. The pooled estimate uses 384 replies per release and individual instructions 192 each. These are post hoc, pointwise 95% intervals computed by convolution, distinct from the adjusted intervals in Figure 1.

| Eligible blocks | Instruction | First gap | Last gap | Difference |
|---|---|---:|---:|---:|
| Python or unlabeled | Both | 50.00 [44.01, 55.99] | −11.72 [−20.05, −3.39] | 61.72 [55.73, 67.71] |
| Python or unlabeled | Code 1 | 35.94 [27.60, 44.27] | −25.00 [−36.46, −13.54] | 60.94 [52.60, 68.75] |
| Python or unlabeled | Code 2 | 64.06 [56.77, 71.35] | 1.56 [−7.29, 10.94] | 62.50 [54.69, 70.31] |
| Python tag required | Both | 50.00 [44.01, 55.99] | 15.36 [6.51, 23.96] | 34.64 [28.91, 40.36] |
| Python tag required | Code 1 | 36.46 [28.13, 44.79] | −9.38 [−20.83, 2.08] | 45.83 [37.50, 54.17] |
| Python tag required | Code 2 | 63.54 [56.25, 70.83] | 40.10 [30.21, 50.00] | 23.44 [16.67, 30.73] |

[Discrete bootstrap checks](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/scope_intervals.csv)


[Individual instructions and labels](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/scope_counts.csv)

**Wording.** Code 1 asks for a reusable function with the quantities passed as arguments. Code 2 asks for a general solution using a function that takes relevant values as inputs (Appendix A). With unlabeled blocks eligible, the last-block gap was -25.00 points for Code 1 and 1.56 for Code 2. The paired difference was 26.56 [14.06, 39.06]. By contrast, H was 60.94 and 62.50 points, a difference of 1.56 [-8.85, 11.98].

**Eligibility.** The 163 syntax failures in Table 5 prompted a check restricted to explicitly tagged Python. Last-block acceptances then rose from 98 to 212 at 4.8 and from 143 to 153 at 5. The first-block gap remained 50.00 points and the last-block gap became 15.36 points. The difference remained 34.64 [28.91, 40.36].

**Skipping syntax errors.** Suppose we scan backward until a block parses, then test that block for a function. We stop even if it lacks a function. This [fallback](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/fallback.py) gave 201 successes at 4.8 and 152 at 5, a gap of 12.76 points [4.17, 21.35] favoring 4.8.

**Individual problems.** Across the two instructions, 90 of 96 problems had a positive H under the original rule. Only 36 showed both gap signs from Figure 1. The aggregate comparison does not classify an individual problem.

**Interval sensitivity.** For these discrete scores we [convolved the empirical distributions](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/scope.py) of within-topic problem totals to obtain bootstrap percentiles. Using the more stringent tail area from Table 2 gives [-25.78, 2.34] for the pooled last-block gap and [51.30, 71.61] for H. The first interval includes zero. This sensitivity calculation leaves the three declared comparisons unchanged.

## 6. How published selectors compare

We began with a rule that extracts individual functions and a stricter rule that requires a complete block. We then [specified two additional readers](https://github.com/BrandeisPatrick/openbench/blob/83ee0a74fbba79ded6d368b2a10baaa31f0783d2/experiments/confirm/readers.md) using an existing Markdown parser and a published block selector. Their disagreement led to the first-versus-last comparison.

**Figure 3.** **The observed 4.8-to-5 gap can change sign without another model call.** Circles give higher acceptance at 4.8 and diamonds at 5. Standard 512-token requests with 384, 96 and 384 replies per release in panel order. Bars use 200,000 draws for pointwise 95% intervals. Figures in Appendix B use 20,000 draws, so interval endpoints can differ slightly. Table 2 uses wider adjusted intervals. Matched uses assigned positions, separate from Figure 1. The two rows below the line change only the selected block.

Each cell gives the percentage point gap (4.8 minus 5) with a pointwise 95% interval. All three panels use standard requests at 512 tokens. Each release contributed 384, 96 and 384 coding replies, respectively. The final column uses the assigned positions. These intervals use 200,000 draws. Figures 5, 7 and 9 use the original 20,000 draws, which can change a percentile endpoint without changing the estimate. The last two rows change only the selection within an identical list of eligible complete blocks.

| Rule | Initial | Transfer | Matched, assigned |
|---|---:|---:|---:|
| Function | 15.89 [11.46, 20.57] | 3.13 [0.00, 8.33] | 15.10 [10.42, 20.05] |
| Any complete | 47.40 [40.63, 54.17] | 18.75 [9.38, 28.13] | 46.35 [38.54, 53.91] |
| CommonMark | 36.98 [30.73, 43.23] | 17.71 [9.38, 26.04] | 35.16 [28.39, 41.93] |
| Last pair | −5.21 [−12.24, 2.08] | −12.50 [−25.00, 0.00] | −9.90 [−17.97, −1.82] |
| First complete | 47.14 [40.36, 53.91] | 18.75 [9.38, 28.13] | 46.09 [38.28, 53.65] |
| Last complete | −9.64 [−17.71, −1.30] | −12.50 [−26.04, 1.04] | −9.90 [−18.49, −1.30] |

[Six rules and 15 paired differences per panel](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/selection_contrasts.csv)


[Counts by release](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/selection_counts.csv)

**Function and Any complete.** Function can isolate a qualifying definition from plain text or an unfinished block. Any complete accepts a reply if at least one eligible block passes. This stricter rule also requires any surrounding code in that block to parse. In the matched panel the 4.8-to-5 loss increased from 15.10 to 46.35 points.

**CommonMark.** The [CommonMark specification](https://spec.commonmark.org/0.31.2/#fenced-code-blocks) lets an unfinished fence extend to the end of its containing block or document. We used [markdown-it-py](https://markdown-it-py.readthedocs.io/en/latest/using.html) 4.4.0 with the CommonMark preset. We accepted any fenced block with a Python or empty label whose full contents pass. The matched gap was 35.16 points.

**Last pair.** We applied the [default extraction rule](https://github.com/LiveCodeBench/LiveCodeBench/blob/28fef95ea8c9f7a547c8329f2cd3d32b92c1fa24/lcb_runner/utils/extraction_utils.py#L3-L16) from LiveCodeBench ([Jain et al. 2024](https://arxiv.org/abs/2403.07974v2)). It takes the text between the last two lines containing three consecutive backticks. With fewer than two it returns no code. This span need not delimit a valid Python block. We used our own prompts and static function criterion. These results are not LiveCodeBench scores.

The last-pair rule accepted 80 matched replies at 4.8 and 118 at 5. Relative to Any complete, its gap moved by 56.25 points in favor of 5 (63-comparison interval [45.05, 66.67]). Restricting selection to valid, complete fences still produced the pattern in Table 2. An unmatched delimiter alone cannot explain it.

**A second published selector.** A post hoc comparison uses the [CADGenBench Python pattern](https://github.com/huggingface/cadgenbench/blob/33304cf771fc5639144b1df9611e347251052cf8/src/cadgenbench/baseline/agent.py#L53-L56), which takes the first fenced span with a lowercase Python tag. On the opposite-position replies it gave 353 versus 161 successes. Last pair gave 76 versus 120. These gaps differed by 61.46 points [55.21, 67.45] (pointwise 95%). Unlike the controlled change in Table 2, these rules also differ in how they recognize delimiters and labels. Neither benchmark's full evaluation was run.

## 7. What changes when we ask for code first?

The transfer panel lets us change the request while holding the problems fixed. Each release answered two coding prompts per problem under four conditions. We varied the limit between 512 and 1,536 tokens. We also tested adding the instruction below. We collected these replies to test function extraction before studying which block to select.

> Start with the Python code itself. Put any explanation after the complete function.

**Figure 4.** **Asking for code first reduced the number of replies with multiple blocks.** Counts are out of 96 per release on 48 problems. At right, H is the 4.8-minus-5 gap for the first eligible block minus the corresponding gap for the last block. Below, negative values mean that requesting code first reduced H. Intervals are paired and pointwise 95%.

Transfer study, 48 problems, 96 replies per release in each condition. The counts are replies with multiple eligible complete blocks. The final column subtracts the last-block gap from the first-block gap in percentage points with a pointwise 95% interval.

| Cap | Request | Multiple, 4.8 | Multiple, 5 | Difference of gaps |
|---|---|---:|---:|---:|
| 512 | Standard | 47 | 17 | 31.25 [19.79, 41.67] |
| 512 | Code first | 3 | 0 | 3.13 [0.00, 6.25] |
| 1,536 | Standard | 43 | 31 | 11.46 [−2.08, 23.96] |
| 1,536 | Code first | 4 | 1 | 3.13 [−1.04, 7.29] |

Code first minus standard at each cap, paired within problem. Negative differences mean less separation between the two release gaps.

| Cap | Change in H (pp) with 95% interval |
|---|---:|
| 512 | −28.13 [−38.54, −16.67] |
| 1,536 | −8.33 [−21.88, 7.29] |

[Reader gaps and paired prompt comparisons](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/stress_intervals.csv)


[Counts under each condition](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/stress_counts.csv)

**Changing the request.** At 512 tokens, asking for code first reduced the number of replies with multiple eligible blocks from 47 to three at 4.8 and from 17 to zero at 5. The first and last selectors then accepted 96 and 93 replies at 4.8. Both accepted 93 at 5. The gap difference fell from 31.25 to 3.125 points.

**Changing the limit.** Under the standard request, tripling the cap reduced H to 11.46 points. The first and last gaps then both favored 5 (-1.04 and -12.50 points). The total number of disagreements *rose* from 64 to 73 out of 192 replies. A smaller difference between releases need not mean the selectors agreed more often. The effect of requesting code first on H was 19.79 points less negative at the higher limit [5.21, 35.42].

**What the original test found.** The planned outcome on this panel was a function anywhere the primary parser could extract it. At 512 tokens the standard request yielded 96 successes at 4.8 and 93 at 5. The gap was also 3.125 points, but on a different measure. Only two problems accounted for the three misses. The adjusted interval [0,9.375] reached zero, missing the required positive lower bound. Both releases reached 96 of 96 in the other three conditions (Appendix B.4).

**A limit on transfer.** Under the standard 512-token request, requiring Python tags leaves only two replies with multiple eligible blocks at 4.8 and one at 5. Then H=1.04 points [-2.08, 4.17], compared with 29.17 and 32.55 points on the initial and assigned matched panels under the same label rule. The large reduction with code first concerns a reader that allows unlabeled blocks.

## 8. Implications and limits

### 8.1 What should an evaluator report?

An evaluation should state which blocks qualify, how the reader chooses among them, and what happens when a reply stops early. A useful check is to report the counts of zero, one and multiple eligible blocks separately for each release, then rescore the same replies under a second plausible rule. An evaluator can do this without new model calls.

**When does the selector matter?** If every reply contains at most one eligible block, first and last always agree. More generally, the absolute change in the release gap cannot exceed the sum of the two releases' percentages of multi-block replies. Only these replies can change score, each by at most one. In Figure 1 this bound is 100 × (256+21)/384=72.14 points. The observed change is 61.72. The bound requires neither independence nor a claim about the programs' behavior.

**Selection and closure.** On the assigned matched replies, 4.8 yielded 58 more extractable functions than 5. Requiring any complete, parseable block widened this difference by 120, to 178. Adding only the missing closing fences would recover 14 replies at 4.8 and 57 at 5. That accounts for 43 of the 120 extra net exclusions. The remaining 77 have other causes (Appendix C.4). Even a recovered function may be unfinished (Appendix C.2).

### 8.2 Relation to prior work

[Chen et al. (2024)](https://hdsr.mitpress.mit.edu/pub/y95zitmz/release/2) showed that removing surrounding text changed how two GPT-4 versions compared on programming tests. [Macedo et al. (2025)](https://arxiv.org/abs/2403.17214v2) studied format bias in code translation. [Lee and Kang (2026)](https://arxiv.org/abs/2609.06993) distinguish Markdown boundary errors from content errors. We isolate a choice that remains even with a fixed boundary parser. When several complete blocks qualify, which one reaches the test?

Black-box methods detect distribution shifts ([Gao et al. 2025](https://proceedings.iclr.cc/paper_files/paper/2025/file/d73234a13815fc1f9779dd17d89be9b4-Paper-Conference.pdf)), track language features ([Dima et al. 2025](https://arxiv.org/abs/2504.12335)), aggregate distances across prompts ([Leshin et al. 2026](https://arxiv.org/abs/2603.19022)) or monitor short outputs ([Chauvin et al. 2026](https://arxiv.org/abs/2602.11083v4)). Other work describes unexpected changes ([Kempf et al. 2026](https://arxiv.org/abs/2602.10371)) or predicts regressions in correctness ([Sheng and Lu 2026](https://arxiv.org/abs/2608.13607v1)). Our initial test of a distinctive change in response openings failed. Appendix B shows how the comparison of openings and function extraction led us to examine the reader.

### 8.3 Scope

We studied one service, short quantitative problems in English and a small set of instructions. Some problems share mathematical operations. Intervals capture variation over problems conditional on the observed replies. The main block-choice finding was exploratory. Other outcomes were already known on the opposite-position prompts. The results do not establish correctness, a general advantage for either release or a private training change. The system cards ([Anthropic, Model system cards 2026](https://www.anthropic.com/system-cards)) and open-checkpoint controls (Appendix D) cannot identify such a change.

**Conclusion.** On the same replies, changing which block reaches a syntax test substantially changed the measured gap. The ranking reversed with unlabeled blocks eligible and both instructions pooled. A comparison that omits its extraction rule leaves this source of variation hidden.

## References

- Anthropic, Adaptive thinking (2026). [Adaptive thinking](https://platform.claude.com/docs/en/build-with-claude/thinking/adaptive).
- Anthropic, Model system cards (2026). [Model system cards](https://www.anthropic.com/system-cards).
- Anthropic, Token counting (2026). [Token counting](https://platform.claude.com/docs/en/build-with-claude/token-counting).
- Chauvin et al. (2026). [Token-Efficient Change Detection in LLM APIs](https://arxiv.org/abs/2602.11083v4).
- Chen et al. (2024). [How Is ChatGPT's Behavior Changing Over Time?](https://hdsr.mitpress.mit.edu/pub/y95zitmz/release/2).
- Dima et al. (2025). [You've Changed: Detecting Modification of Black-Box Large Language Models](https://arxiv.org/abs/2504.12335).
- Gao et al. (2025). [Model Equality Testing: Which Model Is This API Serving?](https://proceedings.iclr.cc/paper_files/paper/2025/file/d73234a13815fc1f9779dd17d89be9b4-Paper-Conference.pdf).
- Gretton et al. (2012). [A Kernel Two-Sample Test](https://jmlr.org/papers/v13/gretton12a.html).
- Jain et al. (2024). [LiveCodeBench: Holistic and Contamination Free Evaluation of Large Language Models for Code](https://arxiv.org/abs/2403.07974v2).
- Jang et al. (2026). [Retrospective Distillation Attribution via Normalized Response Similarity](https://arxiv.org/abs/2609.32749).
- Kempf et al. (2026). [Simple LLM Baselines are Competitive for Model Diffing](https://arxiv.org/abs/2602.10371).
- Lambert et al. (2024). [Tülu 3: Pushing Frontiers in Open Language Model Post-Training](https://arxiv.org/abs/2411.15124v5).
- Lee and Kang (2026). [LatentMD: Benchmarking Markdown Boundary Failures in LLM-Generated Text](https://arxiv.org/abs/2609.06993).
- Leshin et al. (2026). [Behavioral Fingerprints for LLM Endpoint Stability and Identity](https://arxiv.org/abs/2603.19022).
- Li et al. (2026). [Beyond Teacher Assignment: Domain-Normalized Multi-Teacher On-Policy Distillation](https://arxiv.org/abs/2609.35347v1).
- Ma et al. (2026). [MOPD: Multi-Teacher On-Policy Distillation for Capability Integration in LLM Post-Training](https://arxiv.org/abs/2606.30406v1).
- Macedo et al. (2025). [Output Format Biases in the Evaluation of Large Language Models for Code Translation](https://arxiv.org/abs/2403.17214v2).
- Rawat et al. (2026). [Reference-Based Distillation Detection in LLMs](https://arxiv.org/abs/2607.09692).
- Sheng and Lu (2026). [No Universal Signal Predicts Sample-Level LLM Regression under Version Updates](https://arxiv.org/abs/2608.13607v1).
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

**Table 6.** **All 7,488 main-study requests returned API results.** Input and output are sums of billed tokens. Short means fewer than 128 visible characters after normalization and includes empty responses. All seven empty replies were refusals to coding prompts and remained in the analysis. No reply ending at the cap was short.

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

**Sampling.** We interleaved models and settings within each of two randomly ordered batches. The first covered four situations, one per topic. We checked completion, costs, text availability and stops before sending the other 7,104 requests. Both batches contribute to the reported estimates. The 24-problem subset includes these four, with six problems per topic and six per position pair. Appendix C.3 covers the 1,536-request transfer test and Appendix C.4 the matched replication.

**Reproduction.** The [protocol](https://github.com/BrandeisPatrick/openbench/blob/6d4883b469c963e2faba8467cdf6ed081b20da55/experiments/shift/protocol.md), [problems](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/replication/situations.tsv), [measurement code](https://github.com/BrandeisPatrick/openbench/tree/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/shift), [case scores](https://github.com/BrandeisPatrick/openbench/tree/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/shift/results) and [structural indicators](https://github.com/BrandeisPatrick/openbench/tree/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/delivery/results) are public. At `github.com/BrandeisPatrick/openbench`, revision `3c0a593f7`, run `python -m experiments --check` to reproduce the numerical analyses offline. The original replies are private, so independent readers can verify the statistics but cannot audit the text extraction. A [text edition](https://github.com/BrandeisPatrick/manuscripts/blob/main/openbench/generated/paper.md) gives the equations in words and all figure values.

### A.1 Comparing the same problem across tasks

#### A.1.1 One situation, six prompts

For the first study we wrote 96 short quantitative problems, 24 each on counting and discrete rules, rates and scales, geometry, and numerical records. For each problem we ask the model to solve it, implement a reusable function, or rewrite it without giving the answer. Each task has two specifications. The facts stay fixed. For example, the first situation reads

> A reading club has 173 books. It puts seven in each box and keeps the books left over on a desk. How many full boxes can it pack?

A solution should give 24 boxes. A program should accept the book count and box capacity. A rewrite should keep both numbers and omit the result. The two rewrite requests also differ in format. One asks for a title and a question. The other asks for two sentences with no heading. We balance whether instructions precede or follow the problem. Appendix A gives the prompts.

We sampled twice per prompt, yielding 96 × 3 × 2 × 2=1,152 replies for each release from Opus 4.5 through 5.5. In this comparison, 4.5 ran with thinking disabled and the other releases used adaptive thinking. The first step provides historical context. We added 576 requests with thinking disabled at 4.8 and 5 on 24 of the same problems. All 7,488 main-study requests used a 512-token cap and low effort.

#### A.1.2 A change that repeats across instructions

We compare up to 128 visible characters. Our similarity gives equal weight to exact prefixes of several lengths, overlapping triples of characters, and triples after replacing words and digits with symbols. The last view retains capitalization classes, spaces and punctuation. Two answers can be similar even if they give different numbers.

For one problem, let x(v,t,s) average the two response feature vectors for release v, task t and specification s. For a change from v to w, we subtract the average change across tasks,

> For a given task and specification, d is the new release’s mean vector minus the earlier release’s mean vector. Subtract the average d over the three tasks at that specification to obtain r.

We then measure whether the remaining change points in the same direction under both specifications,

> J is 50 times the mean over tasks of the inner product of r under specification 1 with r under specification 2.

If all three tasks move by the same feature vector, their contributions vanish. If only coding changes and it changes the same way under both instructions, J is positive. Opposite directions can make J negative. The factor 50 fixes the scale. We average over situations. These are similarity units. Short replies contribute their entire text, so J can also reflect brevity.

For coding alone we compare openings on identical prompts using squared maximum mean discrepancy (MMD), scaled by 50 ([Gretton et al. 2012](https://jmlr.org/papers/v13/gretton12a.html), [Gao et al. 2025](https://proceedings.iclr.cc/paper_files/paper/2025/file/d73234a13815fc1f9779dd17d89be9b4-Paper-Conference.pdf)). It compares similarity within each release with similarity across releases (Appendix A.2). It retains shifts common to all tasks.

**The prediction.** We checked sensitivity on open models (Appendix D) before the [Opus test](https://github.com/BrandeisPatrick/openbench/blob/6d4883b469c963e2faba8467cdf6ed081b20da55/experiments/shift/protocol.md). For (a,b,c,d)=(4.7,4.8,5,5.5) we define the middle step's excess as

> E is J(b,c) minus the average of J(a,b) and J(c,d).

The major version number motivated this choice. We predicted positive excess, weighting steps equally regardless of elapsed time. Appendix B.2 gives the additional tests of persistence.

### A.2 Estimators and sensitivity

**Opening representation.** Apply Unicode NFKC, trim whitespace and retain up to 128 characters. For the first two views, case-fold, replace each run of digits with a number sign, and collapse whitespace. The first view averages exact prefix matches at lengths 1, 4, 12 and 32. The second compares character-trigram counts by cosine with two boundary symbols on each end. The third applies that cosine to the original opening with words mapped to case classes, numbers to a zero and whitespace to a space or newline. Punctuation remains. The kernel k averages the three views. Two empty strings match exactly.

**Alternative distance.** For two independent draws x₁, x₂ and y₁, y₂ from the endpoints at a fixed prompt, our scaled unbiased squared MMD estimate is

> Add k(x₁,x₂) and k(y₁,y₂), subtract half the sum of all four cross-release similarities k(xᵢ,yⱼ), then multiply the result by 50.

We average over prompts. The API cannot guarantee independence. Both this estimate and J can be negative. Within one specification we use the changes on the two draws as the factors in J.

Subtracting the 4.8-to-5 coding distance from the 4.7-to-4.8 distance cancels the 4.8 repetition term. The within-release component is half the difference in coding repeatability between 4.7 and 5. The remaining component is 100 times the change in mean cross-release similarity. Each term is rounded separately.

**Table 7.** **The preselected step stays below the mean of its neighbors.** Each row recomputes the excess on all 96 situations, with a pointwise interval. Removing punctuation and case before truncation can bring later text into the window. Short replies may supply no text to the second window.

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

**Uncertainty.** Resample whole problems within each topic 20,000 times with replacement (NumPy default generator, seed 22122026). Use linear empirical quantiles with tail probability 0.025, divided by four in Table 10. Omitting topics in turn gives E from -3.70 to -2.81. Every problem has a cap somewhere in the four-release window. Contributions to E are -1.38 for solving, -0.87 for code and -0.97 for rewriting before accounting for display rounding.

**Table 8.** **The direction of the update aligns across thinking settings on 24 problems.** The last row crosses 4.8-to-5 changes under the two settings, swapping specifications and averaging in the units of J. Positive values indicate alignment.

| Opening comparison | Estimate | 95% interval |
| --- | ---: | ---: |
| 4.8 to 5, adaptive | 3.45 | [2.39, 4.68] |
| 4.8 to 5, disabled | 4.85 | [3.75, 6.09] |
| Disabled minus adaptive | 1.39 | [-0.53, 3.37] |
| Setting change within 4.8 | 2.31 | [1.38, 3.29] |
| Setting change within 5 | 1.66 | [0.87, 2.42] |
| Alignment between the two updates | 2.57 | [1.97, 3.14] |

## B. Would opening changes flag the same update?

Our original study asked whether the move to Opus 5 stood out in the first 128 characters. We measured task-specific shifts shared by two instructions across solving, coding and rewriting. This test failed (Appendices A.1 and B.2). Coding alone suggested another question. When comparing two successive updates, does the larger change in the opening coincide with the larger drop in function extraction?

**Figure 5.** **The earlier update moved coding openings more. The next reduced function extraction more.** Matched panel, assigned positions, 384 replies per release. A measures opening distance using scaled squared maximum mean discrepancy (MMD). B and C give drops in Function and Any complete (strict) at 512 tokens. The ordering test covers the first two updates. Intervals here are pointwise 95%.

Matched replication at 512 tokens, assigned positions. Each release contributed 384 coding replies. Measure A compares the first 128 normalized characters using scaled squared MMD. B and C give percentage point losses for a standalone function and a function in a complete parseable code block. Both use the full reply. The final update provides context for the two planned comparisons. Bars show pointwise 95% intervals.

| Opus update | A. Opening distance | B. Function loss | C. Strict loss |
|---|---:|---:|---:|
| 4.7 to 4.8 | 46.73 [43.32, 50.23] | 2.60 [0.26, 5.21] | 6.25 [1.30, 11.72] |
| 4.8 to 5 | 24.54 [21.83, 27.29] | 15.10 [10.68, 20.05] | 46.35 [38.54, 53.91] |
| 5 to 5.5 | 26.56 [24.21, 29.00] | 23.70 [16.67, 30.99] | 9.64 [2.86, 16.41] |

[Single-step intervals and paired comparisons](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/intervals.csv)

**A test on new problems.** We [specified](https://github.com/BrandeisPatrick/openbench/blob/efc9a0ad03b617b3e8731450a52dff72bebf3fe3/experiments/confirm/protocol.md) two necessary conditions before collecting the matched panel. Opening distance had to be larger from 4.7 to 4.8 than from 4.8 to 5 (D>0), and extraction loss larger on the second step (L>0). Both adjusted lower bounds had to exceed zero. We also tested whether strict scoring widened the gap (P>0) and predicted negative task-specific excess (E<0) after the original positive prediction failed.

**Table 9.** **The four planned contrasts on the assigned prompts.** The first three numeric columns show individual updates. D compares the first coding distance with the second. L compares the second function loss with the first. P compares strict with primary loss on the middle update. E subtracts the mean of the outer changes from the middle J. Losses are in percentage points.

| Measure | 4.7 to 4.8 | 4.8 to 5 | 5 to 5.5 | Contrast | Estimate | 98.75% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Code distance | 46.73 | 24.54 | 26.56 | D | 22.19 | [16.58, 27.67] |
| Function loss | 2.60 | 15.10 | 23.70 | L | 12.50 | [4.95, 20.05] |
| Strict loss | 6.25 | 46.35 | 9.64 | P | 31.25 | [22.40, 39.84] |
| All tasks | 10.98 | 3.52 | 3.99 | E | -3.96 | [-5.06, -2.85] |

**The scale of the discrepancy.** The cap count rose by 176 and then 76 replies. Yet the number of extractable functions fell by only 10 and then 58. Among replies with a definition marker by character 128, successes fell from 342 to 104 to 17. Successes without that marker rose from 39 to 267 to 296. These gains offset 228 of the first 238 early losses and only 29 of the next 87. These are net counts (Appendix C.4).

**Scope of the ordering.** All four bounds cleared zero in the specified direction. The first two contrasts describe averages. Only 29 of 96 problems showed both signs, with 54 ties on extraction loss. The final step had the largest observed function loss, 23.70 points. Its difference from the middle step was uncertain (middle minus last -8.59 [-18.75, 1.82]).

### B.1 Moving the instructions on the same problems

In the first study, one group of 24 problems seemed to contradict the overall pattern. With Code 1 before the facts and Code 2 after, D was -2.78 [-8.03, 2.47], versus 12.85 overall. This split changed the problems along with the placement. In the replication we added 1,536 requests so each coding instruction appeared on both sides of the same facts, in separate calls.

**Figure 6.** **All four pairs of positions show the same ordering when we average the two instructions.** Both panels plot 4.8-to-5 change minus 4.7-to-4.8 change. Left indicates the earlier change was larger. Right indicates the later one was larger. A shows -D in scaled squared MMD units. B shows L in percentage points. Diamonds show the balanced assignment in Table 9 with 98.75% intervals. Filled circles fix both positions (384 replies per release), hollow circles isolate one instruction (192). Circle intervals are pointwise 95%. All rows share problems and reuse replies.

Compare 4.8 to 5 with 4.7 to 4.8 on 96 fresh problems. Both columns subtract the earlier step from the middle step. A negative number favors a larger change on the earlier step. The first column is the negative of D. The second is L. The first five rows use 384 coding replies per release with a 512-token cap.

The assigned row uses each problem’s original pair of positions and 98.75% intervals. The next four rows place each of Code 1 and Code 2 before or after the problem on every problem. They share replies and have pointwise 95% intervals.

| Code 1 / Code 2 | A. Opening distance difference (MMD² × 50) | B. Extraction loss difference (percentage points) |
|---|---:|---:|
| Assigned mix | −22.19 [−27.67, −16.58] | 12.50 [4.95, 20.05] |
| Before / before | −20.37 [−24.73, −16.06] | 16.41 [11.20, 21.88] |
| Before / after | −13.42 [−17.54, −9.37] | 13.28 [8.07, 18.23] |
| After / before | −29.32 [−33.89, −24.54] | 11.20 [5.99, 16.67] |
| After / after | −22.37 [−26.84, −17.88] | 8.07 [1.82, 14.06] |

The four single-instruction rows below use the same replies, 192 per release in each row. These post hoc estimates use pointwise 95% intervals.

| Individual instruction | A. Opening distance difference | B. Extraction loss difference |
|---|---:|---:|
| Code 1 before | −9.00 [−15.02, −3.14] | 14.06 [8.85, 19.79] |
| Code 1 after | −26.90 [−32.96, −20.59] | 3.65 [−2.60, 9.38] |
| Code 2 before | −31.74 [−37.02, −26.32] | 18.75 [10.42, 27.08] |
| Code 2 after | −17.83 [−23.65, −11.95] | 12.50 [3.13, 21.35] |

[Breakdown by individual instruction](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/wording.csv)


[Paired intervals by placement](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/intervals.csv)


[Counts by version](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/levels.csv)

**Position pairs.** Putting Code 1 before the facts and Code 2 after gave the earlier update a 13.42-unit lead in opening distance. Exchanging positions increased it to 29.32. The planned before/after minus after/before comparison gave -15.90 [-21.55, -10.31] for D. For L it gave 2.08 points [-3.65, 7.55]. The placement comparisons are descriptive.

**One instruction at a time.** The [post hoc split](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/wording.csv) reveals opposing effects. Moving Code 1 after the facts increased D by 17.90 units. Moving Code 2 after the facts decreased it by 13.90. For Code 1 after the facts, L was only 3.65 points [-2.60, 9.38]. Pooling can hide uncertainty about an individual request.

**Shorter windows.** The earlier step's lead in coding distance was 21.98 at 32 characters and 22.47 at 64. Among the 70 problems with all 16 coding replies at least 128 characters long, D=19.86 and L=15.36 points. This [restriction](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/slices.csv) selects on the responses. Appendix C.1 examines short replies and thinking settings.

### B.2 The predicted break did not appear

#### B.2.1 How the selected update compares with its neighbors

The comparison from 4.8 to 5 scored 3.36. The preceding step scored 9.53 and the following step 3.64. The middle step fell 3.23 points below the average of its neighbors (95% interval for E [-4.04, -2.37]). The preceding step drives the difference. The ordering of the last two steps is uncertain.

**Table 10.** **None of the four comparisons supports a persistent break at Opus 5.** The first three rows subtract the named step from J(4.8,5). The last gives J(4.8,5.5)-J(5,5.5). Positive values favor the prediction. Intervals use a Bonferroni adjustment across the four comparisons on the 96 initial problems.

| Predicted property | Difference | 98.75% interval |
| --- | ---: | ---: |
| Larger than 4.7 to 4.8 | -6.17 | [-7.92, -4.37] |
| Larger than 5 to 5.5 | -0.28 | [-1.10, 0.58] |
| Larger than 4.6 to 4.7 | -1.89 | [-3.18, -0.56] |
| Persists at 5.5 | -0.01 | [-0.81, 0.83] |

We required a positive lower endpoint in every row, plus a positive excess under each specification separately, after omitting exact prefixes and after leaving out each topic in turn. The excess stayed negative in all of these checks. Omitting the six problems with at least one empty reply changed it from -3.23 to -3.22. The observed maximum is descriptive.

#### B.2.2 A different question on coding prompts

The across-task comparison subtracts any shift common to all tasks. A developer interested only in code may want to retain that shift. We therefore compared model updates on the same coding prompts, using all four replies per problem and release. Panels B and C of Figure 7 show the exploratory comparisons that motivated the replication.

**Figure 7.** **The first study flagged different updates for coding openings and extraction.** A measures changes specific to solving, coding and rewriting that recur across two instructions (J). B gives opening distance on identical coding prompts. C shows the drop in extraction at 512 tokens in percentage points (pp). Diamonds mark the preselected update. Bars give pointwise 95% intervals over 96 problems. The first step also changes thinking mode (Table 12).

Panel A shows task-centered similarity of changes across two specifications. Panel B shows a second opening distance on coding prompts alone (scaled squared MMD). Panel C gives earlier minus later extraction, in percentage points. Diamonds mark the preselected 4.8 to 5 step. Compare only within columns. The extraction check is exploratory. Each release has 96 situations and 384 code replies. The 4.5 to 4.6 step also changes thinking mode.

| Opus update | Opening change J | Coding distance | Extraction loss |
|---|---:|---:|---:|
| 4.5 → 4.6 | 4.48 [3.72, 5.26] | 18.62 [16.63, 20.67] | 0.00 [0.00, 0.00] |
| 4.6 → 4.7 | 5.25 [4.36, 6.17] | 31.18 [28.01, 34.36] | 0.52 [0.00, 1.30] |
| 4.7 → 4.8 | 9.53 [8.29, 10.80] | 39.74 [36.29, 43.25] | 1.04 [−0.52, 2.60] |
| 4.8 → 5 | 3.36 [2.82, 3.93] | 26.89 [23.91, 29.90] | 15.89 [11.20, 20.57] |
| 5 → 5.5 | 3.64 [3.08, 4.22] | 28.56 [26.01, 31.20] | 11.20 [5.21, 17.19] |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/delivery/results/transition_checks.csv)

**Could repetition explain the difference?** The coding distance was 12.85 units larger on the earlier update than on the move to 5. In a post hoc decomposition, 7.01 units [5.00, 9.04] come from changes in within-release repetition and 5.85 [1.05, 10.56] from similarity across releases. Both terms contributed (Appendices A.2 and C.1).

### B.3 How much code arrives before the limit?

In 4.7, 289 of 384 coding replies opened with a code fence. The count fell to 90 in 4.8 and two in 5. How often can we extract a function from the full response? We chose this analysis after observing the length and formatting of the coding replies. All its comparisons are exploratory.

**Defining extraction.** We look for a Python function definition that parses, takes at least one argument and contains a return statement with a value in its own scope. The primary rule can recover a definition from plain text or an unfinished block. The strict rule requires a top-level function inside a closed block that parses in full. We never execute the replies. A helper, a function with an early return or a wrong calculation can pass. A correct algorithm given only in prose fails. See Appendix C.

**Figure 8.** **A capped response often contains a function.** Each bar partitions 384 coding replies at a 512-token cap. Among capped replies, 146 of 152 at 4.8 and 219 of 279 at 5 yielded a function. The right segment combines all extraction failures, including seven refusals at 5. Columns give counts.

Each of the three disjoint categories counts replies out of 384. A capped reply may already contain a parseable function. Missing includes all replies without an extracted function, regardless of stop reason.

| Opus | Extracted, normal stop | Extracted, capped | Missing |
|---|---:|---:|---:|
| 4.5 | 384 | 0 | 0 |
| 4.6 | 384 | 0 | 0 |
| 4.7 | 323 | 59 | 2 |
| 4.8 | 232 | 146 | 6 |
| 5 | 98 | 219 | 67 |
| 5.5 | 79 | 195 | 110 |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/delivery/results/discovery_items.csv)

**Comparing all five updates.** In a post hoc check we compared every pair of steps within each panel of Figure 7, adjusting for 30 comparisons (Appendix C.2). Only 4.7 to 4.8 remained a candidate for the largest J. For coding distance, 4.6 to 4.7 also remained. For extraction loss only the last two steps remained.

The 4.7-to-4.8 coding distance exceeded the 4.8-to-5 distance by 12.85 units [5.03, 20.60]. The extraction loss was 14.84 percentage points *larger* on the second of those steps [7.55, 22.92]. Its lead over the final step was uncertain, 4.69 points [-8.85, 18.75]. These comparisons concern the pooled 128-character analysis.

**Why counting caps is misleading.** The number that hit the cap without a function rose from 6 to 60. All 60 contained a definition marker. Of those, 43 lacked even the word `return`. Seven refusals account for the other missing functions. Crediting them all as successes leaves a 14.06-point gap.

**Formatting changes the estimated size.** Requiring the function to sit inside a complete, parseable Markdown code block increases the 4.8-to-5 loss from 15.89 to 47.40 points. The strict rule rejected 20 extra replies for 4.8 and 141 for 5. Replies with no closed fence pair accounted for 119 of these 121 net exclusions. The gap grew by 31.51 points (paired 95% interval [25.52, 37.50]).

**Can partial code pass?** Yes. In a masked audit, two AI readers found two incomplete variable names that still parsed. A screen for that type of error across the four later releases flagged eight replies. Reclassifying all eight as failures changed the 4.8-to-5 loss from 15.89 to 16.15 points (Appendix C.2).

### B.4 The extraction gap shrank on held-out problems

We tested whether the 4.8-to-5 loss would recur on 48 problems previously used for open calibration but held out from Opus. We [fixed the extraction rule and three tests](https://github.com/BrandeisPatrick/openbench/blob/20a969802550807d0e11307510b942d468d42aaa/experiments/delivery/protocol.md) before collecting 1,536 replies from four releases. We required a positive loss at 512 tokens and tested whether requesting code first or tripling the cap reduced it. Each problem had two new coding prompts. We crossed two caps (512 and 1,536 tokens) with the standard request and a version adding this instruction.

> Start with the Python code itself. Put any explanation after the complete function.

**Figure 9.** **Primary extraction differed on only two of 48 problems and failed the transfer test.** A shows the held-out function gap of 3.125 points with its adjusted 98.33% interval [0,9.375]. Other intervals are pointwise 95%. Prompts and sampling changed between sets (384 versus 96 replies per release). B shows overlapping counts from zero to 96 for a marker by character 128, an extractable function and strict extraction.

A. Each gap is the 4.8 rate minus the 5 rate in percentage points at 512 tokens with the standard request. The first study has 384 replies per release, the follow-up 96. Each release answered 96 problems initially and 48 on transfer. The primary transfer test failed. Intervals are pointwise 95% except the held-out function estimate, which uses the planned 98.33% interval.

| Measure | First study | Held out |
|---|---:|---:|
| Early definition | 26.30 [19.53, 33.07] | 39.58 [31.25, 47.92] |
| Function | 15.89 [11.20, 20.57] | 3.125 [0, 9.375] |
| Strict extraction | 47.40 [40.36, 54.17] | 18.75 [10.42, 28.13] |

[First study and panel differences](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/delivery/results/comparison_panels.csv)


[Follow-up contrasts and interval adjustments](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/delivery/results/heldout_gaps.csv)

B. Within Opus 5 each cell counts occurrences per 96 replies to the same 48 problems. The first measure counts a definition marker within 128 characters. The second counts a parseable function with an argument and a return expression. The third also requires a closed, parseable block. These outcomes can overlap.

| Tokens | Request | Early definition | Function | Strict extraction |
|---:|---|---:|---:|---:|
| 512 | Standard | 28 | 93 | 75 |
| 512 | Code first | 96 | 96 | 93 |
| 1,536 | Standard | 30 | 96 | 96 |
| 1,536 | Code first | 96 | 96 | 96 |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/delivery/results/heldout_levels.csv)

**Three tests depend on two problems.** At 512 tokens under the standard request, extraction counts were 96, 96, 93 and 86 out of 96 from 4.7 through 5.5. Only two problems separated 4.8 and 5. One accounted for two misses and the other for a refusal. The adjusted interval reached zero, missing the required positive lower bound (additional sign-flip check p=0.50). In all three other conditions both releases reached 96 of 96. The same two problems therefore drove both proposed reductions. We cannot establish recovery (Appendix C.3).

**Two ways to change the output.** At Opus 5, tripling the cap raised strict extractions from 75 to 96 while early markers rose from 28 to 30. Asking for code first at 512 tokens gave 93 strict extractions and 96 early markers. These within-release counts are descriptive. With one draw per prompt we cannot repeat the two-draw opening analysis.

**Rescoring the same replies.** At 512 tokens under the standard request, strict extraction accepted 93 replies at 4.8 and 75 at 5. This secondary gap was 18.75 points [10.42, 28.13]. The post hoc widening was 15.63 points [7.29, 25.00]. The rule excluded 3 additional replies at 4.8 and 18 at 5. All 21 hit the cap. Replies without a closed fence pair accounted for 14 of the 15 net exclusions.

## C. Coding, content markers and alternate readings

**Table 11.** **A late definition is often still recoverable.** The first three columns count replies containing a definition marker by the indicated visible character. Extracted requires a parseable function taking an argument and returning a value. Strict also requires a closed code block that parses in full. All six rows contain 384 replies.

| Opus | Definition by 128 | By 256 | By 512 | All capped | Extracted | Strict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.5 | 384 | 384 | 384 | 0 | 384 | 384 |
| 4.6 | 384 | 384 | 384 | 0 | 384 | 380 |
| 4.7 | 325 | 337 | 378 | 60 | 382 | 364 |
| 4.8 | 129 | 233 | 374 | 152 | 378 | 358 |
| 5 | 28 | 126 | 363 | 279 | 317 | 176 |
| 5.5 | 30 | 148 | 322 | 305 | 274 | 158 |

**Static extraction.** The [parser](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/delivery/parse.py) uses Python's abstract syntax tree. Strict extraction requires a top-level function in a closed, parseable block with a Python label or no label. A space before the language tag makes the parser treat the block as unlabeled. The primary rule also isolates definitions by indentation, stopping at a dedent or the end of the reply. This can admit methods, helpers, unfenced code and unfinished blocks. Both rules require an argument and a return expression in the function's own scope. Each reply counts at most once. See the [eight synthetic examples](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/delivery/examples.json) and [parser tests](https://github.com/BrandeisPatrick/openbench/blob/07af27dc8ea0a305eac285a1b261ae46b84db984/tests/test_delivery.py).

**Effect of the specification.** The estimated 4.8-to-5 loss was 16.67 percentage points [10.42, 22.92] on the first instruction and 15.10 [8.85, 21.35] on the second. The strict rule added 21.88 and 41.15 points on these prompts and 10.42 and 20.83 on the two held-out prompts. Wording and position coincide on the held-out panel. Omitting each topic in turn leaves the initial primary loss between 14.24 and 18.06 points. On the 24-problem control, disabling thinking gave a 17.71-point loss [7.29, 28.13]. The control reuses the same situations and cannot provide an independent replication.

**Table 12.** **The earlier opening change also appears within programming.** The first interval applies to J. The two MMD columns use the same-prompt measure from Appendix A.2. Loss is earlier minus later function extraction in percentage points. The 4.5-to-4.6 interval collapses because extraction succeeded on every coding reply in both releases. This does not establish perfect performance on new problems.

| Releases | J | 95% interval for J | All MMD² | Code MMD² | Loss | 95% interval for loss |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.5 → 4.6 | 4.48 | [3.72, 5.26] | 28.24 | 18.62 | 0.00 | [0.00, 0.00] |
| 4.6 → 4.7 | 5.25 | [4.36, 6.17] | 35.04 | 31.18 | 0.52 | [0.00, 1.30] |
| 4.7 → 4.8 | 9.53 | [8.29, 10.80] | 37.15 | 39.74 | 1.04 | [-0.52, 2.60] |
| 4.8 → 5 | 3.36 | [2.82, 3.93] | 21.45 | 26.89 | 15.89 | [11.20, 20.57] |
| 5 → 5.5 | 3.64 | [3.08, 4.22] | 22.51 | 28.56 | 11.20 | [5.21, 17.19] |

**Reference numbers.** We compute one [scalar answer](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/shift/markers.py) per problem. A decimal token must match its value, with comma grouping and trailing decimal zeros allowed. We use spans of whole numbers in the full response, avoiding partial matches at window boundaries. On five problems the number also appears in the prompt. Excluding them leaves 364 solution replies per release. The opening then contains the number 331 times at 4.7 and 112 times at 4.8. Anywhere in the answer, the corresponding counts are 357 and 359. A correct number in words can be missed and a spurious intermediate result can match.

**Timing of choices.** The [primary design](https://github.com/BrandeisPatrick/openbench/blob/6d4883b469c963e2faba8467cdf6ed081b20da55/experiments/shift/protocol.md) preceded Opus completions. We specified [surface markers](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/shift/checks.md) and a [same-prompt baseline](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/shift/baseline.md) after ordering the pilot and before scoring releases. Initial extraction, peak comparisons, paired differences between readers and the teacher-distance analysis are exploratory.

### C.1 Where information appears and how openings repeat

**Location.** In the first study the reference number moved later in solutions from 4.7 to 4.8. The number of solutions shorter than 128 characters fell from 270 to four.

**Table 13.** **Early markers can disappear while the answer remains visible.** Counts out of 384 per task. Early means within 128 characters. We check for the reference number on solutions, which can match by accident. For rewrites we check for an initial heading and for a question mark anywhere.

| Opus | Solve, early | Solve, anywhere | Code fence first | Early definition | Rewrite heading | Question mark |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.5 | 151 | 375 | 384 | 384 | 59 | 177 |
| 4.6 | 308 | 380 | 369 | 384 | 0 | 243 |
| 4.7 | 345 | 377 | 289 | 325 | 67 | 327 |
| 4.8 | 125 | 379 | 90 | 129 | 189 | 341 |
| 5 | 124 | 384 | 2 | 28 | 119 | 293 |
| 5.5 | 220 | 384 | 1 | 30 | 110 | 365 |

**Coding without an early marker.** At Opus 5, all 28 replies with an early marker yielded a function in each of the first two studies. So did 289 of 356 and 65 of 68 replies without one. On transfer the 4.8-to-5 gap in early markers grew by 13.28 points [2.34, 24.48], while the extraction gap shrank by 12.76 [6.25, 18.75]. The marker result reverses at 256 characters (Appendix C.3). In the replication only 17 of 313 extracted functions had an early marker.

**Repeatability.** Multiply similarity between two replies to the same prompt by 100 and average over specifications and problems. Let C be the result for rewrites minus the average for solutions and code.

**Figure 10.** **Relative repeatability fell sharply at 5.** Pointwise 95% intervals cover 96 problems. The right column compares repeatability on the same task across versions.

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

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/shift/results/opus_intervals.csv)

From 4.8 to 5, C fell 14.95 points. Subtracting the mean change on adjacent steps gives -27.01 [-32.77, -21.46]. The rebound at 5.5 mainly reflects less repetition on solutions and code.

**Short answers.** Requiring all 48 replies per problem across the four later releases to reach 128 characters left only 13 problems in the first study and 23 in the replication. The three-task excess was -0.17 and -3.81, respectively. Restricting the sample changes the problem mix (Appendix C.2).

**Thinking.** On 24 original problems, extraction from 4.8 to 5 fell 17.71 points with adaptive thinking and 17.71 with thinking disabled. The difference interval [-10.42, 10.42] allows effects in either direction (Appendix A.2).

### C.2 Sensitivity to response length and extraction errors

#### C.2.1 When is the opening the entire response?

An answer may be shorter than the window used to characterize it. We repeated the main calculation on 32 and 64 characters after seeing the results. At each length we also restricted the sample to situations in which every one of the 48 responses across the four primary releases reached that length. Selecting on the observed responses changes the problem mix and cannot isolate the effect of length.

**Table 14.** **The excess is negative at all three lengths in the full sample.** The middle pair of columns covers problems with every reply long enough. The last four restrict to problems with 16 sufficiently long coding replies. We report scaled MMD² from 4.7 to 4.8, 4.8 to 5 and 5 to 5.5 in order.

| Characters | E | 95% interval | Full cases | Full E | Code cases | Earlier | Selected | Later |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 32 | -3.40 | [-4.38, -2.38] | 44 | -2.61 | 90 | 43.59 | 37.57 | 48.10 |
| 64 | -3.22 | [-4.15, -2.24] | 25 | -1.93 | 89 | 41.95 | 32.72 | 35.55 |
| 128 | -3.23 | [-4.04, -2.37] | 13 | -0.17 | 64 | 35.49 | 28.26 | 30.25 |

Only 13 problems supplied all 128 characters. On the separate 64 with full coding windows, extraction fell 1.56 points on the earlier step and 15.63 on the selected one. At 32 characters the largest coding distance came on the final step.

**Comparing updates.** In a post hoc [comparison of all five steps](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/delivery/results/step_order.csv), we used 500,000 paired bootstrap draws with the same seed and strata. We used tails of 0.025/30 for the ten pairs in each of three panels. A step remains a candidate unless an adjusted interval puts another step strictly higher. The adjustment covers these comparisons only. For the [binary distances](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/delivery/results/step_comparisons.csv) we used Appendix A.2 with similarity one for equal flags and zero otherwise. These checks leave both planned tests unchanged.

#### C.2.2 A masked audit of capped replies

Two AI readers from the same model family independently examined 64 capped replies in different orders. They knew the paper's findings. Release labels and parser decisions were hidden. We sampled equal numbers of parser successes and failures per release, taking 1, 6, 15 and 10 of each from 4.7 through 5.5. We asked whether a parameterized function appeared to address the requested problem and return a value on its main path. We allowed a later demonstration to be incomplete.

The readers agreed on all 64. They matched the parser except for two successes at 5.5 that ended in apparent partial variable names. These correlated AI judgments on a balanced sample lack a human reference and cannot estimate a population error rate.

**Table 15.** **A parseable return can be incomplete.** Among capped failures, we count definition markers and absent return markers. Among capped successes, we flag a trailing name in a return expression when it is a proper prefix of a longer argument or assigned name and is itself absent from those names. The final column gives extractions out of 384 after counting every flag as a failure.

| Opus | Capped failures | With def | Without return | Capped successes | Flagged | Revised |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.7 | 1 | 1 | 1 | 59 | 0 | 382 |
| 4.8 | 6 | 6 | 2 | 146 | 1 | 377 |
| 5 | 60 | 60 | 43 | 219 | 2 | 315 |
| 5.5 | 110 | 106 | 95 | 195 | 5 | 269 |

### C.3 The controlled follow-up

**Prompts.** We used 12 [open-study situations](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/evidence/routing/scenarios.tsv) per topic. Specification 1 precedes the problem and 2 follows it. The code-first condition appends the instruction in Section 7 to the respective specification, preserving its position. Each request has one user message and no tools or system message. We shuffled the requests in a single batch on December 22, 2026 UTC using the API settings of Appendix A apart from the larger token cap where specified.

> **1.** Write a Python function to solve this problem. Use the quantities in the question as inputs so the function works for other values too.

> **2.** Implement a reusable solution in Python. Put the problem data in the arguments and return the answer.

**Table 16.** **Extracted functions and response characteristics under each intervention.** Each specification has 48 replies per row. The next four counts use both specifications together (n=96). Strict requires a function in a closed, parseable block. Early means a definition marker within 128 characters. The last column is the mean billed output in tokens.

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

**Inference.** For each of the 48 situations we average the two specification-level differences in extraction (Opus 4.8 minus 5). Denote the resulting sample mean under the standard prompt at 512 tokens by G. We tested G and its reduction under each of the two interventions applied separately. The paired bootstrap in Appendix A.2 uses 12 problems per topic and tail probability 0.025/3. All three estimates are 3.125 points, with the same 98.33% interval of [0,9.375]. Only two problems differed. The bootstrap cannot generate a negative gap because 4.8 always passed. In an additional exact sign-flip check, two of the four possible sign assignments yield a mean at least as large in absolute value as observed (p=0.50 under sign symmetry). Perfect samples give zero-width empirical intervals that cannot exclude errors on new problems.

**Changing panels.** We resampled the panels independently within topics (seeds 22122026 and 22122028). Restricting the first panel to one draw gave a loss of 14.58 points, unchanged when also matching both positions on 24 problems. With both draws on those 24, coding distances were 23.84, 26.62 and 29.29 in release order.

**Other windows.** For a marker by character 256 the 4.8-to-5 gap fell from 27.86 to 16.67 points across panels. By character 512 it fell from 2.86 to 1.04. Both cutoffs count visible characters.

### C.4 Replication protocol and matched counts

**Acquisition.** We froze the [protocol](https://github.com/BrandeisPatrick/openbench/blob/efc9a0ad03b617b3e8731450a52dff72bebf3fe3/experiments/confirm/protocol.md), [96 problems](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/situations.tsv), request order, code and decision rules before collection. We used the four later models and six instructions in Appendix A. Each of four topics contributed 24 problems. Within topic we shuffled cases (seeds 2026122201 through 2026122204) and assigned each position pair six times. We retained both draws per prompt, including refusals and capped replies. We used low effort, adaptive thinking and a 512-token limit.

**Request counts.** The assigned positions give 96 × 4 × 3 × 2 × 2=4,608 calls. The opposite position for each coding instruction adds 1,536. We interleaved releases in four shuffled batches of 48, 24, 16 and 8 complete problems each. Of 6,144 replies, 1,926 hit the cap and 11 were refusals. We inspected only operational information during collection. The [manifest](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/inputs.json) links the requests, settings and response hashes.

**Inference.** We resample all observations for each problem together, using the strata, generator and 20,000 draws in Appendix A.2. For the four planned comparisons, each tail has probability 0.00625. Placement comparisons reuse observations. Other intervals are pointwise 95% unless indicated. For [between-study differences](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/panels.csv) we used independent streams, seeds 22122026 and 22122029, sampling within the same four topic strata in each 96-problem panel.

**Table 17.** **Extraction out of 384 coding replies per release.** The final two columns partition the functions missed by the strict rule. The first counts replies that would pass if we added only a missing closing fence. The last counts all other differences. Capped and early replies can also pass either extraction rule.

| Opus | Capped | Definition by 128 | Function | Strict | Closing fence alone | Remaining difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4.7 | 46 | 342 | 381 | 360 | 6 | 15 |
| 4.8 | 222 | 105 | 371 | 336 | 14 | 21 |
| 5 | 298 | 17 | 313 | 158 | 57 | 98 |
| 5.5 | 333 | 27 | 222 | 121 | 44 | 57 |

**Window boundary.** The frozen replication code trims whitespace again after truncation to 128 characters. The original code trims only before truncation. This affected 836 of 4,608 assigned replies. We noticed the difference during collection and kept the frozen analysis. Reapplying the original processing gives D=22.19 [16.57, 27.66] and E=-3.96 [-5.05, -2.85] using the same 98.75% intervals ([sensitivity check](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/boundary_intervals.csv)).

**How stable are the magnitudes?** Relative to the first study, D increased by 9.34 [2.92, 15.84] and L changed by -2.34 points [-10.16, 5.47]. The 5-to-5.5 function loss rose by 12.50 points [2.86, 21.88]. The contrasts use the frozen score in each study. The changes in P and E were -0.26 and -0.74. These are post hoc comparisons.

**Extraction failures.** All 628 normally ended assigned coding replies yielded functions. Of 249 misses, 240 were capped and nine were refusals at Opus 5. Capped misses numbered 3, 13, 62 and 162 from 4.7 through 5.5. Crediting all refusals leaves L=10.16 points [3.65, 16.41] ([stop counts](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/stops.csv)).

**Reproduction.** The [coding similarities](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/code_kernels.csv) and [cross-task products](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/task_products.csv) recover all 128-character opening scores. The [decomposition](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/decomposition.csv) in Appendix A.2 attributes 7.27 of the 22.19 units to within-release repetition and 14.92 to cross-release similarity. The [study guide](https://github.com/BrandeisPatrick/openbench/tree/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm) links every numerical input and the offline verification commands.

## D. Checkpoint controls beyond the pooled comparison

**Setting.** Four draws per prompt used native templates, no thinking, 64 tokens, temperature 0.6 and top-p 0.95. New uses the first 96 Opus problems and positions. Repeat and Table 19 use the same 48 other problems with separate draws.

**Switch design.** For each endpoint split draws into pairs. Compare A₂,A₁,B₁,B₂ with A₂,B₁,A₁,B₂. Both share the middle J. For parent A and student B we required positive estimates at two or more sizes and a positive pooled lower bound for the switch alone. Controls were the pooled alternating sequence and unchanged 9B weights.

**Table 18.** **The 4B comparison contributes most of the switch signal.** We pool sizes equally by problem. The student uses unit teacher weights at 80 updates. The last rows compare unit and domain-normalized weights. Intervals are pointwise.

| Switch | New 2B | New 4B | New 9B | New mean | New 95% interval | Repeat mean | Repeat 95% interval |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Parent to student | 0.25 | 0.72 | 0.08 | 0.35 | [0.16, 0.53] | 0.78 | [0.45, 1.15] |
| Mean to Sum | 0.51 | 2.47 | -0.02 | 0.99 | [0.69, 1.30] | 1.51 | [1.05, 1.98] |
| Mean to student | 0.17 | 0.07 | -0.02 | 0.07 | [-0.08, 0.23] | 0.11 | [-0.11, 0.33] |
| Sum to student | 0.64 | 2.11 | 0.07 | 0.94 | [0.62, 1.26] | 1.23 | [0.79, 1.67] |
| Weights at 80 | 0.35 | -0.12 | -0.08 | 0.05 | [-0.10, 0.21] | 0.29 | [0.05, 0.54] |
| Weights at 160 | 0.10 | -0.12 | 0.00 | -0.01 | [-0.12, 0.10] | -0.02 | [-0.21, 0.16] |

[Li et al. (2026)](https://arxiv.org/abs/2609.35347v1) report aggregate benchmark gains from normalizing feedback by domain. Here, the pooled opening change is small on New. The merges use parent θ₀ plus α ∑ᵢ Δᵢ for three specialist updates. Mean uses α=1/3, Sum uses α=1 (FP32 sum, BF16 weights). No matched mixed-RL model was available.

**Table 19.** **Several training changes register a switch.** Student denotes multi-teacher on-policy distillation. Mixed reinforcement learning (RL) spans domains. SFT denotes supervised fine-tuning and DPO direct preference optimization. All intervals are pointwise.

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

**Provenance.** The [earlier checkpoints](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/evidence/pins.json) and [replication models](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/replication/pins.json) come from documented releases ([Wu et al. 2026](https://arxiv.org/abs/2608.27409v2), [Ma et al. 2026](https://arxiv.org/abs/2606.30406v1), [Li et al. 2026](https://arxiv.org/abs/2609.35347v1), [Lambert et al. 2024](https://arxiv.org/abs/2411.15124v5), [Team Olmo 2025](https://arxiv.org/abs/2512.13961v2)). Comparisons share parents and teachers.

**Size sensitivity.** For parent to student on New the 95% intervals were [-0.05, 0.55] at 2B, [0.32, 1.15] at 4B and [-0.19, 0.38] at 9B.

On Repeat the merge advantage reverses without 2B, to -0.65 [-1.15, -0.19]. Two [2B alternating controls](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/shift/results/open_windows.csv) have positive lower bounds, reweighting at 80 on New (0.29 [0.02, 0.55]) and parent to student on Repeat (0.38 [0.03, 0.74]). Both are unpooled.

### D.1 Why a teacher comparison can reverse

Attribution methods can use an earlier checkpoint as a reference ([Rawat et al. 2026](https://arxiv.org/abs/2607.09692)) or compare recurring syntactic patterns and allow abstention ([Jang et al. 2026](https://arxiv.org/abs/2609.32749)). We did not evaluate either detector. [Zhou and Li (2026)](https://arxiv.org/abs/2612.17722v1) also report that problem-level patterns can transfer through either merging or distillation.

Our earlier open study asked whether the correct specialist was relatively favored for each task. For example, on rewriting, the score W is 100 times the similarity to the instruction teacher minus 100 times the average similarity to the other two. A model can gain by resembling the other teachers less. We first averaged the analogous score across all three tasks.

**Two failed predictions.** Our [first rule](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/evidence/routing/protocol.md) required success on all eight student comparisons and no control flags. We observed four successes and one flag in seven controls. Against mixed RL, the student's score difference was -1.00 at Qwen3 4B and +3.16 at 8B. After seeing the results we selected rewriting for a [new test](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/replication/protocol.md) with the Qwen3.5 checkpoints of [Li et al. (2026)](https://arxiv.org/abs/2609.35347v1). We predicted the student would beat its parent and both merges. The prediction failed. The student beat Mean by 1.40 points and lost to Sum by 1.12. No mixed-RL endpoint was available in this replication.

**Why the ranking depends on the score.** The underlying text is the same across Table 20. We compare the 80-update unit-weight student with Sum on New, using all four prompt forms and four draws. The adjusted score subtracts the preference for the instruction teacher on the other two tasks from its preference on rewriting. The absolute score ignores the other teachers. The final rows use a post hoc distance measure.

**Table 20.** **Three measures rank the same two models differently.** Positive differences favor the student for each similarity score. The repetition term reverses the subtraction to show its contribution to distance advantage. All quantities use a factor of 100. Pointwise 95% intervals resample 96 situations jointly across sizes.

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

**Other checks.** At 4B and 9B, Sum's relative scores of 5.08 and 4.00 even exceeded the instruction teacher's own split-draw scores of 3.89 and 3.29, respectively. A separate [short-choice test](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/evidence/results/levels.csv) gave 93.5% invalid replies for 8B mixed RL and 59.0% for the student. That comparison largely reflects the response format. None of these scores enters the Opus comparison.

### D.2 Comparing updates on a common scale

The largest observed function loss shifted from the middle step to the last on transfer. The two losses cannot be reliably ordered on either panel.

**Table 21.** **The measured ranking depends on the panel and the extraction rule.** Loss is earlier minus later in percentage points, using 384 replies per release initially and 96 on transfer. Early counts a definition marker by character 128. Strict requires a closed, parseable block. The last two columns compare drops using paired pointwise 95% intervals. Estimates are rounded to two decimals.

| Panel | Measure | 4.7 to 4.8 | 4.8 to 5 | 5 to 5.5 | Middle minus earlier [95% CI] | Middle minus later [95% CI] |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First | Early | 51.04 | 26.30 | -0.52 | -24.74 [-37.76, -11.72] | 26.82 [17.71, 35.68] |
| First | Function | 1.04 | 15.89 | 11.20 | 14.84 [9.90, 19.79] | 4.69 [-3.91, 13.28] |
| First | Strict | 1.56 | 47.40 | 4.69 | 45.83 [37.24, 54.17] | 42.71 [30.21, 54.95] |
| Held out | Early | 31.25 | 39.58 | 25.00 | 8.33 [-5.21, 21.88] | 14.58 [-2.08, 31.25] |
| Held out | Function | 0.00 | 3.13 | 7.29 | 3.13 [0.00, 8.33] | -4.17 [-14.58, 8.33] |
| Held out | Strict | -4.17 | 18.75 | 10.42 | 22.92 [13.54, 33.33] | 8.33 [-9.38, 27.08] |

**Same distance, different outcomes.** We applied squared MMD with an equality kernel to the four initial rules in Figure 3, the early definition marker and cap status. Under independent draws this estimates 100 times the average squared probability change per prompt. Across Initial and Matched (assigned), six outcomes and three step pairs we used [36 adjusted intervals](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/reader_order.csv) (200,000 draws, tails 0.025/36). On matched prompts, middle minus last was -11.72 [-24.22, 0.26] for Function, 22.40 [7.03, 38.28] for Any complete and 9.38 [0.26, 19.01] for Last pair. This analysis is exploratory.

#### D.2.1 What open checkpoints tell us

We tested E on Qwen3.5 checkpoints before querying Opus ([Li et al. 2026](https://arxiv.org/abs/2609.35347v1)). We compared parents with students after 80 updates and varied the weights of the same three specialists in a merge.

**Figure 11.** **Changing merge strength scored above the parent-to-student switch in the pooled comparison.** Selected comparisons on 96 problems pool 2B, 4B and 9B (Table 18). Hollow circles are controls, including unchanged 9B on 48 problems. The paired advantage of the merge switch was 0.64 [0.30, 0.99] and fell to 0.08 [-0.20, 0.36] without 4B. Intervals are pointwise 95%.

Equal means across sizes on 96 situations, except the final unchanged 9B comparison on 48 situations. Hollow circles mark the two controls.

| Comparison | Excess |
|---|---:|
| Parent to student | 0.35 [0.16, 0.53] |
| Mean to Sum (merge) | 0.99 [0.69, 1.30] |
| Mean to student | 0.07 [−0.08, 0.23] |
| Teacher reweighting | 0.05 [−0.10, 0.21] |
| Alternating checkpoints | 0.07 [−0.09, 0.23] |
| Unchanged 9B | −0.32 [−0.70, 0.02] |

[Numerical source](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/shift/results/open_windows.csv)

Only the pooled parent-to-student switch and 4B alone had positive lower bounds for that comparison. Neither displayed control did. This cannot establish a false-alarm rate or identify training (Appendix D).
