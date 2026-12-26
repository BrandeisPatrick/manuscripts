# Manuscripts

Working papers with typeset and reflowable editions, source files and links to the experiments.

### [Can Model Replies Identify a Post-Training Method?](post-training/paper.pdf)

**OpenBench · Working paper · December 2026**

Which decisions can an auditor infer from replies? Two training histories can produce the same answers to every prompt. Under stronger assumptions we can distinguish rules for selecting answers. In simulations on 191 fixed pools, a probe identified rescue by a second grader in 973 of 1,024 trials. Changing how many replies a service considered caused 891 false rescue calls under a different rule. The paper gives both proofs, open-model controls and the limits of the evidence for Opus.

[PDF](post-training/paper.pdf) · [Reflowable text](post-training/generated/paper.md) · [Reading guide and reproduction](post-training/) · [Data and code](https://github.com/BrandeisPatrick/openbench/tree/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe)

### [Which Code Block Counts? Comparing Claude Opus 4.8 and 5](openbench/paper.pdf)

**OpenBench · Working paper · December 2026**

On the same sets of coding replies, selecting the first or last eligible block changed the measured gap between Opus 4.8 and 5 by 61.72 percentage points. The pooled ranking reversed when unlabeled blocks were eligible. Requiring a Python label removed that reversal. The study measures static function extraction.

[PDF](openbench/paper.pdf) · [Reflowable text](openbench/generated/paper.md) · [Figure values](openbench/generated/figures.md) · [Reading guide and reproduction](openbench/) · [Data](https://github.com/BrandeisPatrick/openbench/tree/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm)

## Study notes

Unfinished work, not papers.

### [Can written taste notes make, or judge, designs one person likes?](taste-judge/)

**Exploratory notes · Paused · December 2026**

One person's votes on AI-built 3D monsters. Notes on their taste went together with better designs (66% liked against 26%, without a control), but gave a blind AI judge no edge in choosing between two drafts (33 of 62 calls against 31 of 62 without the notes). The folder has the data, the scripts and a [proposed next study](taste-judge/NEXT.md).

Taking over this repository? Start with [HANDOFF.md](HANDOFF.md).
