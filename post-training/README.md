# Can Model Replies Identify a Post-Training Method?

[Read the paper](paper.pdf) · [Text, equations and figure data](generated/paper.md) · [OpenBench analysis](https://github.com/BrandeisPatrick/openbench/tree/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/cutoffs)

**OpenBench working paper · December 2026**

**Can replies identify a known training method?** With only four multi-teacher students and three weight merges, a cutoff selected after seeing the labels gets six of seven right. Even allowing abstention, every pair of cutoffs keeping those six correct calls labels all 13 controls. Across all 231 pairs of cut positions, identifying even one target correctly requires at least four false alarms with the original direction and all six combinations of task and wording equally weighted. Allowing common nonnegative weights on solving, coding and rewriting permits one correct call without errors. Allowing signed task weights raises that maximum to two. These are limits for the measured scores on this panel.

**Can we take a decision learned on open models to Opus?** The coding component does not support a stable split. At each output limit the two instruction means for each of four Opus releases span a common interval. No fixed cutoff gives two releases different labels under both instructions. We have no verified Opus training histories.

**What would make a narrower question answerable?** We derive a condition for separating four grading rules if we can observe paired policies and have a model for how reward changes the odds of choosing an answer. Three types of pairs suffice below a sharp error limit. This is a mathematical result. The observed grades in the OpenR1 archive document available pairs, with no corresponding policy-change measurements.

## Reading guide

| Pages | Question |
|---|---|
| 1–3 | What do the controls tell us about every possible cutoff and every common weighting of the three tasks? |
| 4–5 | How much does knowing the alternatives help? Which conclusions survive a prompt change on Opus? |
| 6–8 | When can we distinguish grading rules? Why can different training histories yield identical replies? |
| 9 | References |
| 10–12 | Which checkpoints, measurements, resampling units and alternative classifiers enter the analysis? |
| 13–14 | How do we check Opus stability and compute exact tolerances for grading rules? |

[Previous edition](https://github.com/BrandeisPatrick/manuscripts/blob/bf1295a81d3fa308f2d03625e5e75746cc117269/post-training/paper.pdf) · [Earlier filtering and penalty studies](https://github.com/BrandeisPatrick/manuscripts/blob/02f9e84b7ec5657a09e1c523b9bbddd362ec9a25/post-training/paper.pdf) · [Separate study of code extraction](../openbench/paper.pdf)

## Reproduction

This revision reanalyzes archived model responses and published numerical records. No new model inference was used. The numerical audit starts from public prediction files. Refitting on the original texts requires the private response archives. The [analysis](https://github.com/BrandeisPatrick/openbench/tree/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/cutoffs), [predictors](https://github.com/BrandeisPatrick/openbench/tree/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/paths), [change comparisons](https://github.com/BrandeisPatrick/openbench/tree/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/alignment) and [grading study](https://github.com/BrandeisPatrick/openbench/tree/86629b9185395f4f9f04c00a54e6903e8c45df13/experiments/graders) contain protocols, source attribution, seeds and settings.

Use Tectonic 0.17.0 with its TeX resources to compile from the supplied figures and bibliography in this directory.

```sh
tectonic --keep-intermediates paper.tex
```

To reproduce all exhibits, start in this directory with a clean Python 3.12 environment. The four numerical studies run offline after setup.

```sh
git clone https://github.com/BrandeisPatrick/openbench.git ../../openbench-paper
git -C ../../openbench-paper checkout --detach 86629b9185395f4f9f04c00a54e6903e8c45df13
python -m pip install numpy==2.3.5 reportlab==4.4.10
python exhibits.py ../../openbench-paper
python edition.py
tectonic --keep-intermediates paper.tex
```

The scripts check [the inputs](generated/inputs.json) and regenerate three vector figures, nine tables and [the underlying values](generated/tables.json). The PDF includes bookmarks and vector figure descriptions. It lacks a full accessibility tag structure. The [reflowable text](generated/paper.md) gives the equations in words and the figure data in tables.
