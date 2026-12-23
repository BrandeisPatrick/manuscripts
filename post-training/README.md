# Can Black-Box Tests Distinguish Post-Training from Output Filtering?

[Read the paper](paper.pdf) · [Reflowable text and figure values](generated/paper.md) · [OpenBench experiments](https://github.com/BrandeisPatrick/openbench/tree/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments)

**OpenBench working paper · December 2026**

A change in behavior can point to a training objective even when several procedures could have produced the same measurements. We study which explanations can be ruled out using numerical summaries of model replies.

* **A known reward.** Abstention sorts five math specialists by the penalty for a wrong answer. A single population of fixed answers can match the reported rates and conditional summaries by changing only what it withholds. Counting malformed answers separately requires 13 exceptions in 40,608 slots. These are constructed counts compatible with published tables.
* **A second training study.** In one six-setting sweep, abstention rises in all 15 pairwise comparisons. Correct answers also increase at one step. At the printed rates, filtering alone leaves at least 8% of the population unexplained.
* **Frontier releases.** Even allowing all missing function markers to fall anywhere, the empirical distributions pooled over 96 problems differ by 21.9–24.2 points between Opus 4.8 and 5. Matching only identical prompts raises the minimum to 195 of 384 replies and amplifies sampling noise. On a different 48 problems, asking for code first puts both releases at the ceiling. These tests leave the underlying training method unresolved.

## Reading guide

| Pages | Question |
|---|---|
| 1–2 | When does ranking rewards succeed, and when does recovering one cost fail? |
| 3–5 | Can a filter reproduce the observations? How many exceptions does it need? |
| 6–7 | Which comparisons survive arbitrary loss of a response suffix? |
| 8 | What can developers do without knowing a private training recipe? |
| 9–14 | Sources, proofs, reproducing the construction and sensitivity to sampling |
| 15–16 | How well do labels transfer across open models, teachers and starting checkpoints? |

## Evidence

The analysis uses the published training experiments of [Mohamadi, Wang and Li](https://arxiv.org/abs/2511.11500v3) and [Jha et al.](https://arxiv.org/abs/2601.20126v1). OpenBench provides the [inverse reward tests and synthetic example](https://github.com/BrandeisPatrick/openbench/tree/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/penalty), the [response truncation tests](https://github.com/BrandeisPatrick/openbench/tree/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/censoring) and [training-domain controls](https://github.com/BrandeisPatrick/openbench/tree/e46664a77b2950ec56ba2b7ba261fa0162bbcf19/experiments/objectives). Opus measurements are numerical indicators from three existing collections. No new model inference was required. All analyses are retrospective.

The open-model supplement uses [X. Li et al.](https://arxiv.org/abs/2609.35347v1) and other documented interventions. Their [question-level evaluation files](https://github.com/LiXin97/DN-MOPD/tree/7a973203a765f6d54ec6e5457debd5015f90b667/reproduce) were adapted to anonymous success counts, token totals and limit hits under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [previous edition](https://github.com/BrandeisPatrick/manuscripts/blob/e121a61e3bbb2a7dacbb4088f314c2272fe3c015/post-training/paper.pdf) gives the full teacher-weighting study. Its [source](https://github.com/BrandeisPatrick/manuscripts/tree/e121a61e3bbb2a7dacbb4088f314c2272fe3c015/post-training) remains available. A [separate paper](../openbench/paper.pdf) studies code extraction.

## Build

With Tectonic 0.17.0, run the following from this directory. The included figures, tables and references support a build without the experiment repository.

```sh
tectonic --keep-intermediates paper.tex
```

To verify the data and regenerate every exhibit, use a fresh Python 3.12 environment with a clean, separate checkout of the pinned experiment. From this directory run

```sh
git clone https://github.com/BrandeisPatrick/openbench.git ../../openbench-paper
git -C ../../openbench-paper checkout --detach e46664a77b2950ec56ba2b7ba261fa0162bbcf19
python -m pip install numpy==2.3.5 reportlab==4.4.10
python exhibits.py ../../openbench-paper
python edition.py
tectonic --keep-intermediates paper.tex
```

The script runs the four relevant offline analyses, records [hashes of 115 input files](generated/inputs.json) at the specified revision and produces four vector figures and fourteen tables. The [exhibit values](generated/tables.json) also supply the text edition. No API key, model download or original response text is needed.
