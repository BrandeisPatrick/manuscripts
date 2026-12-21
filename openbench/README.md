# Can Instruction Following Identify Multi-Teacher Distillation?

[Read the paper](paper.pdf) · [Experiment revision](https://github.com/BrandeisPatrick/openbench/tree/518d3593a6f2175e88b03c706818960de8b1ee41/experiments/fusion) · [Question-level counts](https://github.com/BrandeisPatrick/openbench/tree/518d3593a6f2175e88b03c706818960de8b1ee41/experiments/fusion/results/4b)

The main paper covers the published comparison, four-checkpoint pilot and two exploratory prompt controls. Appendix A discusses the six candidate measurements and the statistical sensitivity of a larger study. No Opus responses were collected.

## Build

Run `tectonic --keep-intermediates paper.tex` here. The tables, vector figures, references and compiled bibliography are included. No experiment checkout or credentials are needed to compile. The checked version was built with Tectonic 0.17.0.

## Refresh from OpenBench

Use Python 3.12 or later with ReportLab 4.4.10, and the OpenBench revision recorded in [generated/inputs.json](generated/inputs.json). From this directory run

```sh
python import_results.py ../../openbench
tectonic --keep-intermediates paper.tex
```

The import checks the published profiles and recomputes paired contrasts from public counts. It generates the four tables, two figures and a list of source file hashes. Recheck all numerical claims in the prose after refreshing. The raw model responses remain in separate private storage.
