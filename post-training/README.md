# Can Model Replies Reveal the Use of an AI Grader in Training?

[Read the PDF](paper.pdf) · [Read on a phone](generated/paper.md) · [Figure values](generated/tables.json) · [OpenBench data and analysis](https://github.com/BrandeisPatrick/openbench/tree/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results) · [Training protocol](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/factorial/protocol.md)

**OpenBench working paper · December 2026**

We test whether a language model's replies reveal that an AI grader helped assign training rewards. We vary the grading rule, the learning procedure and the training seed across twelve adapters on the same Qwen parent and candidate bank. The AI can rescue a program failure, restore full credit on a program pass or have no role in the update.

**The blind test failed.** The detector abstained on all six hidden fits. Forced to choose, it identified two of four AI-assisted fits and one of two Program fits. The nearest example matched the learning procedure in all six cases. A separate simulation shows that the detector can abstain even when the grader directly changes the reply distribution.

**A clue after opening the labels.** Under direct preference optimization, Rescue often retained a unit after a boxed number. Program and Bonus almost eliminated that format. A program using the answer key to select one of three replies from the unchanged parent also produced rates inside the two Rescue fits' range on both wordings. This is evidence about one feature of the answers. The study does not identify the grading history of Claude Opus.

| Pages | Reading guide |
|---|---|
| 1–4 | The question, training interventions and blind decision rule |
| 5–6 | Results on six hidden fits, eleven serving controls and the directional prediction |
| 7–8 | Exploratory group assignments and the unit marker, including its program-only alternative |
| 9 | Limits on transfer to a frontier API |
| 10 | References |
| 11–14 | Grader development, training inputs, features and conditional association test |
| 15–17 | Simulations, resampling, rewording and format sensitivity |
| 18–20 | Exact selection construction, bounded-selection diagnostic, controls and provenance |

The [previous edition](https://github.com/BrandeisPatrick/manuscripts/blob/237893dc479387519edac33d6fbcdbd9e83eb272/post-training/paper.pdf) covers earlier studies of documented models and simulated selection. This edition reports the controlled training experiment. The [paper on code extraction](../openbench/paper.pdf) is separate.

## Reproduce this edition

The PDF includes bookmarks, live links and vector figures. It lacks a complete accessibility tag structure. The [reflowable edition](generated/paper.md) gives the equations in words, the observed values behind each plot and links to the public numerical inputs.

From this directory, compile with Tectonic 0.17.0 and its TeX resources. All figure PDFs, typeset tables and the bibliography are included.

```sh
tectonic --keep-intermediates paper.tex
```

To regenerate the four vector figures, twelve tables and reading edition from the supplied [numerical record](generated/record.json), use Python 3.12 and ReportLab in a clean environment.

```sh
python -m pip install reportlab==4.4.10
python exhibits.py
python edition.py
tectonic --keep-intermediates paper.tex
```

To verify the public experiment and reimport the measurements, use a clean checkout at the exact revision below. The offline replay requires no GPU, credentials, private replies or API calls. The original [prediction receipt](https://github.com/BrandeisPatrick/openbench/commit/5dcc48452b87587ca32f2a5a8d346c5515d376bb) predates disclosure of the hidden labels. The [acquisition code](https://github.com/BrandeisPatrick/openbench/tree/157f246d228680c888c82cf1b5d5bd2d9f65a558/experiments/factorial) is preserved separately.

```sh
git clone https://github.com/BrandeisPatrick/openbench.git ../../openbench-paper
git -C ../../openbench-paper checkout --detach b3f484a284d1b24c48a7fc0f06107f58aaadc13d
(cd ../../openbench-paper && python -m experiments.grading_results)
python exhibits.py ../../openbench-paper
python edition.py
tectonic --keep-intermediates paper.tex
```

The release supplies anonymous grades, stop reasons, equality classes, parsing flags, draw counts and unit flags. These allow readers to recompute the analyses from the released observations. Re-extracting the text-based flags and repeating the separate answer assessment require the original private responses. The [replay guide](https://github.com/BrandeisPatrick/openbench/blob/b3f484a284d1b24c48a7fc0f06107f58aaadc13d/experiments/grading_results/replay.md) describes the information available at each stage.
