# Can a Change in Model Behavior Identify a Post-Training Method?

[Read the PDF](paper.pdf) · [Reflowable text and figure values](generated/paper.md) · [OpenBench experiments](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments)

**OpenBench working paper · December 2026**

**We have not recovered the training recipe of any Opus release.** On 96 problems, we used two Qwen3.5 sizes to identify changes at the third. Choosing the closest match among three interventions got five of nine cases right. Requiring clear separation from the other two gave one decision. It mistook distillation for merging. That rule abstained on all five Claude Opus updates. Normalizing the similarity score or adjusting for all nine Qwen cases together left no open-model decisions.

Opus 5 to 5.5 resembled a change from a Qwen parent to its distilled student in how replies began. The advantage over a stronger weight merge was +0.040 with a nominal adjusted interval of [−0.039, +0.118]. Removing heading marks reduced the distillation score from +0.069 to −0.003. This is an exploratory comparison. We devised the held-out size check after seeing the Opus scores.

The paper also gives exact tests of two possible explanations for changes in behavior. How well could a fixed pool of answers reproduce the observed outcomes by withholding answers or by cutting off text? On MATH, separating format errors from other mistakes requires at least 13 exceptions among 40,608 attempts. On a separate set of 96 coding problems, even the best pairing of Opus 4.8 and 5 replies leaves at least 84 of 384 in different position bins after allowing for truncation.

## Reading guide

| Pages | Question |
|---|---|
| 1–3 | Can we identify known Qwen changes, and which Opus updates look similar? |
| 4–7 | Can we infer a reward from abstention? How many answers must change for a filter to fit? |
| 8–9 | Can truncation account for the position of a Python function marker? |
| 10 | What can a developer decide without knowing the training procedure? |
| 11–16 | References, reward data, proofs, calibration and sampling checks |
| 17–18 | Cross-family score, controls, marker removal and sensitivity to wording and size |
| 19–20 | How well do training labels transfer across open models and starting checkpoints? |

## Evidence

The [cross-family comparison](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment) uses archived replies to the [initial 96 problems](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/replication). The code-position analysis also uses the [matched 96](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/confirm) and [48 additional problems](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/delivery). The main analysis compares opposite wordings. The [size and update decisions](https://github.com/BrandeisPatrick/openbench/blob/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/alignment/results/identification.csv) use the same three candidates throughout. Removing heading markers and pairing different problems are post hoc checks. The public record contains numerical inputs and code for reproducing the tables. Reconstructing measurements from text requires the private response archives. No new model calls were made.

The [reward analysis](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/penalty) uses the published training experiments of [Mohamadi, Wang and Li](https://arxiv.org/abs/2511.11500v3) and [Jha et al.](https://arxiv.org/abs/2601.20126v1). The [truncation analysis](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/censoring) uses OpenBench records. The [training-domain controls](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/objectives) and [weighting controls](https://github.com/BrandeisPatrick/openbench/tree/5c3ce959a5f31142f150f4f6dc405d497dcc718b/experiments/identify) use documented open-model studies.

The open-model supplement uses [X. Li et al.](https://arxiv.org/abs/2609.35347v1) and other documented interventions. Their [question-level evaluation files](https://github.com/LiXin97/DN-MOPD/tree/7a973203a765f6d54ec6e5457debd5015f90b667/reproduce) were adapted to anonymous success counts, token totals and limit hits under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [earlier weighting paper](https://github.com/BrandeisPatrick/manuscripts/blob/e121a61e3bbb2a7dacbb4088f314c2272fe3c015/post-training/paper.pdf) gives the full teacher-weighting study. Its [source](https://github.com/BrandeisPatrick/manuscripts/tree/e121a61e3bbb2a7dacbb4088f314c2272fe3c015/post-training) remains available. The [previous edition](https://github.com/BrandeisPatrick/manuscripts/blob/c31c74c499bb58488354ee08fb0fb1269d5e4809/post-training/paper.pdf) centers on filtering. A [separate paper](../openbench/paper.pdf) studies code extraction.

## Build

With Tectonic 0.17.0, run the following from this directory. The included figures, tables and references support a build without the experiment repository.

```sh
tectonic --keep-intermediates paper.tex
```

To verify the data and regenerate every exhibit, use a fresh Python 3.12 environment with a clean, separate checkout of the pinned experiment. From this directory run

```sh
git clone https://github.com/BrandeisPatrick/openbench.git ../../openbench-paper
git -C ../../openbench-paper checkout --detach 5c3ce959a5f31142f150f4f6dc405d497dcc718b
python -m pip install numpy==2.3.5 reportlab==4.4.10
python exhibits.py ../../openbench-paper
python edition.py
tectonic --keep-intermediates paper.tex
```

The script runs the six relevant offline analyses, records [hashes of 136 input files](generated/inputs.json) at the specified revision and produces six vector figures and seventeen tables. The [exhibit values](generated/tables.json) also supply the text edition. No API key, model download or original response text is needed.
