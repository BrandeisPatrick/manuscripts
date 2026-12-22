# Which Code Block Counts? Comparing Claude Opus 4.8 and 5

[Read the paper](paper.pdf) · [Reflowable text](generated/paper.md) · [Figures and numerical values](generated/figures.md) · [OpenBench study and data](https://github.com/BrandeisPatrick/openbench/tree/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm)

**Working paper, December 2026.** We applied the same static function test to the first or last closed block labeled Python or left unlabeled. On 96 problems with two coding instructions, the first rule favored Opus 4.8 by 50.00 percentage points. The last favored Opus 5 by 11.72. The difference between those gaps was **61.72 points** (adjusted 98.33% interval 54.43 to 69.01).

Only one instruction showed the reversal on its own. Requiring explicit Python labels removed the pooled reversal and left a 34.64-point difference. Scanning backward to the last block that parsed also favored 4.8, by 12.76 points. We measure which functions a parser can recover. We did not run generated code or identify a training change.

## Reading guide

| Pages | Evidence |
|---|---|
| 1–3 | The paired comparison, [study chronology](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/stress.md) and how to reconstruct both gaps |
| 4–5 | [What the two readers discarded](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/scope_counts.csv), the two prompt wordings and the role of unlabeled blocks |
| 6–7 | Published block selectors, CommonMark, and the [earlier code-first intervention](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results/stress_intervals.csv) |
| 8–9 | Practical implications, limits and references |
| 10–12 | Appendix A gives prompts, settings and estimators |
| 13–17 | Appendix B gives the [matched opening study](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/protocol.md), the initial six-release comparison and the failed transfer test |
| 18–22 | Appendix C gives the parser, earlier checks and detailed counts |
| 23–25 | Appendix D gives open-checkpoint controls and attribution limits |

## How the evidence was collected

Three studies produced 15,168 Opus API replies. The block audit reuses 5,568 distinct replies. All had been collected before we compared first and last. The [two additional readers](https://github.com/BrandeisPatrick/openbench/blob/83ee0a74fbba79ded6d368b2a10baaa31f0783d2/experiments/confirm/readers.md) prompted a [post hoc comparison](https://github.com/BrandeisPatrick/openbench/blob/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/selection.md) that changed only which eligible block is selected. We specified [three tests](https://github.com/BrandeisPatrick/openbench/blob/34190dce320cde8171fb9feaed706b1c1bf3941b/experiments/confirm/stress.md) before scoring first and last on the opposite instruction positions. Those replies share the original problems, and other measurements were already known. This is an exploratory check within the same study.

The [public indicators](https://github.com/BrandeisPatrick/openbench/tree/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm/results) support recalculation of the statistics. The source replies remain private, limiting independent review of extraction. The [original positive opening prediction](https://github.com/BrandeisPatrick/openbench/blob/6d4883b469c963e2faba8467cdf6ed081b20da55/experiments/shift/protocol.md) and [function extraction transfer test](https://github.com/BrandeisPatrick/openbench/blob/20a969802550807d0e11307510b942d468d42aaa/experiments/delivery/protocol.md) both failed. The later [matched comparison](https://github.com/BrandeisPatrick/openbench/blob/efc9a0ad03b617b3e8731450a52dff72bebf3fe3/experiments/confirm/protocol.md) on 96 fresh problems reproduced a larger coding-opening change at 4.7 to 4.8 and a larger function loss at 4.8 to 5.

## Build

The PDF builds from the checked-in source and exhibits with Tectonic 0.17.0. From this directory, run

```sh
tectonic --keep-intermediates paper.tex
```

To regenerate the exhibits and text edition, use the clean OpenBench checkout at [3c0a593f7](https://github.com/BrandeisPatrick/openbench/tree/3c0a593f7b65849259b8a034b45dea58163583d9). We used Python 3.12, NumPy 2.3.5 and ReportLab 4.4.10.

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python import_results.py ../../openbench
tectonic --keep-intermediates paper.tex
```

The importer checks the analyses offline and records the [revision and input hashes](generated/inputs.json). In the OpenBench repository, `uv run python -m experiments --check` verifies all the public numerical analyses. Neither command places an inference order.

## Earlier versions

The [earlier calibration paper](https://github.com/BrandeisPatrick/manuscripts/blob/26c0c97983e97b4f8aca3bec8fd10cfef1525bb4/openbench/paper.pdf) and [its buildable sources](https://github.com/BrandeisPatrick/manuscripts/tree/26c0c97983e97b4f8aca3bec8fd10cfef1525bb4/openbench) preserve the full open-model exploration, including the unsuccessful tests and the reanalysis of published grades. The [first release comparison](https://github.com/BrandeisPatrick/manuscripts/blob/9936fb8fb75a65ef6d093e36429142655f565881/openbench/paper.pdf) records the analysis before the placement check. The [pre-replication manuscript](https://github.com/BrandeisPatrick/manuscripts/blob/e588fd5704d9fc9fcdb7ab2716885ba104b15bd4/openbench/paper.pdf) preserves the earlier studies before the 6,144 additional requests.
