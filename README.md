# Manuscripts

Working papers with typeset and reflowable editions, source files and links to the experiments.

### [Calibrating Black-Box Tests for Changes in Post-Training](post-training/paper.pdf)

**OpenBench · Working paper · December 2026**

In a controlled study of teacher weighting, a reference pair raised the score from 9/36 to 36/36. Two fixed weighting rules produced the same apparent adaptive signal. Even with the best possible threshold correction, the direct tests of the underlying algorithm scored only 7/12 and 6/12. We show how to check whether a different reference can help.

[PDF](post-training/paper.pdf) · [Reflowable text](post-training/generated/paper.md) · [Reading guide and reproduction](post-training/) · [Data and calibration check](https://github.com/BrandeisPatrick/openbench/tree/20c3f46fb071b1652031b12eef4ec9c11365dd52/experiments/identify)

### [Which Code Block Counts? Comparing Claude Opus 4.8 and 5](openbench/paper.pdf)

**OpenBench · Working paper · December 2026**

On the same sets of coding replies, selecting the first or last eligible block changed the measured gap between Opus 4.8 and 5 by 61.72 percentage points. The pooled ranking reversed when unlabeled blocks were eligible. Requiring a Python label removed that reversal. The study measures static function extraction.

[PDF](openbench/paper.pdf) · [Reflowable text](openbench/generated/paper.md) · [Figure values](openbench/generated/figures.md) · [Reading guide and reproduction](openbench/) · [Data](https://github.com/BrandeisPatrick/openbench/tree/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm)
