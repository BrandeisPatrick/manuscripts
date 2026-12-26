# What to do next

**Everything on this page is proposed. Nothing here has been run, except the switch demo in the README.** The words "rule", "switch pair", "check pair" and "draft pair" are explained in [HANDOFF.md](../HANDOFF.md#words-used-here).

## 1. A judge that only uses confirmed rules (the lead idea)

A rule can look right only because it travels with something else. Does the owner like the open shell, or the light inside it? Ordinary picks cannot tell. A monster that is a script can: change one part, keep the rest, and let the owner pick.

**The claim to test** is not "a better judge". It is: *do rules the owner confirmed make better monsters than rules that only looked good?*

Before that, one cheaper question decides whether the method is needed at all: **would something easier give the same verdict on each rule?** There are two easy ways: let an AI pick, or ask the owner whether they agree with the written rule.

### The deciding week

| Step | What | Stop here if |
|---|---|---|
| 1. Freeze | Commit a plan of one page before anything else: five rules, the predicted side of each, all thresholds below | |
| 2. First sitting | The owner taps the 31 old draft pairs again, sides shuffled, always choosing one. **Then** a yes or no to ten written rules: the five and five made up ones that nothing supports, mixed | The owner repeats fewer than **21 of 31** picks. Then their picks are too unsteady for verdicts from 20 pairs. Say so and build nothing |
| 3. Build | 20 switch pairs for each rule (100 pairs, 200 pictures) and ten check pairs | |
| 4. AI picks | Three fresh AI agents pick on the same 110 pairs, each with its own order and sides. The majority counts. Lock the answers | |
| 5. Second sitting | At least a day after the first: the 100 switch pairs and ten check pairs, mixed. One pair a screen, sides shuffled, always choosing one, not a word about rules | Fewer than **8 of 10** check pairs right. Repeat once on another day, then give up |
| 6. Compare | For each rule: in how many of 20 pairs the owner picked the predicted side, the same for the AI, and the owner's yes or no | |

That is 141 taps and ten yes or no answers in two short sittings, roughly ten to fifteen minutes in all.

**Reading one rule**
- *Kept:* the owner picked the predicted side in 15 or more of 20.
- *The AI fails on it:* only one of the two, owner or AI, reaches 15, **and** their counts are at least 7 apart.
- *Asking fails on it:* the owner said yes but picked the predicted side in 10 or fewer, or said no but picked it in 15 or more.
- The five made up rules have no pairs. They only show whether the owner says yes to everything: with three or more yes among them, asking is worthless anyway. Report that.

**Reading the week**

| Result | Meaning |
|---|---|
| The AI fails on a rule, asking fails on a rule, and at least one rule is kept | **Go**: do the making test below |
| Only the AI fails | Asking the owner is enough. At most a small note |
| Only asking fails | An AI can stand in for the owner. That is close to [Rubrics on Trial](https://arxiv.org/abs/2607.15092), so no new method |
| Neither fails | **Stop.** The easy ways are good enough |
| No rule is kept | The AI guessed this taste wrongly. Report it. Nothing to build with until there are better rules |

**The making test, after a go.** A *brief* is the instruction an AI gets to build one monster. Give the same brief twice, once with a kept rule and once with a rule that only looked good (the AI or the yes supported it, the taps did not). If there is none, use a sentence of equal length about something that does not matter. The owner picks blind between the two. 60 pairs, 37 wins beat luck. Giving a rule to the maker like this is called *steering*.

*Two weaknesses of an earlier version are repaired here. It said go when two of five verdicts differed, which happens in up to 79% of trials with no real difference. And it would have said go in 99% of trials if the owner had tapped at random against a steady AI. Now the same cases give at most 7% and 9%, and the repeat test and the check pairs catch random tapping before that.*

### How to build it

**Five rules.** Suggestions with their predicted side. None is confirmed. Change them if you like, but do not show the owner the final list before the first sitting.

| Rule | The owner should pick | Where it comes from |
|---|---|---|
| One glowing light on a dark body | the version with the light | taste notes |
| A shell that opens round a light | the open version | read off the 31 picks, see the traps |
| No face on things (vehicles, food, tools) | the version without a face | taste notes, the owner's own words |
| Few, bold parts | the version without loose small parts | taste notes |
| One weapon-like part of its own (blade, horn, spike) | the version with it | taste notes |

**Which monsters.** Take them from Mythos as it was **before the taste notes existed**: commit [`f023ebfb`](https://github.com/BrandeisPatrick/mythos/tree/f023ebfb8409161ac3d65e8757bd68d8c421ad90/blender), 337 Python files in `blender/monsters`. Later versions were partly built to follow the notes. For each rule use 20 different monsters from at least five decks. Use no monster more than three times over all rules. In ten pairs the script adds the part to a design without it, in ten it removes the part from a design that has it. The original must be the predicted side in half of the pairs, otherwise "the owner likes untouched pictures" would look like a rule.

**The switch.** Read [the guide to the monster scripts](https://github.com/BrandeisPatrick/mythos/blob/f023ebfb8409161ac3d65e8757bd68d8c421ad90/blender/README.md) first. In a full script let an environment variable decide, for example `ON = os.environ.get('SWITCH') == 'on'`, and write each version to its own folder:

```sh
SWITCH=on  python blender/monsters/pavisard.py --texture=1024 --out=out/on     # picture: out/on/pavisard_art.png
SWITCH=off python blender/monsters/pavisard.py --texture=1024 --out=out/off
```

[switch/switch.patch](switch/switch.patch) shows two real switches in a draft script; there the word in the output name decides. Pose, camera, light and colours stay the same. **The edits are the real work:** each of the 100 pairs needs its own small change to a script. Try one rule on three monsters before you promise a date. Work in a copy, do not push to Mythos.

**Pictures.** A full script takes about 50 seconds a picture on four CPU cores, a draft script 20 to 30. So 200 pictures take up to three hours. No graphics card, no fee.

**Is a pair clean?** Show it to a fresh AI agent that does not know the rule and ask what differs. Keep the pair only if the intended part is the one clear difference. A side effect that cannot be avoided is allowed if you write it down (a closed shell is wider, so its lettering moves). Replace unclean pairs until each rule has 20. If a rule cannot reach 20, drop the rule before the second sitting and take another.

**Check pairs.** The finished picture against the same monster in flat grey, without paint. The finished one is the right answer. Random tapping gets 8 of 10 in 5% of cases.

**AI picks.** Use the "nothing" prompt of [PROTOCOL.md](PROTOCOL.md) with the new number of pairs and sheets. Write down the exact model and the date; last time nobody did. To lock the answers, commit the SHA-256 sum of the answer file before the second sitting and the file itself afterwards.

**The tapping page.** It must work on a phone, show two pictures of equal size on the same ground, save every tap (pair, side, pick, milliseconds), go on where the owner stopped, and show no result at the end. Give the pictures random names, because names like `shell_on` give the rule away. [The question page in Mythos](https://github.com/BrandeisPatrick/mythos/blob/440593fe7f1e87589a4367a159e7f166145587ef/docs/plans/paused/ask_page.html) is a working start for layout and saving. Take out its own 15 questions, the "None of these" and "Skip" buttons and the captions, and add the shuffling. It saves into the database of a private Claude page. If you cannot make one, build a single file the owner opens on their own device, with a button that exports the answers. Do not put it on a public address.

**Results.** Put the counts for each rule into the repository. The single taps are private until the owner says otherwise.

### Sample sizes (`power.py`)

- Pure luck keeps a rule in 2% of trials. A rule the owner follows 80% of the time is kept in 80%, one followed 70% of the time in only 42%.
- An owner who repeats only 60% of their picks would make a rule that is true for 90% of designs pass in about a third of trials. Hence the repeat test comes first. Random tapping passes it in 4% of cases, an owner who repeats 75% of picks in 87%, one who repeats 80% in 97%.
- Go is found in 87% of trials if the owner follows three rules 80% of the time and two rules 40%, while the AI follows all five 80%. If the two are followed half of the time, in 63%.
- Making test: 60 pairs detect a 70% win rate with 94% power, but a 62% win rate with only 58%.
- With invented effect sizes, eight people instead of one raise the power to show "the trial predicts the making" from about 45% to about 82%.

### Traps already found

- Never score the judge on a pair that contains a design steered by the same rule. That counts the making result twice.
- The old picks are no evidence for the shell and weapon patterns, because the patterns were read off those picks. The shell pattern fits 10 of 12 and 9 of 9 pairs in two codings, "the shape is the weapon" 3 of 3 and 5 of 11 ([data/leads.json](data/leads.json)). New switch pairs are a fair test.
- The notes in Mythos were edited after the owner's picks between drafts. For any arm that uses "the notes as they were", take commit [`27d2f19b`](https://github.com/BrandeisPatrick/mythos/blob/27d2f19b9312148363b22635868aba798b88cbdc/blender/decks/_JUDGE.md).
- The old draft pairs allowed "both" as an answer, the repeat does not. Only the 31 pairs with a clear pick are repeated.
- The owner has read the five rules a day before the second sitting. That cannot be avoided if we want their yes or no. Report it as a limit.
- Do not claim to be first. The combination seems open, each part is published ([RELATED.md](RELATED.md)). Search again before submission.

## 2. Making versus choosing (short paper)

Repeat both tests fairly. Making: four briefs (general advice, the owner's words only, the ratings only, both), mixed on one screen without labels. About 40 designs per brief shows a gap of 30 points. Choosing: give a judge the notes for drafts made *without* them as well. Similar gaps are known for text and for simulated music listeners.

## 3. Training on taste (later)

Use confirmed rules as the reward (the score that training tries to raise) for an open model. An earlier plan for small flat designs, with public data sets and costs, is in [EARLIER.md](EARLIER.md). Train only on human-made or licensed material. **The monsters and verdicts here were made by Claude: use them for testing, not for training a model.** Public ratings that keep track of who voted: `bethgelab/PAMELA` (CC BY 4.0) and `purvanshi/TASTE` (MIT) on Hugging Face.

## Towards a paper

| Goal | Needs |
|---|---|
| Workshop, one-person case study | A "go" from the deciding week and the making test |
| Conference | About 8 to 12 people, judges from a second company, and proof that one person's rules fail for another. An ethics check before recruiting anyone |

Venues as seen on 26 December 2026. Check them again.
- [SciEval at ICLR 2027](https://science-of-eval.github.io/): accepted workshop, deadline 1 February 2027.
- [MMJudge at ICLR 2027](https://mmjudge-workshop.github.io/): closer in topic, four- or eight-page papers, late January, but the site still said "proposal submitted".

## Dropped, with the reason

- *A judge that votes only where it has earned trust.* Published: [Trust or Escalate](https://arxiv.org/abs/2407.18370), [SCOPE](https://arxiv.org/abs/2602.13110).
- *A judge that stays silent when unsure.* Its confidence said nothing about being right here.
- *"The notes had nothing left to say about drafts made with them."* The coding check contradicts it.
- *"AI judges like decoration" and "pick the best of many drafts".* Weak or already published.
