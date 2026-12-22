# Calibrating Black-Box Tests for Changes in Post-Training

[Read the PDF](paper.pdf) · [Reflowable text with numerical figures](generated/paper.md) · [Study and data](https://github.com/BrandeisPatrick/openbench/tree/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify) · [Calibration check](https://github.com/BrandeisPatrick/openbench/tree/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify#can-any-correction-work)

**Working paper, December 2026.** In a study of Qwen3.5 students, the starting models and teachers changed alongside size. Using a reference pair raised the score for recognizing a change in teacher weighting from 9/36 to 36/36. A single exam's mean answer length reproduced all 36 decisions with the same reference. Both scores detected all six changes for each of two fixed rules and falsely attributed them to adaptive weighting. For the combined accuracy and length score, even optimal offsets gave only 7/12 and 6/12 in direct tests of adaptive weighting against each fixed rule.

In a second project, a matched reference improved the primary comparison from 2/8 to 6/8. A score transferred from Qwen3.5 with a uniformly weighted reference trained on another prompt mixture got 23/24 across that study. Math accuracy alone made the same decisions. Selecting one teacher by prompt label also triggered a false attribution of adaptive weighting.

Both analyses are exploratory. The first reuses 18 target checkpoints and three offsets. The second reuses 12 profiles averaged over training seeds. We make no attribution about the training of a closed model.

## Reading guide

| Pages | Question |
|---|---|
| 1–3 | What can an observer infer about teacher weighting? Why do three corrections change so many decisions? |
| 4–5 | When can a different reference help? What do the fixed alternatives and a second mathematics benchmark show? |
| 6–7 | Can we select a reference without test labels? What transferred to a second training project? |
| 8 | How can a developer use the test? What would justify applying it to a frontier release? |
| 9–12 | Sources, measurement, conditional uncertainty, direct classification and the math-only explanation |
| 13–15 | Changes to inference settings, feature sensitivity and sampling costs |
| 16–18 | Pretraining branches, transfer tests on earlier replies and tuning decisions |

A developer with pilot runs can [check three measured intervention effects](https://github.com/BrandeisPatrick/openbench/tree/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify#can-any-correction-work). It tests the order of outcomes, the distance between thresholds and the placement of those thresholds. It cannot supply missing training labels for anonymous model releases.

## Evidence

[Li et al.](https://arxiv.org/abs/2609.35347v1) supplied the main training experiment, including the fixed alternatives. OpenBench adapted [their evaluation records](https://github.com/LiXin97/DN-MOPD/tree/7a973203a765f6d54ec6e5457debd5015f90b667/reproduce) into question-level success counts, token totals and cap hits under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The cross-project evaluation uses the [training results of Sun et al.](https://arxiv.org/abs/2609.23697v4), Tables 1 and 11. The pretraining illustration uses the published means of [Lu, Tang and Cavallaro](https://arxiv.org/abs/2607.25063v1), Tables 11 and 13. Earlier OpenBench experiments contribute numerical summaries of response openings and science answers.

[OpenBench](https://github.com/BrandeisPatrick/openbench/tree/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify) contains the design sequence, estimation code and individual predictions. [Input hashes](generated/inputs.json) and [figure and table data](generated/tables.json) connect this edition to the experiment. The paper can be built without any experiment checkout. Recomputing the statistical results requires only the public numbers. The earlier raw replies remain private.

## Build

With Tectonic 0.17.0 installed, run this command from the manuscript directory.

```sh
tectonic --keep-intermediates paper.tex
```

To rebuild all exhibits, first make a clean, separate checkout of the pinned experiment. Use a fresh Python 3.12 environment. The commands below run from this directory. They do not request generations or download model weights.

```sh
git clone https://github.com/BrandeisPatrick/openbench.git ../../openbench-paper
git -C ../../openbench-paper checkout --detach 2e915f066045103fd4151b549719bf138d4d6eaf
python -m pip install numpy==2.3.5 reportlab==4.4.10
python exhibits.py ../../openbench-paper
python edition.py
tectonic --keep-intermediates paper.tex
```

The exhibit script checks the exact OpenBench revision, reruns its 54 result tables and regenerates six vector figures and sixteen tables. The text edition uses the same source and values. The [earlier Opus paper](../openbench/paper.pdf) addresses a separate question about extracting code from model replies.
