# Can Model Responses Reveal Multi-Teacher Distillation?

[Read the paper](paper.pdf) · [Text and values for every figure](generated/figures.md) · [Probe set](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/cases.tsv) · [Experiment revision](https://github.com/BrandeisPatrick/openbench/tree/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments) · [Analysis guide](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/README.md)

**Main result.** Changing the scale of a merge reversed its ranking against a distilled student at 2B, 4B and 9B. [Figure 1](generated/merge_rank.pdf) shows all three sizes. The [replication table](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/replication/results/comparisons.csv) gives the underlying comparisons and intervals. We evaluated only open checkpoints.

## Abstract

Can a model’s answers reveal whether it learned from several specialist teachers? We tested whether a distilled student resembles its teachers more closely than other models built from the same starting weights. Across three tasks, the test passed in four of eight student comparisons and flagged one of seven controls. We selected rewriting after seeing that all three students ranked first on this task. We then fixed the test for another project. On 96 new problems, the student scored 1.40 points above a model made by averaging the teachers’ weights and 1.12 points below one that added their full weight changes. The student ranked between the merges at all three sizes. Unit versus adaptive teacher weights gave an inconclusive −0.12-point gap. In published grades, adaptive and fixed nonuniform weighting aligned similarly with a reference pattern of accuracy changes. Higher rewrite similarity to a specialist could arise from merging alone.

## Reading guide

The main text occupies pages 1–11. The two-page bibliography is followed by detailed methods, results and checks.

- Sections 2 and 3 compare students and alternatives with the original specialist references. [Changing the references](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/routing/results/reference.csv) holds all target answers fixed.
- Section 4 tests the rewrite ordering on a third project under a [prospective protocol](https://github.com/BrandeisPatrick/openbench/blob/877d38de9b020a0a6ae1588cc7959816aeece9a9/experiments/replication/protocol.md).
- Section 5 asks which questions improved across training seeds. It uses a [separate reanalysis](https://github.com/BrandeisPatrick/openbench/tree/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/weighting) of numerical grades published by [Li et al.](https://arxiv.org/abs/2609.35347v1).
- Sections 6 and 7 cover final choices and discuss what the measurements can identify.

| Appendix | Pages | Topic |
|---|---:|---|
| A | 14–19 | Opening similarity, task choice and changing reference teachers |
| B through B.5 | 20–25 | Independent replication, two merges, weighting, reference transfer and the unchanged parent |
| B.6–B.9 | 26–29 | Reanalysis of public grades and the 150-question evaluation |
| C–K | 30–40 | Evidence, advice, missing information, response distributions and teacher distances |
| L | 41–42 | Successive training stages and repeated errors |
| M–O | 43–47 | Draft writing, reading and the one-token control |
| P | 48–51 | Explicit token targets and stopping behavior |
| Q–Y | 52–60 | Reporting experiments, benchmarks and sensitivity to scoring |
| Z | 61 | Detectable differences and prospective tests |

In the supplemental transfer analysis, the original percentile ranks corresponded to six comparisons. [Both the original and corrected intervals](https://github.com/BrandeisPatrick/openbench/blob/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/replication/results/transfer_correction.csv) appear in Appendix B.5. Accounting for all nine comparisons changed none of the decisions.

## Evidence

| Study | New responses | Main comparison |
|---|---:|---|
| [Replication with fixed teachers](https://github.com/BrandeisPatrick/openbench/tree/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/replication) | 172,800 | 30 configurations. Use 96 new situations and repeat 48 earlier ones with fresh draws. |
| [Evidence, uncertainty and advice](https://github.com/BrandeisPatrick/openbench/tree/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/results) | 1,085,184 | 36 configurations and 288 problems. We learn the score on 12 templates and test it on 24 others. |
| [Written calculations](https://github.com/BrandeisPatrick/openbench/tree/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/drafts/results) | 116,352 | On 96 of the test problems, change the writer and the reader of a calculation independently. |
| [Response constraint](https://github.com/BrandeisPatrick/openbench/tree/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/choices/results) | 161,280 | Repeat the same inputs for eight checkpoints with only A, B and C allowed. |
| [Task-dependent teacher agreement](https://github.com/BrandeisPatrick/openbench/tree/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/routing/results) | 34,560 | Hold the facts fixed while switching among a solution, a program and an editing task. |
| [Explicit token targets](https://github.com/BrandeisPatrick/openbench/tree/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence/budgets/results) | 4,608 | Hold the actual response limit fixed. Change a number in a length request or an unrelated identifier. |
| [Reporting pilot](https://github.com/BrandeisPatrick/openbench/tree/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/fusion/results/4b) | 2,880 | Compare ordinary answers with a three-line report. |
| [Reporting transfer and sentence order](https://github.com/BrandeisPatrick/openbench/tree/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/transfer/results) | 73,152 | Repeat the test on new problems and vary where the response instructions appear. |

We collected 1,650,816 responses across the studies in the table. We count each response once. The calculations reused 19,584 direct answers. The transfer test and the repeated-checkpoint control reuse openings from both acquisitions. Some configurations share a parent. All inference used open checkpoints. Raw generations stay private.

The published data analyses include a comparison of benchmark averages and the separate study of 1,199,576 sampled grades across training seeds and weighting rules. Neither adds new model calls.

## Build from this folder

The repository contains the source, bibliography, generated tables and vector figures. The paper builds independently of the data repository. We used Tectonic 0.17.0.

```sh
tectonic --keep-intermediates paper.tex
```

## Regenerate the exhibits

Use the clean sibling checkout [3c4fc384d](https://github.com/BrandeisPatrick/openbench/tree/3c4fc384ddd35c9b97927860acd42fb6321ff8c1). We use Python 3.12 with NumPy 2.3.5 and ReportLab 4.4.10. With those packages installed, run from this folder.

```sh
python import_results.py ../../openbench
tectonic --keep-intermediates paper.tex
```

The importer verifies each public analysis and records the OpenBench revision and source hashes. The input manifests cover [the replication](generated/replication_inputs.json), [training seeds](generated/seed_inputs.json), [the five calibration studies](generated/evidence_inputs.json), [reporting transfer](generated/transfer_inputs.json) and [the pilot](generated/inputs.json). It calculates differences before display rounding and builds the [figure guide](generated/figures.md) alongside the plots.

Verify all numerical results at the OpenBench root without a GPU or private outputs.

```sh
uv sync
uv run python -m experiments --check
```

On a prepared GPU, `python -m experiments --run` starts or resumes all six calibration panels. With no flag it previews the six plans. For fresh inference see the [30-configuration replication](https://github.com/BrandeisPatrick/openbench/tree/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/replication) and the [earlier acquisition guide](https://github.com/BrandeisPatrick/openbench/tree/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/evidence). The [public-data instructions](https://github.com/BrandeisPatrick/openbench/tree/3c4fc384ddd35c9b97927860acd42fb6321ff8c1/experiments/weighting) cover rebuilding the paired inputs from the original authors’ records.
