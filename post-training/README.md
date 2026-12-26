# Can Model Replies Identify a Post-Training Method?

[Read the paper](paper.pdf) · [Text, equations and figure data](generated/paper.md) · [Grading probe](https://github.com/BrandeisPatrick/openbench/tree/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe) · [OpenBench analysis](https://github.com/BrandeisPatrick/openbench/tree/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/cutoffs)

**OpenBench working paper · December 2026**

**What can we prove?** Two training procedures can produce the same reply distribution for every prompt. No sequence of black-box questions can distinguish those histories without extra assumptions. With a reference policy, two binary graders and an explicit model for changes in reply probabilities, a narrower probe can tell when the second grader rescues failures or adds a bonus on passes.

**Does that reveal training?** Selecting an answer from two candidates creates the predicted signal without changing a single weight. In simulations on 191 deliberately selected pools of DeepSeek R1 replies, using all 16 answers from each service per question detected the bonus in 3,001 of 4,096 experiments. Dividing the same data into smaller blocks detected it in 392. The full-table test flagged 4.2–5.0% of simulations under three control selectors. This is a study of selection. We have yet to test the new probe on matched training interventions.

**When does the answer change?** The sign alone can confuse rescue with adding the two grades. A [stronger test](https://github.com/BrandeisPatrick/openbench/blob/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe/magnitude.md) uses the known pool of candidates. With two candidates, it uniquely identified rescue in 973 of 1,024 fresh simulations and addition in 975. Changing the additive selector to three candidates caused 891 false rescue calls. Allowing either count removed most of those errors but left 952 trials ambiguous.

**What improves the probe?** With the expanded set of alternatives, the conditional likelihood test gave 618 unique correct rescue calls versus 266 for the total-count test. Correct calls for three-draw addition fell from 57 to 22. These procedures differ in both the statistic and the exclusion rule. When the baseline odds were known independently, using only the selected replies gave 909 unique correct rescue calls, 780 for the bonus and just 68 for three-draw addition. The [probability calculations](https://github.com/BrandeisPatrick/openbench/tree/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe) describe this finite simulation.

**Can replies identify a known training method?** With only four multi-teacher students and three weight merges, a cutoff selected after seeing the labels gets six of seven right. Even allowing abstention, every pair of cutoffs keeping those six correct calls labels all 13 controls. Across all 231 pairs of cut positions, identifying even one target correctly requires at least four false alarms with the original direction and all six combinations of task and wording equally weighted. Allowing common nonnegative weights on solving, coding and rewriting permits one correct call without errors. Allowing signed task weights raises that maximum to two. These are limits for the measured scores on this panel.

**Can we take a decision learned on open models to Opus?** The coding component does not support a stable split. At each output limit the two instruction means for each of four Opus releases span a common interval. No fixed cutoff gives two releases different labels under both instructions. We have no verified Opus training histories.

## Reading guide

| Pages | Question |
|---|---|
| 1–3 | What do the controls tell us about every possible cutoff and every common weighting of the three tasks? |
| 4–5 | How much does knowing the alternatives help? Which conclusions survive a prompt change on Opus? |
| 6–7 | Which paired comparisons could distinguish four reward rules under a shared scale? |
| 8–9 | What can one question reveal when grade preferences vary? Can selection produce the same effect? |
| 10 | Can the probe distinguish two selection rules when the number of candidates is unknown? |
| 11 | What do individual questions tell us that a total can hide? |
| 12 | Why can different training histories give identical replies? What information is missing for Opus? |
| 13 | References |
| 14–16 | Which checkpoints, measurements, resampling units and classifiers enter the analysis? |
| 17–18 | How do we check Opus stability and compute the tolerances for grading rules? |
| 19 | How does the exact conditional test work, and how many rows can support it? |

[Previous edition](https://github.com/BrandeisPatrick/manuscripts/blob/c6bd2cdef4f3ef178480cebfb4a98052f82b7b88/post-training/paper.pdf) · [Earlier filtering and penalty studies](https://github.com/BrandeisPatrick/manuscripts/blob/02f9e84b7ec5657a09e1c523b9bbddd362ec9a25/post-training/paper.pdf) · [Separate study of code extraction](../openbench/paper.pdf)

## Reproduction

This revision reanalyzes archived model responses and published numerical records and adds a [simulation with a reproducible question index](https://github.com/BrandeisPatrick/openbench/tree/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe). No new model inference was used. The numerical audit starts from public prediction files. Refitting on the original texts requires the private response archives. The [analysis](https://github.com/BrandeisPatrick/openbench/tree/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/cutoffs), [predictors](https://github.com/BrandeisPatrick/openbench/tree/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/paths), [change comparisons](https://github.com/BrandeisPatrick/openbench/tree/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/alignment) and [grading study](https://github.com/BrandeisPatrick/openbench/tree/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/graders) contain protocols, source attribution, seeds and settings.

Use Tectonic 0.17.0 with its TeX resources to compile from the supplied figures and bibliography in this directory.

```sh
tectonic --keep-intermediates paper.tex
```

To reproduce all exhibits, start in this directory with a clean Python 3.12 environment. The five numerical studies run offline after setup.

```sh
git clone https://github.com/BrandeisPatrick/openbench.git ../../openbench-paper
git -C ../../openbench-paper checkout --detach c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f
python -m pip install numpy==2.3.5 reportlab==4.4.10
python exhibits.py ../../openbench-paper
python edition.py
tectonic --keep-intermediates paper.tex
```

The scripts check [the inputs](generated/inputs.json) and regenerate five vector figures, eleven tables and [the underlying values](generated/tables.json). The PDF includes bookmarks and vector figure descriptions. It lacks a full accessibility tag structure. The [reflowable text](generated/paper.md) gives the equations in words and the figure data in tables.
