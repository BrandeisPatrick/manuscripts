# Manuscripts

Working papers with typeset and reflowable editions, source files and links to the experiments.

### [Do Behavioral Fingerprints Identify Post-Training Methods?](post-training/paper.pdf)

**OpenBench · Working paper · December 2026**

A classifier recovered 3 of 12 Qwen training labels at an unseen size. Comparing four anonymous checkpoints at each size gave 7 correct, and requiring one of each label gave 8. In an exploratory test of a fixed generator that weights every accepted reply equally, Opus 4.8 used more LaTeX boxes than Opus 5 even when both replies passed. Counting only API batches leaves the evidence inconclusive. The Opus recipes remain unknown.

[PDF](post-training/paper.pdf) · [Reflowable text](post-training/generated/paper.md) · [Reading guide and reproduction](post-training/) · [Data and code](https://github.com/BrandeisPatrick/openbench/tree/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths) · [Grader study](https://github.com/BrandeisPatrick/openbench/tree/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders)

### [Which Code Block Counts? Comparing Claude Opus 4.8 and 5](openbench/paper.pdf)

**OpenBench · Working paper · December 2026**

On the same sets of coding replies, selecting the first or last eligible block changed the measured gap between Opus 4.8 and 5 by 61.72 percentage points. The pooled ranking reversed when unlabeled blocks were eligible. Requiring a Python label removed that reversal. The study measures static function extraction.

[PDF](openbench/paper.pdf) · [Reflowable text](openbench/generated/paper.md) · [Figure values](openbench/generated/figures.md) · [Reading guide and reproduction](openbench/) · [Data](https://github.com/BrandeisPatrick/openbench/tree/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm)
