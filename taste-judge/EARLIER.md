# Earlier pilot with small flat designs (24 December 2026)

**Copied from two private reports to the owner, not recomputed.** The designs and the roughly 1,700 single verdicts are not in this repository, so treat the numbers as notes, not as data. The monster study in [README.md](README.md) came afterwards.

## What was done

AI agents made 20 small designs (320 by 240 pixels, 12 of them moving), each at six levels from too bare to overdone. "Right" is the maker's intention, not human truth. Fresh agents then compared pairs blind, in both orders. The same judges were also run on 200 public pairs that professional designers had voted on. **No person has judged the 20 designs.** A 30-pair page for the owner was built and never answered.

## What came out

| Question | Result |
|---|---|
| "Right" against far too bare, or against overdone | 40 of 40 each |
| "Right" against one thing less | 31 of 40 |
| "Right" against one thing more | 22 of 40. A smaller model of the same family preferred the extra thing: only 8 of 40 for "right" |
| "Right" against half of the extras | 26 of 40. The smaller model 19 of 40 |
| Real designers' majority, 200 public pairs | 68% matched. Posters where all five designers agreed 82% (17 pairs), four of five 69% (42), three of five 51% (41). App screens 72% (100, mostly one designer's vote each) |
| One designer against the other four, same posters | 63%, the AI 64% |
| When the judge was sure in both orders | 88% right (49 of 56). Same answer but less sure: 62% (77 of 125). The cut was chosen after seeing the data |
| Taste for busy pictures | It chose the busier picture 10 points more often than the designers (3 to 17). A second measure gave 7 points and touches zero |
| Known flaws in designs, 40 pairs in both orders | Seen as eight still frames 75 of 80 caught, read as code 80 of 80. All five misses were timing flaws |

**Read next to the monster study.** There the judge's confidence was worth nothing (63% stated, 50% right). Here it seemed useful. The designs, the people and the way confidence was read all differ, so we do not know why.

## A paper plan that was dropped

*"Do AI judges want more decoration than people do?"* It can be measured. It was dropped, because the answer would probably not matter: in a simulation with an assumed curve, a judge that wants one part more than people do still splits people 53 to 47, and only two parts more give 61 to 39. The two AI judges differed by about a quarter of a part.

**What could bring it back** (about $240 and an ethics decision, not run): 40 people find the best amount for 20 designs, then 30 others choose between the AI's favourite and the people's favourite. Revive if people prefer their own in at least 60% of cases, stop if the whole 95% interval lies below 60%.

## Plans that were never run

| Idea | Cost then estimated | Would fail if |
|---|---|---|
| Which script edits match human taste? 60 briefs, about 200 human answers | no fee | the sure half of the judge's answers matches people less than 70% of the time |
| Judge motion by a sheet of numbers (speed, length, order) instead of still frames, 100 pairs | no fee | people pick smooth over constant speed less than 60% of the time |
| Train a small judge that may pass, on scripted edits plus human votes | about $21 on a rented graphics card | scripted pairs add less than 3 points, or "the simpler one wins" does as well |
| Let that judge pick a small model's drafts, train on them, ask people | about $25 | people prefer the result less than 55% of the time, or clutter grows by 20% without a win |

## Public data found (licences as shown on the data page, 26 December 2026)

| Data | What | Licence |
|---|---|---|
| [Human Creativity Benchmark](https://huggingface.co/datasets/contralabs/HumanCreativityBenchmark) | Professionals' votes on AI-made ads, videos, brand designs, apps and landing pages | CC BY 4.0. Everything in it is made by AI models, some of it by Claude: testing only |
| [TASTE](https://huggingface.co/datasets/purvanshi/TASTE) | AI posters, five designers each | MIT. Check the terms of the picture makers before training |
| [PAMELA](https://huggingface.co/datasets/bethgelab/PAMELA) | Picture ratings that keep track of the person | CC BY 4.0 |
| [Arena web votes](https://huggingface.co/datasets/lmarena-ai/arena-webdev-preferences) | 6,390 battles between AI web pages, one vote each | CC BY 4.0 for the prompts. Many makers, filter first |
| [Animation2Code](https://huggingface.co/datasets/Berkeley-NLP/animation2code) | Web animations with code, no votes | CC BY 4.0 |
| [MotionGraphicsBench](https://huggingface.co/datasets/figma-ai/motion-graphics-bench) | Checked animations: follows the brief, not taste | CC BY-NC-SA 4.0 |
| [UIClip pairs](https://huggingface.co/datasets/biglab/uiclip_human_data-paired_hf) | App screens | None stated: do not train on it |

## Papers behind it

[UIClip](https://arxiv.org/abs/2404.12500) already trains a judge on damaged designs · [Learning Design Taste](https://arxiv.org/abs/2611.20612) · [DesignPref](https://arxiv.org/abs/2511.20513) · [TASTE](https://arxiv.org/abs/2605.20731) · [The Human Creativity Benchmark](https://arxiv.org/abs/2606.30561) · [TimeBlind](https://arxiv.org/abs/2602.00288) · [When Can You Debias an LLM Judge?](https://arxiv.org/abs/2607.02104) · [Fidelity Preference](https://arxiv.org/abs/2608.23593) · [Improving UI models from designer feedback](https://arxiv.org/abs/2509.16779) · [DesignSense](https://arxiv.org/abs/2602.23438) · [WebDevJudge](https://arxiv.org/abs/2510.18560)
