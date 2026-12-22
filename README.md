# Manuscripts

Working papers with typeset and reflowable editions, source files and links to the experiments.

### [Calibrating Black-Box Tests for Changes in Post-Training](post-training/paper.pdf)

**OpenBench · Working paper · December 2026**

A reference pair improved detection of a change in teacher weighting from 9/36 to 36/36 in one study and from 2/8 to 6/8 in another. Fixed weights and a simple rule for choosing a teacher could mimic adaptive weighting. We show when a better reference can help and when the score itself fails.

[PDF](post-training/paper.pdf) · [Reflowable text](post-training/generated/paper.md) · [Reading guide and reproduction](post-training/) · [Data and calibration check](https://github.com/BrandeisPatrick/openbench/tree/2e915f066045103fd4151b549719bf138d4d6eaf/experiments/identify)

### [Which Code Block Counts? Comparing Claude Opus 4.8 and 5](openbench/paper.pdf)

**OpenBench · Working paper · December 2026**

On the same sets of coding replies, selecting the first or last eligible block changed the measured gap between Opus 4.8 and 5 by 61.72 percentage points. The pooled ranking reversed when unlabeled blocks were eligible. Requiring a Python label removed that reversal. The study measures static function extraction.

[PDF](openbench/paper.pdf) · [Reflowable text](openbench/generated/paper.md) · [Figure values](openbench/generated/figures.md) · [Reading guide and reproduction](openbench/) · [Data](https://github.com/BrandeisPatrick/openbench/tree/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm)
