# Can Instruction Following Identify Multi-Teacher Distillation?

[Read the paper](paper.pdf) · [Experiment revision](https://github.com/BrandeisPatrick/openbench/tree/e25e366e5b85c034d801a96e3d31d07958d05b8f/experiments) · [Transfer results](https://github.com/BrandeisPatrick/openbench/tree/e25e366e5b85c034d801a96e3d31d07958d05b8f/experiments/transfer/results) · [Pilot results](https://github.com/BrandeisPatrick/openbench/tree/e25e366e5b85c034d801a96e3d31d07958d05b8f/experiments/fusion/results/4b)

A three-line report reduced numerical accuracy more after distillation than after mixed reinforcement learning in a 4B pilot. The gap repeated on the same 24 questions. On 150 new questions, only one of three pairs met the prespecified criteria. Requiring the correct label on the final line reduced that pair's gap from 20.3 to 0.1 percentage points. The 9B starting checkpoint passed a test its distilled descendant failed.

The paper covers 76,032 responses. The [pilot](https://github.com/BrandeisPatrick/openbench/tree/e25e366e5b85c034d801a96e3d31d07958d05b8f/experiments/fusion) contributed 2,880. The [transfer study](https://github.com/BrandeisPatrick/openbench/blob/e25e366e5b85c034d801a96e3d31d07958d05b8f/experiments/transfer/protocol.md) added 61,200 on new problems and 1,152 on the original problems. An [exploratory order experiment](https://github.com/BrandeisPatrick/openbench/blob/e25e366e5b85c034d801a96e3d31d07958d05b8f/experiments/transfer/placement.md) added 10,800. Each response contributes once to these totals, even when scored several ways. The separate comparison of published benchmarks uses their reported scores. No Claude Opus responses were collected.

## Build the paper

From this directory, run `tectonic --keep-intermediates paper.tex`. The LaTeX sources, references, compiled bibliography, tables and vector figures are included. The checked version used Tectonic 0.17.0. Building requires no experiment checkout or inference credentials.

## Reproduce the exhibits

Use Python 3.12 or later, ReportLab 4.4.10 and a clean sibling OpenBench checkout at [e25e366e5b](https://github.com/BrandeisPatrick/openbench/tree/e25e366e5b85c034d801a96e3d31d07958d05b8f). From this directory run

```sh
python import_results.py ../../openbench
tectonic --keep-intermediates paper.tex
```

The importer runs all four public verification commands before completing the exhibits. [Pilot inputs](generated/inputs.json) and [transfer inputs](generated/transfer_inputs.json) record the revision and SHA-256 digests. [figures.py](figures.py) and [transfer_figures.py](transfer_figures.py) draw the figures. The [pilot loss plot](generated/pilot.pdf) and [numerical version of Figure 2](generated/stability.tex) are supplemental. Uncertainty estimates use 5,000 resamples of whole questions with seed 9102. Differences are calculated before rounding.

The [experiment guide](https://github.com/BrandeisPatrick/openbench/blob/e25e366e5b85c034d801a96e3d31d07958d05b8f/experiments/transfer/README.md) describes the model pins, prompts and scoring rules. On a prepared GPU, `python -m experiments.transfer --run` at the OpenBench root runs the 17 configurations and the six-checkpoint order experiment. Raw outputs remain private. The public counts suffice to reproduce the paired estimates.
