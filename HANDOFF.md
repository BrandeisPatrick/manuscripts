# Handoff

Written 26 December 2026 for someone who knows nothing about this work and has only this file and GitHub. Read [AGENTS.md](AGENTS.md) next: it holds the owner's rules for this repository. **The repository is public.**

## What this is

`BrandeisPatrick/manuscripts` holds one person's research writing about AI models: two finished working papers and one unfinished study. The owner (GitHub: BrandeisPatrick) works alone on a small budget. Their question behind the unfinished study: **can AI get better at things that cannot be checked, such as taste?** Either by building better AI judges of taste or by training models with them. The hoped-for result is a workshop paper first and perhaps a conference paper later.

| Folder | State | In one sentence |
|---|---|---|
| [taste-judge/](taste-judge/) | **Unfinished, paused, this is where to continue** | Written notes on one person's taste went with better designs, but gave an AI judge no edge in choosing between two |
| [post-training/](post-training/) | Working paper, complete with [PDF](post-training/paper.pdf) | What a model's replies can and cannot reveal about how it was trained |
| [openbench/](openbench/) | Working paper, complete with [PDF](openbench/paper.pdf) | Choosing the first or the last code block in a reply reverses which Claude Opus release looks better |

## Words used here

| Word | Meaning |
|---|---|
| Owner | The person whose taste is studied and who decides about this repository |
| Mythos | The owner's 3D card game, [a public repository](https://github.com/BrandeisPatrick/mythos). 206 monsters were rated, grouped into 23 decks (themes) |
| Monster script | One Python file that Blender runs to build one monster. Changing a line changes one part |
| General advice / taste notes | Two briefs for redesigning a monster. General advice: design rules not taken from ratings. Taste notes: what an AI wrote down from the owner's ratings, plus two remarks of the owner |
| Draft pair | Two different designs for the same monster. The owner picked one. There are 31 |
| Judge | An AI that sees a draft pair and predicts the owner's pick, without having seen it |
| Rule | One short written sentence about the owner's taste, such as "a glowing light makes it cooler" |
| Confirmed rule | A rule that survived the owner's own blind picks. **None exists yet** |
| Switch pair | The same monster twice, with one part turned on or off by the script |
| Decoy | A pair that tests no rule, mixed in to catch careless tapping |
| OpenBench | [The repository](https://github.com/BrandeisPatrick/openbench) with the experiments behind the two papers |

## Branches

- **`main`** at [`237893d`](https://github.com/BrandeisPatrick/manuscripts/commit/237893dc479387519edac33d6fbcdbd9e83eb272) holds the two papers.
- **[`bp/wizardly-albattani-rwp2s4`](https://github.com/BrandeisPatrick/manuscripts/tree/bp/wizardly-albattani-rwp2s4)** is current. It is `main` plus `taste-judge/`, this file and an entry in the root README. The papers are unchanged. No pull request is open. [Compare the two](https://github.com/BrandeisPatrick/manuscripts/compare/main...bp/wizardly-albattani-rwp2s4).

## The taste study

**What happened.** On 25 December 2026 the owner rated 206 monsters that an AI had built. 78 were cool, 128 were not. An AI rebuilt some of the disliked ones twice, first from general advice, later from notes on the owner's taste. The next day we tested whether an AI judge can use the same notes to predict which of two drafts the owner had picked.

**What it shows.**
- *Making:* the owner liked 9 of 34 redesigns from general advice and 81 of 123 designs made with the taste notes.
- *Choosing:* a blind AI judge was right in 31 of 62 calls knowing nothing, 33 of 62 with the notes and 29 of 62 with 139 rated pictures. A coin gives 31.
- *Why:* the notes do favour one draft in most pairs, but it was the owner's pick in only 12 of 23 pairs for one blind coder and 12 of 24 for the other.
- Three public picture-scoring models were at chance as well.

**What it does not show.**
- That the notes *caused* the better designs. There was no control, the questions differed and the notes came later.
- That a judge can never do it. 31 pairs cannot rule out about two thirds right.
- Which notes are wrong, how steady the owner's picks are, or anything about other people.

**The idea from it, not built.** A judge that may only use *confirmed rules*. The question for a paper: do rules the owner confirmed make better designs than rules that only looked good? The closest rival is [Rubrics on Trial](https://arxiv.org/abs/2607.15092), where a model and not the person decides which rules stay.

| Read | For |
|---|---|
| [taste-judge/README.md](taste-judge/README.md) | All results with their limits, files, how to rerun |
| [taste-judge/NEXT.md](taste-judge/NEXT.md) | The proposed test step by step, sample sizes, traps, other directions |
| [taste-judge/PROTOCOL.md](taste-judge/PROTOCOL.md) | The judge test: plan, prompts, coding rules |
| [taste-judge/RELATED.md](taste-judge/RELATED.md) | 34 papers, with links |
| [taste-judge/EARLIER.md](taste-judge/EARLIER.md) | An earlier pilot with flat designs, a dropped paper plan, public data sets |
| [taste-judge/data/pairs.json](taste-judge/data/pairs.json) | The 31 pairs with every pick, judge call and score |

## Rerun

```sh
git clone --branch bp/wizardly-albattani-rwp2s4 https://github.com/BrandeisPatrick/manuscripts.git
cd manuscripts/taste-judge
python3 analyse.py                          # judge, coder and scorer numbers
python3 -m pip install numpy && python3 power.py   # sample sizes
```

| Run | Time and cost |
|---|---|
| `analyse.py`, `power.py` | Under a minute, free, no network |
| `scorers.py` (three public scoring models) | About four minutes on four CPU cores after a download of 5.3 GB, free |
| One monster picture with Blender | 20 to 30 seconds on four CPU cores, free |
| `ratings.py` | Seconds, but needs the owner's private export |
| Rebuilding a paper's PDF | [Tectonic](https://tectonic-typesetting.github.io/) 0.17.0, free. Not redone for this handoff |

The Blender steps and the exact Mythos commit are in [taste-judge/README.md](taste-judge/README.md#rerun).

## What to do next

1. Clone, run `analyse.py`, compare with the table in `taste-judge/README.md`.
2. Ask the owner decision 1 below. **Everything after this step waits for a yes.**
3. Write and commit the frozen plan: five rules, predicted sides, thresholds.
4. Get the owner's yes or no to each written rule.
5. Build 100 switch pairs and about ten decoys, check every pair, throw out unclear ones.
6. Let AI agents pick on the same pairs and lock their answers.
7. Build the private tapping page, test it on a phone size, hand it to the owner.
8. Compare, apply the go or stop rule in [NEXT.md](taste-judge/NEXT.md#the-deciding-week), report the result either way.
9. After a go: the making test, then a draft that follows AGENTS.md (at least two review rounds). After a stop: write down why, and consider the short paper on making versus choosing.

## Settled

- The study is paused. Nothing runs in the background.
- Designs and verdicts made by Claude are for testing only, never for training a model. Anthropic's [usage policy](https://www.anthropic.com/legal/aup) restricts training on its models' outputs.
- The work should build something useful, not rank or expose companies' models.
- Small means: one person, at most one rented graphics card, open models of up to about 8 billion parameters.
- Dropped ideas, with reasons: [NEXT.md](taste-judge/NEXT.md#dropped-with-the-reason) and [EARLIER.md](taste-judge/EARLIER.md#a-paper-plan-that-was-dropped).

## Decisions waiting on the owner

1. **Run the deciding week?** 131 taps that count plus about ten decoys, roughly ten to fifteen minutes, and a yes or no to ten written rules. The pairs and the page are not built. *Recommended: yes. It is cheap and can end the idea early.*
2. **May the individual ratings be published?** Without them the "making" counts can be read but not recomputed here. *Recommended: keep them private until there is a paper.*
3. **Where should the study live?** AGENTS.md wants experiments in their own repository. The scripts and data are here only for this handoff. *Recommended: a new repository once decision 1 is a yes.*
4. **Merge this branch into `main`?** *Recommended: yes, it only adds notes.*
5. **Which workshop?** [SciEval at ICLR 2027](https://science-of-eval.github.io/) is accepted and due 1 February 2027. [MMJudge](https://mmjudge-workshop.github.io/) fits the topic better, but its site still said "proposal submitted" on 26 December 2026. *Recommended: decide after the deciding week.*

## Do not

- Start experiments, contact or recruit people, spend money, merge or open a pull request without the owner's yes.
- Put private responses, credentials or review notes into this repository.
- Push to Mythos or OpenBench for this study. Work in copies.
- Treat the notes in Mythos as confirmed. They say that a shell opening round one light "has now won 8 of 8". Two blind codings of the same picks give 10 of 12 and 9 of 9, and nobody has tested it on new pairs.
- Call the idea new without another search, or cite a paper after reading only its abstract.

## The two papers

| | Which Code Block Counts? | Can Model Replies Identify a Post-Training Method? |
|---|---|---|
| Folder | [openbench/](openbench/) | [post-training/](post-training/) |
| Main result | On 96 problems with two instructions, taking the first code block favours Opus 4.8 by 50.00 points, taking the last favours Opus 5 by 11.72 | Two ways of training can give identical replies, so questions alone cannot tell them apart without extra assumptions. A narrower test finds a second grader's effect in simulations |
| Not shown | Whether the code works (it was not run), or what changed in training | Anything about the real training of Opus: no verified histories exist. The test is untested on models trained in known, matched ways |
| Experiments | [OpenBench at `3c0a593f`](https://github.com/BrandeisPatrick/openbench/tree/3c0a593f7b65849259b8a034b45dea58163583d9/experiments/confirm) | [OpenBench at `c6ddc4e9`](https://github.com/BrandeisPatrick/openbench/tree/c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f/experiments/probe) |
| Next step known here | None recorded | Test the probe on models trained in matched, known ways |
| Kept private | The model replies | The model replies |

## Not in the repository

- The owner's 379 individual ratings (206 first, 139 later, 34 old against new) and 12 "why" answers. They are in the data of the owner's private page "Mythos taste test". Ask the owner for an export if you need them.
- The single verdicts and designs of the earlier flat-design pilot.
- Internal review notes, and the version of the AI model behind the judges and coders.

## Caution

The monsters come from an unmerged branch of Mythos. The links pin commits [`8febb840`](https://github.com/BrandeisPatrick/mythos/commit/8febb8408def1bd8801c7caba220e5a3fc969775) (pictures, scripts, picks) and [`27d2f19b`](https://github.com/BrandeisPatrick/mythos/commit/27d2f19b9312148363b22635868aba798b88cbdc) (the notes before the picks). If that branch is deleted, the pictures may become hard to reach.
