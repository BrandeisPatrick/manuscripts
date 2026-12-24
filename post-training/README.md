# Do Behavioral Fingerprints Identify Post-Training Methods?

[Read the PDF](paper.pdf) · [Reflowable paper with figure data](generated/paper.md) · [OpenBench experiments](https://github.com/BrandeisPatrick/openbench/tree/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths) · [Grader experiments](https://github.com/BrandeisPatrick/openbench/tree/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders)

**OpenBench working paper · December 2026**

Giving the classifier more answers did little to improve recipe identification at an unfamiliar Qwen size. At 96 problems the classifier named 3 of 12 recipes correctly when given one checkpoint at a time. Comparing each checkpoint to its unlabeled group gave 7 correct. Knowing each group contains one of each recipe gave 8. Those are different questions for an auditor.

**Requesting code first moved a proposed training indicator more than switching from Opus 4.8 to 5.** On 48 coding problems the original release classifier fell from 80.5% to 28.1% accuracy. Refitting a lexical classifier on full code-first answers to different problems gave 82.0% at a 512-token limit. The information available to the classifier matters.

**Could a different grader alone explain the shift?** Giving every accepted reply the same multiplier for a fixed prompt preserves their relative frequencies. Among accepted pairs where only one reply used a box, it came from Opus 4.8 in 30 of 33 cases on one set and 26 of 31 on another. The marker was selected after observing summaries. Counting only independent batches leaves this comparison inconclusive. The restriction applies to a specific selection rule. We have no verified Opus training labels.

Changing only the answer key format changed eligibility for a second grade on 832 of 3,840 replies under an external checker. No AI grader was called on the Opus responses. The paper separates this replay from an analysis of 294,551 graded pairs of DeepSeek R1 answers, calculated results for idealized selectors, and a planned comparison of Qwen2.5 checkpoints.

## Reading guide

| Pages | What to look for |
|---|---|
| 1–3 | Which labels transfer, why target groups help and what changes as the number of questions increases |
| 4–5 | Tests on independent training projects and the Opus code-first control |
| 6–8 | Grader comparisons, the equal-weight restriction and key-format sensitivity |
| 9–10 | Implications, limits and references |
| 11–15 | Data, predictors, cohort controls, training stages and timing |
| 16–17 | Open-to-Opus comparisons and adjacent releases |
| 18–20 | Grader data, conditional odds, calibration design and the numerical audit |
| 21–25 | Tests of shared reply distributions, dependence and coding controls |

The [previous edition](https://github.com/BrandeisPatrick/manuscripts/blob/02f9e84b7ec5657a09e1c523b9bbddd362ec9a25/post-training/paper.pdf) contains the detailed analyses of abstention penalties, answer filtering and truncation. The [separate code extraction study](../openbench/paper.pdf) examines Python block selection.

## Evidence and reproducibility

This is a retrospective analysis of existing OpenBench responses and published numerical evaluations. Some questions were unseen by individual classifiers. The investigators had seen results from every panel. The [study directory](https://github.com/BrandeisPatrick/openbench/tree/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/paths) contains the sequence of protocols, attribution for the published records and instructions for optional refitting. The public calculation starts from numerical comparisons and out-of-sample scores. Refitting or repeating the Opus extraction from text requires private response archives. The [grading study](https://github.com/BrandeisPatrick/openbench/tree/ae5b376f9e7902e2a36281b1f6a0a52ef76406c2/experiments/graders) includes the public per-reply flags, candidate-grade counts, checker specification, source revisions and the prospective protocol. No model weights or paid calls are needed for the published numerical analyses.

With Tectonic 0.17.0 and its TeX resources, run the following in this directory to build from the supplied figures and bibliography.

```sh
tectonic --keep-intermediates paper.tex
```

To regenerate the exhibits, start in this directory with a clean Python 3.12 environment. The analysis runs offline after setup.

```sh
git clone https://github.com/BrandeisPatrick/openbench.git ../../openbench-paper
git -C ../../openbench-paper checkout --detach ae5b376f9e7902e2a36281b1f6a0a52ef76406c2
python -m pip install numpy==2.3.5 reportlab==4.4.10
python exhibits.py ../../openbench-paper
python edition.py
tectonic --keep-intermediates paper.tex
```

The scripts replay three OpenBench analyses, verify [the pinned inputs](generated/inputs.json) and generate nine vector figures, twenty-two tables and the [underlying values](generated/tables.json). The PDF includes bookmarks and vector figures with descriptions. It lacks a complete accessibility tag structure. The [text edition](generated/paper.md) includes the equations and shows each figure as a data table.
