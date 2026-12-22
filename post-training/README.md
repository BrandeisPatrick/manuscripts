# Calibrating Black-Box Tests for Changes in Post-Training

[Read the PDF](paper.pdf) · [Reflowable text with numerical figures](generated/paper.md) · [Study and data](https://github.com/BrandeisPatrick/openbench/tree/20c3f46fb071b1652031b12eef4ec9c11365dd52/experiments/identify) · [Calibration check](https://github.com/BrandeisPatrick/openbench/tree/20c3f46fb071b1652031b12eef4ec9c11365dd52/experiments/identify#can-any-correction-work)

**Working paper, December 2026.** In one experiment, a change in model size made every unchanged pair look like a change in teacher weighting. A comparison pair trained with a common recipe corrected all 36 classifications. On the harder question of whether the trainer actually recomputed the weights, even the best possible offsets gave just 7/12 and 6/12 on the same type of score.

This is an exploratory reanalysis. The 36 comparisons reuse 18 target checkpoints and three offsets. Other measurements and reference choices give different results. We make no attribution about the training of a closed model.

## Reading guide

| Pages | Question |
|---|---|
| 1–3 | What can an observer infer about teacher weighting? Why do three corrections change so many decisions? |
| 4–5 | When can a different reference help? What do the fixed alternatives and a second mathematics benchmark show? |
| 6–7 | Can we select a reference without test labels? Can a higher token limit imitate a training change? |
| 8 | How can a developer use the test? What would justify applying it to a frontier release? |
| 9–12 | Sources, measurement, conditional uncertainty, direct classification and changes to inference settings |
| 13–16 | Sensitivity, sampling costs, pretraining branches, transfer between projects and tuning decisions |

A developer with pilot runs can [check three measured intervention effects](https://github.com/BrandeisPatrick/openbench/tree/20c3f46fb071b1652031b12eef4ec9c11365dd52/experiments/identify#can-any-correction-work). It tests the order of outcomes, the distance between thresholds and the placement of those thresholds. It cannot supply missing training labels for anonymous model releases.

## Evidence

[Li et al.](https://arxiv.org/abs/2609.35347v1) supplied the main training experiment, including the fixed alternatives. OpenBench adapted [their evaluation records](https://github.com/LiXin97/DN-MOPD/tree/7a973203a765f6d54ec6e5457debd5015f90b667/reproduce) into question-level success counts, token totals and cap hits under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The pretraining illustration uses the published means of [Lu, Tang and Cavallaro](https://arxiv.org/abs/2607.25063v1), Tables 11 and 13. Earlier OpenBench experiments contribute numerical summaries of response openings and science answers.

[OpenBench](https://github.com/BrandeisPatrick/openbench/tree/20c3f46fb071b1652031b12eef4ec9c11365dd52/experiments/identify) contains the design sequence, estimation code and individual predictions. [Input hashes](generated/inputs.json) and [figure and table data](generated/tables.json) connect this edition to the experiment. The paper can be built without any experiment checkout. Recomputing the statistical results requires only the public numbers. The earlier raw replies remain private.

## Build

With Tectonic 0.17.0 installed, run this command from the manuscript directory.

```sh
tectonic --keep-intermediates paper.tex
```

To rebuild all exhibits, first make a clean, separate checkout of the pinned experiment. Use a fresh Python 3.12 environment. The commands below run from this directory. They do not request generations or download model weights.

```sh
git clone https://github.com/BrandeisPatrick/openbench.git ../../openbench-paper
git -C ../../openbench-paper checkout --detach 20c3f46fb071b1652031b12eef4ec9c11365dd52
python -m pip install numpy==2.3.5 reportlab==4.4.10
python exhibits.py ../../openbench-paper
python edition.py
tectonic --keep-intermediates paper.tex
```

The exhibit script checks the exact OpenBench revision, reruns its 45 result tables and regenerates five vector figures and fifteen tables. The text edition uses the same source and values. The [earlier Opus paper](../openbench/paper.pdf) addresses a separate question about extracting code from model replies.
