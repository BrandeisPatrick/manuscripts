# Do Behavioral Fingerprints Identify Post-Training Methods?

[Read the PDF](paper.pdf) · [Reflowable paper with figure data](generated/paper.md) · [OpenBench experiments](https://github.com/BrandeisPatrick/openbench/tree/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths)

**OpenBench working paper · December 2026**

Giving the classifier more answers did little to improve recipe identification at an unfamiliar Qwen size. At 96 problems the classifier named 3 of 12 recipes correctly when given one checkpoint at a time. Comparing each checkpoint to its unlabeled group gave 7 correct. Knowing each group contains one of each recipe gave 8. Those are different questions for an auditor.

**Requesting code first moved a proposed training indicator more than switching from Opus 4.8 to 5.** On 48 coding problems the original release classifier fell from 80.5% to 28.1% accuracy. Refitting a lexical classifier on full code-first answers to different problems gave 82.0% at a 512-token limit. The information available to the classifier matters.

A retrospective test of whether the four releases could select among three fixed sources of complete replies crossed its nominal threshold under independent sampling. Treating only submission batches as independent leaves that test inconclusive. We have no verified Opus training labels.

## Reading guide

| Pages | What to look for |
|---|---|
| 1–3 | Which labels transfer, why target groups help and what changes as the number of questions increases |
| 4–5 | Independent projects, training stages and a failed test using three checkpoints |
| 6 | A controlled change of instruction on the same Opus releases |
| 7–9 | Which routing rules the sign test can exclude and what stays unresolved |
| 10–14 | References, questions, settings, calibration, controls and pretraining |
| 15–17 | Direct comparison with open-model changes, proofs and sensitivity to dependence |
| 18–19 | Adjacent Opus releases, code-first controls and refitting |

The [previous edition](https://github.com/BrandeisPatrick/manuscripts/blob/02f9e84b7ec5657a09e1c523b9bbddd362ec9a25/post-training/paper.pdf) contains the detailed analyses of abstention penalties, answer filtering and truncation. The [separate code extraction study](../openbench/paper.pdf) examines Python block selection.

## Evidence and reproducibility

This is a retrospective analysis of existing OpenBench responses and published numerical evaluations. Some questions were unseen by individual classifiers. The investigators had seen results from every panel. The [study directory](https://github.com/BrandeisPatrick/openbench/tree/5f271e3c6f469610c1e625e2daf122ef415756b1/experiments/paths) contains the sequence of protocols, attribution for the published records and instructions for optional refitting. The public calculation starts from numerical comparisons and out-of-sample scores. Refitting on original text requires private response archives.

With Tectonic 0.17.0 and its TeX resources, run the following in this directory to build from the supplied figures and bibliography.

```sh
tectonic --keep-intermediates paper.tex
```

To regenerate the exhibits, start in this directory with a clean Python 3.12 environment. The analysis runs offline after setup.

```sh
git clone https://github.com/BrandeisPatrick/openbench.git ../../openbench-paper
git -C ../../openbench-paper checkout --detach 5f271e3c6f469610c1e625e2daf122ef415756b1
python -m pip install numpy==2.3.5 reportlab==4.4.10
python exhibits.py ../../openbench-paper
python edition.py
tectonic --keep-intermediates paper.tex
```

The scripts replay two OpenBench analyses, verify [the pinned inputs](generated/inputs.json) and generate seven vector figures, eighteen tables and the [underlying values](generated/tables.json). The text edition represents each figure as a data table.
