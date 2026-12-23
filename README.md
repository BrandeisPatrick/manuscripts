# Manuscripts

Working papers with typeset and reflowable editions, source files and links to the experiments.

### [Can Black-Box Tests Distinguish Post-Training from Output Filtering?](post-training/paper.pdf)

**OpenBench · Working paper · December 2026**

Abstention ranks all ten pairs of five math models by the training penalty for mistakes. One fixed set of possible answers can reproduce the main summaries. Distinguishing format errors forces just 13 exceptions in 40,608 slots. We also bound what truncation alone can explain about differences between Opus releases.

[PDF](post-training/paper.pdf) · [Reflowable text](post-training/generated/paper.md) · [Reading guide and reproduction](post-training/) · [Data and code](https://github.com/BrandeisPatrick/openbench/tree/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty)

### [Which Code Block Counts? Comparing Claude Opus 4.8 and 5](openbench/paper.pdf)

**OpenBench · Working paper · December 2026**

On the same sets of coding replies, selecting the first or last eligible block changed the measured gap between Opus 4.8 and 5 by 61.72 percentage points. The pooled ranking reversed when unlabeled blocks were eligible. Requiring a Python label removed that reversal. The study measures static function extraction.

[PDF](openbench/paper.pdf) · [Reflowable text](openbench/generated/paper.md) · [Figure values](openbench/generated/figures.md) · [Reading guide and reproduction](openbench/) · [Data](https://github.com/BrandeisPatrick/openbench/tree/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm)
