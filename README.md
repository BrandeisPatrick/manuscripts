# Manuscripts

Working papers with typeset and reflowable editions, source files and links to the experiments.

### [Can a Change in Model Behavior Identify a Post-Training Method?](post-training/paper.pdf)

**OpenBench · Working paper · December 2026**

Can we identify a post-training method from model replies? Across three Qwen3.5 sizes, the closest behavioral match identified five of nine known changes. Requiring a clear lead over alternatives produced one wrong attribution and eight abstentions. The rule abstained on all five Claude Opus updates. The paper also tests how far filtering alone can explain changes in behavior.

[PDF](post-training/paper.pdf) · [Reflowable text](post-training/generated/paper.md) · [Reading guide and reproduction](post-training/) · [Data and code](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment)

### [Which Code Block Counts? Comparing Claude Opus 4.8 and 5](openbench/paper.pdf)

**OpenBench · Working paper · December 2026**

On the same sets of coding replies, selecting the first or last eligible block changed the measured gap between Opus 4.8 and 5 by 61.72 percentage points. The pooled ranking reversed when unlabeled blocks were eligible. Requiring a Python label removed that reversal. The study measures static function extraction.

[PDF](openbench/paper.pdf) · [Reflowable text](openbench/generated/paper.md) · [Figure values](openbench/generated/figures.md) · [Reading guide and reproduction](openbench/) · [Data](https://github.com/BrandeisPatrick/openbench/tree/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm)
