# Manuscripts

Working papers with typeset and reflowable editions, source files and links to the experiments.

### [Do Behavioral Fingerprints Identify Post-Training Methods?](post-training/paper.pdf)

**OpenBench · Working paper · December 2026**

With four known ways to combine specialist models, a classifier identified the correct recipe on 3 of 12 Qwen checkpoints at unseen sizes. Comparing the checkpoints as a group raised that to 7. Requiring each recipe exactly once gave 8. Asking for code first reduced an Opus release classifier’s accuracy from 80.5% to 28.1% and reversed a proposed training indicator on Opus 5. Its training recipe remains unknown.

[PDF](post-training/paper.pdf) · [Reflowable text](post-training/generated/paper.md) · [Reading guide and reproduction](post-training/) · [Data and code](https://github.com/BrandeisPatrick/openbench/tree/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths)

### [Which Code Block Counts? Comparing Claude Opus 4.8 and 5](openbench/paper.pdf)

**OpenBench · Working paper · December 2026**

On the same sets of coding replies, selecting the first or last eligible block changed the measured gap between Opus 4.8 and 5 by 61.72 percentage points. The pooled ranking reversed when unlabeled blocks were eligible. Requiring a Python label removed that reversal. The study measures static function extraction.

[PDF](openbench/paper.pdf) · [Reflowable text](openbench/generated/paper.md) · [Figure values](openbench/generated/figures.md) · [Reading guide and reproduction](openbench/) · [Data](https://github.com/BrandeisPatrick/openbench/tree/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm)
