# Can Instruction Following Identify Multi-Teacher Distillation?

[Read the eight-page paper](paper.pdf) · [Experiment revision](https://github.com/BrandeisPatrick/openbench/tree/518d3593a6f2175e88b03c706818960de8b1ee41/experiments/fusion) · [Problem-level counts](https://github.com/BrandeisPatrick/openbench/tree/518d3593a6f2175e88b03c706818960de8b1ee41/experiments/fusion/results/4b)

The five-page main text compares published benchmarks, reports a four-checkpoint experiment and examines two exploratory changes to prompt wording. The appendices give the weighting analysis, scoring and sampling details, and plans for independent replication. The paper reports no Claude Opus measurements.

## Build the paper

Run `tectonic --keep-intermediates paper.tex` in this directory. The tables, vector figures, references and compiled bibliography are included. Building the paper requires no experiment checkout or credentials. The checked version used Tectonic 0.17.0.

## Reproduce the figures and tables

Use Python 3.12 or later, ReportLab 4.4.10 and a sibling OpenBench checkout at the revision in [generated/inputs.json](generated/inputs.json). From this directory run

```sh
python import_results.py ../../openbench
tectonic --keep-intermediates paper.tex
```

The importer checks the published comparisons and recomputes paired differences from public counts. It regenerates four tables, three vector figures and the source hashes. [figures.py](figures.py) draws the plots. Figure 1 uses 5,000 paired bootstrap samples of whole problems with seed 9102. Differences are computed before rounding. The source data call the Report condition `footer`.

When refreshing the paper, check the numerical claims and links to the experiment revision. Raw model responses remain in private storage.
