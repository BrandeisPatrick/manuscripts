# What to do next

**Everything on this page is proposed. Nothing here has been run, except the switch demo in the README.** The words "rule", "switch pair", "decoy" and "draft pair" are explained in [HANDOFF.md](../HANDOFF.md#words-used-here).

## 1. A judge that only uses confirmed rules (the lead idea)

A rule can look right only because it travels with something else. Does the owner like the open shell, or the light inside it? Ordinary picks cannot tell. A monster that is a script can.

1. **Guess.** An AI reads the owner's picks and writes one short rule, and names its strongest rival cause.
2. **Switch.** The script turns only that part on and off, on many monsters from several decks. Half the pairs add the part to a design without it, half remove it from a design that has it.
3. **Tap.** The owner picks blind: 20 pairs per rule, sides shuffled, decoy pairs mixed in, forced choice.
4. **Keep or drop.** 15 of 20 keeps the rule. Only kept rules may judge, guide the maker, or later reward a model.

**The claim to test** is not "a better judge". It is: *do rules the owner confirmed make better monsters than rules that only looked good?*

### The deciding week

One person, five rules, roughly ten to fifteen minutes of tapping. It answers one question: **do we need the owner's blind taps, or would something cheaper give the same verdict on each rule?** The two cheaper ways are asking an AI to pick, and asking the owner whether they agree with the written rule.

| Step | What |
|---|---|
| 1. Freeze | Commit a short plan before any picture is made: the five rules, which side each rule predicts, 15 of 20 to keep, the go and stop rule below |
| 2. Ask | A plain yes or no from the owner to each written rule, mixed with five rules nobody believes in. **Before** the taps and in a separate sitting, so that the taps cannot shape the answer |
| 3. Build | 20 switch pairs for each rule (100 pairs, 200 pictures) and about ten decoy pairs |
| 4. AI | Fresh AI agents pick on the same pairs in two orders, with the "nothing" prompt of [PROTOCOL.md](PROTOCOL.md). Lock their answers before the owner starts |
| 5. Taps | The owner picks the cooler picture: the 31 old pairs again plus the 100 switch pairs (131 taps that count) and the decoys. One pair a screen, sides shuffled, no "both" button, no hint about the rule |
| 6. Compare | For each rule: how many of 20 the owner picked as predicted, how many the AI did, and the yes or no. From the 31 old pairs: how often the owner repeats a pick |

**Go** if both cheap ways clearly fail at least once:
- *the AI fails* on a rule when one of the two keeps it (15 or more of 20) and the other does not, **and** their counts are at least 7 apart;
- *asking fails* on a rule when the owner said yes but picked as predicted in 10 or fewer of 20, or said no but picked so in 15 or more.

**Stop** if neither fails: the cheap ways are good enough and there is no method paper. If only one fails, the other can replace the taps. Tell the owner so and expect at most a small paper.

*This replaces an earlier version, "at least two rules get a different verdict". Counts of 20 are noisy: with no real difference at all, that version would have said go in up to 79% of trials. The new one does so in at most 10%, and it fires in 93% if the owner follows the rules half of the time while the AI follows them 80% (`power.py`).*

After a go comes the making test: the same brief with the rule and with a dummy rule of equal length, for the disputed rules first.

### How to build it

**Rules.** Five that a script can switch. Suggestions, none of them confirmed: a glowing light on or off; a shell open or closed; a face or none; loose small parts or none; one weapon-like part (blade, horn, spike) or none. The first two exist as a demo for one monster.

**Pairs.** For each rule use 20 different monsters from at least five decks if you can. In ten pairs the switch adds the part to a design that lacks it, in ten it removes the part from a design that has it. Everything else stays the same: pose, camera, light, colours. Never use a design that was made to follow the same rule.

**Scripts.** In [Mythos at the pinned commit](https://github.com/BrandeisPatrick/mythos/tree/8febb8408def1bd8801c7caba220e5a3fc969775/blender) every monster is one Python file: about 360 in `blender/monsters`, and the drafts in `blender/decks/draft3/*.py`, `blender/decks/*_drafts.py` and `blender/decks/trooper_draft3.py`. Read [its guide](https://github.com/BrandeisPatrick/mythos/blob/8febb8408def1bd8801c7caba220e5a3fc969775/blender/README.md) first. [switch/switch.patch](switch/switch.patch) shows the pattern: a word in the output name turns one part on or off. Work in a copy, do not push to Mythos.

**Pictures.** One render takes 20 to 30 seconds on four CPU cores, so 200 take one to two hours. No graphics card and no fee. Look at every pair, and let a fresh AI agent who does not know the rule say what differs. Throw the pair out if it names more than the one part.

**Decoys.** The same picture twice, or a change that no rule speaks about. They show whether the owner always taps one side and hide which part is tested.

**Tapping page.** Start from [the question page in Mythos](https://github.com/BrandeisPatrick/mythos/blob/440593fe7f1e87589a4367a159e7f166145587ef/docs/plans/paused/ask_page.html) and [its test](https://github.com/BrandeisPatrick/mythos/blob/440593fe7f1e87589a4367a159e7f166145587ef/docs/plans/paused/ask_test.mjs). It fits a phone and saves each tap. It saves to the database of a private Claude page. Anywhere else it keeps the answers only in that browser, so add an export button. Keep the page private.

**Results.** Put the counts per rule in this repository. The single taps are private responses: ask the owner before publishing them.

### Sample sizes (`power.py`)

- Pure luck keeps a rule in 2% of trials. A rule the owner follows 80% of the time is kept in 80%, one followed 70% of the time in only 42%.
- An owner who repeats only 60% of their picks would make a rule that is true for 90% of designs pass in about a third of trials. **So measure repeat picks first.**
- The go rule fires by luck in at most 10% of trials, see above.
- Making test: 60 pairs detect a 70% win rate with 94% power, but a 62% win rate with only 58%.
- With invented effect sizes, eight people instead of one raise the power to show "the trial predicts the making" from about 45% to about 82%.

### Traps already found

- Never score the judge on a pair that contains a design steered by the same rule. That counts the making result twice.
- Do not use the shell and weapon patterns as evidence. They were read off the same 31 picks. The shell pattern holds under two separate codings (10 of 12 and 9 of 9), the weapon pattern does not (0 of 3 and 6 of 11).
- Freeze the version of the notes from before those picks for every "notes only" arm: Mythos commit `27d2f19b`.
- Do not claim to be first. The combination seems open, each part is published ([RELATED.md](RELATED.md)). Search again before submission.

## 2. Making versus choosing (short paper)

Repeat both tests fairly. Making: four briefs (general advice, the owner's words only, the ratings only, both), mixed on one screen without labels. About 40 designs per brief shows a gap of 30 points. Choosing: give a judge the notes for drafts made *without* them as well. Similar gaps are known for text and for simulated music listeners.

## 3. Training on taste (later)

Use confirmed rules as the reward for an open model. An earlier plan for small flat designs, with public data sets and costs, is in [EARLIER.md](EARLIER.md). Train only on human-made or licensed material. **The monsters and verdicts here were made by Claude: use them for testing, not for training a model.** Public ratings that keep track of who voted: `bethgelab/PAMELA` (CC BY 4.0) and `purvanshi/TASTE` (MIT) on Hugging Face.

## Towards a paper

| Goal | Needs |
|---|---|
| Workshop, one-person case study | A "go" from the deciding week and the making test |
| Conference | About 8 to 12 people, judges from a second company, and proof that one person's rules fail for another. An ethics check before recruiting anyone |

Venues as seen on 26 December 2026. Check them again.
- [SciEval at ICLR 2027](https://science-of-eval.github.io/): accepted workshop, deadline 1 February 2027.
- [MMJudge at ICLR 2027](https://mmjudge-workshop.github.io/): closer in topic, four- or eight-page papers, late January, but the site still said "proposal submitted".

## Dropped, with the reason

- *A judge that votes only where it has earned trust.* Published: Trust or Escalate, SCOPE.
- *A judge that stays silent when unsure.* Its confidence said nothing about being right here.
- *"The notes had nothing left to say about drafts made with them."* The coding check contradicts it.
- *"AI judges like decoration" and "pick the best of many drafts".* Weak or already published.
