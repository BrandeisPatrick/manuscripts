# What to do next

**Everything on this page is proposed. Nothing here has been run, except the switch demo in the README.** The words "rule", "switch pair", "check pair" and "draft pair" are explained in [HANDOFF.md](../HANDOFF.md#words-used-here).

## 1. A judge that only uses confirmed rules (the lead idea)

A rule can look right only because it travels with something else. Does the owner like the dark armour, or the light that usually comes with it? Ordinary picks cannot tell. A monster that is a script can: change one part, keep the rest, and let the owner pick.

**The claim to test** is not "a better judge". It is: *do rules the owner confirmed make better monsters than rules that only looked good?*

Before that, one cheaper question decides whether the method is needed at all: **would something easier give the same verdict on each rule?** There are two easy ways: let an AI pick, or ask the owner whether they agree with the written rule.

### The deciding week

| Step | What | Stop here if |
|---|---|---|
| 1. Freeze | Write a plan of one page: five rules with the predicted side of each, five made up rules, for each rule 20 monsters by name and as many reserves as you can find, in order, and all thresholds below. Lock it as described under [Keeping things hidden](#keeping-things-hidden) | You cannot name 20 monsters for at least three rules |
| 2. First sitting | Build the tapping page first. The owner taps the 31 old draft pairs again, always choosing one. Only after the last pair: a yes or no to the ten written rules in mixed order | The owner repeats fewer than **21 of 31** picks. Then they are too unsteady for verdicts from 20 pairs. Say so and build nothing more |
| 3. Build | 20 switch pairs for each rule (100 pairs, 200 pictures) and ten check pairs | |
| 4. AI picks | Three fresh AI agents pick on the same 110 pairs, each with its own order and sides. The majority counts. Lock the answers | The majority gets fewer than 8 of 10 check pairs right. Look for a mistake in the sheets and run three fresh agents again. If that fails too, there is no result. Report that |
| 5. Second sitting | At least a day after the first: the 110 pairs mixed, then ten of the switch pairs once more with the sides swapped (two for each rule). Always choosing one, not a word about rules | Fewer than **8 of 10** check pairs right. Then the sitting does not count: repeat all of it once on another day and use only the new taps. If that fails too, there is no result. Report that |
| 6. Compare | For each rule: in how many of 20 pairs the owner picked the predicted side, the same for the AI, and the owner's yes or no | |

That is 151 taps and ten yes or no answers in two sittings, roughly ten to fifteen minutes in all.

**Reading one rule**
- *Kept:* the owner picked the predicted side in 15 or more of 20.
- *The AI fails on it:* one of the two, owner or AI, reaches 15, the other stays at 10 or fewer, **and** the counts are at least 7 apart. (Being a little less sure than the other is not a different taste.)
- *Asking fails on it:* the owner said yes but picked the predicted side in 10 or fewer, or said no but picked it in 15 or more.

**Reading the week.** Go from the top. The first row that fits is the answer.

| Result | Meaning |
|---|---|
| No rule is kept | Nothing to build with. Either the rules are wrong, or the edits were visible (see below), or the owner cannot choose steadily when only one part differs. The ten repeated pairs give a hint. Report it |
| The AI fails on a rule and asking fails on a rule (the same or another) | **Go**: do the making test below |
| Only the AI fails | Asking the owner is enough. At most a small note |
| Only asking fails | An AI can stand in for the owner. That is close to [Rubrics on Trial](https://arxiv.org/abs/2607.15092), so no new method |
| Neither fails | **Stop.** The easy ways are good enough |

Two checks can change this answer:
- *Yes to everything.* The made up rules have no pairs. They only show whether the owner agrees with any rule they read. With three or more yes among them, "only the AI fails" becomes **unclear**, because a yes to everything carries no information. The other rows stay as they are, a go included.
- *Visible edits.* Half of the predicted sides are the untouched original (see "Which monsters" below). Count how often the owner, and the AI, picked the original in the 100 pairs. Luck gives 41 to 59. With 60 or more, or 40 or fewer, the edits themselves show, and a count of 10 or fewer from that side says nothing against a rule. Then neither the AI nor asking can fail because of it. If the answer changes without those counts, it is **unclear**.

**The making test, after a go.** A *brief* is the instruction an AI gets to build one monster. Give the same brief twice, once with a kept rule and once with a rule that only looked good: the AI reached 15 or the owner said yes, but the owner picked its side in 10 or fewer. If there is none, use a sentence of equal length about something that does not matter. The owner picks blind between the two. 60 pairs from 60 different monsters, 37 wins beat luck. The result holds for these two rules, not for confirmed rules in general. Giving a rule to the maker like this is called *steering*.

### How to build it

**Five rules.** Suggestions with their predicted side, all from the taste notes. None is confirmed.

| Rule | The owner should pick |
|---|---|
| One glowing light | the version with the light |
| Dark, calm body colours | the dark version, not the bright one |
| No face on things (vehicles, food, tools) | the version without a face |
| Few, bold parts | the version without loose small parts |
| One weapon-like part of its own (blade, horn, spike) | the version with it |

A made up rule must sound just as likely and have no support in the ratings or notes, for example "a monster that looks to the left is cooler". The tempting rule "a shell that opens round a light" is left out: only one to three of the old monsters have such a shell, and closing it also hides the light, so it cannot separate the two.

**Which monsters.** Take them from Mythos as it was **before the taste notes existed**, commit [`f023ebfb`](https://github.com/BrandeisPatrick/mythos/tree/f023ebfb8409161ac3d65e8757bd68d8c421ad90/blender). Later versions were partly built to follow the notes. This gets the 337 scripts and all card pictures (about 300 MB, not the 7 GB of a full clone). Run it in the folder that also holds `manuscripts`, and skip the first line if `mythos` is already there from the README:

```sh
git clone --filter=blob:none --sparse https://github.com/BrandeisPatrick/mythos.git && git -C mythos sparse-checkout set blender
git -C mythos worktree add ../mythos-old f023ebfb8409161ac3d65e8757bd68d8c421ad90
git -C mythos-old sparse-checkout set --no-cone '/blender/' '/assets/monsters/*/*_art.png'
```

Look through the pictures (`assets/monsters/<name>/<name>_art.png`) **before you freeze the plan** and write down 20 different monsters for each rule: ten that have the part, ten that do not, from at least five decks. Use no monster more than three times over all rules. If a rule does not get 20, choose another rule now. "No face on things" is the tight one: on a first look only about ten things have no face, most of them in the Starship deck.

In ten pairs the script adds the part, in ten it removes it. So the original is the predicted side in half of the pairs, and "the owner likes untouched pictures" cannot look like a rule. Report the adding and the removing pairs of each rule separately.

**The switch.** Read [the guide to the monster scripts](https://github.com/BrandeisPatrick/mythos/blob/f023ebfb8409161ac3d65e8757bd68d8c421ad90/blender/README.md) first. All 100 pairs come from the files in `blender/monsters`. Let an environment variable decide in your copy of the script, for example `ON = os.environ.get('SWITCH') == 'on'` and later `horn=.6 if ON else 0`. Write each version to its own folder:

```sh
python3.13 -m venv bv && bv/bin/pip install bpy==5.3.1 numpy pillow      # once, beside mythos-old; skip it if bv exists
cd mythos-old
SWITCH=on  ../bv/bin/python blender/monsters/pavisard.py --texture=1024 --out=out/on      # picture: out/on/pavisard_art.png
SWITCH=off ../bv/bin/python blender/monsters/pavisard.py --texture=1024 --out=out/off     # the same picture until you edit the script
```

Pose, camera and everything else stay the same. **The edits are the real work:** each of the 100 pairs needs its own small change to a script. Try one rule on three monsters before you promise a date. Work in a copy, do not push to Mythos. [switch/switch.patch](switch/switch.patch) shows two switches in another kind of script, a draft that only makes a still picture.

**Pictures.** 20 to 50 seconds each on four CPU cores, so 200 take one to three hours. No graphics card, no fee.

**Is a pair clean?** Show it to a fresh AI agent that does not know the rule and ask what differs. Keep the pair only if the intended part is the one clear difference. That also catches changes nobody can see: in a trial of these commands, removing small helmet horns gave two pictures that looked the same. A side effect that cannot be avoided is allowed if you write it down. Replace unclean pairs from the reserves of the plan, in their order, and write down each replacement with its reason. If a rule runs out of reserves before it has 20, drop it and go on with the others. Do not take a new rule now: it is not in the frozen plan and has no yes or no. With fewer than three rules left, stop and tell the owner.

**Check pairs.** The finished picture against the same monster without paint. The finished one is the right answer. Apply [switch/grey.patch](switch/grey.patch) in `mythos-old` with `patch -p1`, then run a script with `GREY=1` in front.

**AI picks.** Use the "nothing" prompt of [PROTOCOL.md](PROTOCOL.md) with the new number of pairs and sheets. Write down the exact model and the date; last time nobody did. Lock the answers before the second sitting.

**The tapping page.** The same page serves both sittings. It must work on a phone, show two pictures of equal size on the same ground, shuffle order and sides, save every tap (pair, side, pick, milliseconds), go on where the owner stopped, and show no result at the end. In the first sitting ten screens follow with one rule each and the buttons Yes and No, and no way back to the pairs. Give the pictures random names, because names like `light_on` give the rule away. The old pairs are in [`blender/decks/draft3`](https://github.com/BrandeisPatrick/mythos/tree/8febb8408def1bd8801c7caba220e5a3fc969775/blender/decks/draft3) as `<monster>_<letter>.webp`; [data/pairs.json](data/pairs.json) says which two letters belong together. [The question page in Mythos](https://github.com/BrandeisPatrick/mythos/blob/440593fe7f1e87589a4367a159e7f166145587ef/docs/plans/paused/ask_page.html) is a working start for layout and saving. Take out its own 15 questions, the "None of these" and "Skip" buttons and the captions. It saves into the database of a private Claude page. If you cannot make one, build a single file the owner opens on their own device, with a button that exports the answers. Do not put it on a public address.

**Results.** Put the counts for each rule into the repository. The single taps are private until the owner says otherwise.

### Keeping things hidden

The owner can read the repository, and your own machine may be gone by the second sitting. So put the plan, then the key from picture names to rules and sides, then the AI answers, each into an encrypted archive and commit it with its SHA-256 sum (a fingerprint that later proves nothing was changed):

```sh
tar cz plan.md | openssl enc -aes-256-cbc -pbkdf2 -out plan.enc && sha256sum plan.md > plan.sha256      # asks for a password
openssl enc -d -aes-256-cbc -pbkdf2 -in plan.enc | tar xz                                               # opens it again
```

Give the owner the password to keep and ask them to open nothing before the last sitting. Commit the plain files afterwards. The suggested rules above and in the taste notes were public all along, with their sides. So ask the owner not to read this page until the week is over, invent your own made up rules, and report this as a limit: the lock hides the choice of rules, the made up ones, the monsters and the AI answers, not the suggestions.

### Sample sizes (`power.py`)

*Power* is the chance that a test finds an effect that is really there.

- Pure luck keeps a given rule in 2% of trials, and at least one of five in 10%. A rule the owner follows 80% of the time is kept in 80%, one followed 70% of the time in only 42%.
- An owner who repeats only 60% of their picks would make a rule that is true for 90% of designs pass in about a third of trials. Hence the repeat test comes first. Random tapping passes it in 4% of cases, an owner who repeats 60% of picks in 25%, 70% in 69%, 75% in 87%, 80% in 97%. It stops most unsteady owners, not all.
- Check pairs: random tapping gets 8 of 10 in 5% of cases, and in 11% over two tries.
- **A real difference is found:** go in 86% of trials if the owner follows three rules 80% of the time and two rules 40%, says yes to all five, and the AI follows all five 80%. In 61% if the two are followed half of the time. If the owner says no to one of the two, 78% and 46%.
- **A false go:** at most 9% if owner and AI have the same taste and are equally steady, 8 to 10% if the owner taps at random (AI at 80 to 95%). The weak spot is an owner who leans the same way as the AI but only a little (60 to 65% of pairs) while the AI is nearly certain (95%): up to about a third. So always print the counts beside the verdict.
- These numbers leave out the check for visible edits. Luck alone sets it off in at most 6% of weeks for the owner, and the same for the AI.
- With four rules left, go is found in 63% to 83% instead of 86%.
- Making test: 60 pairs detect a 70% win rate with 94% power, but a 62% win rate with only 58%.
- With invented effect sizes, eight people instead of one raise the power to show "the trial predicts the making" from about 45% to about 82%.

*An earlier version of this page said go when two of five verdicts differed. That happens in up to 81% of trials with no real difference, and in 99% if the owner taps at random against a steady AI.*

### Traps already found

- **The repeat test can be passed by memory.** All 31 winners were built into the game from 16:16 on the same day, minutes after the picks. The owner may simply recognise them. Only a failure tells something. A pass does not prove that picks on switch pairs are steady; that is what the ten repeated pairs at the end are for.
- The old draft pairs allowed "both" as an answer, the repeat does not. Only the 31 pairs with a clear pick are repeated.
- Never score the judge on a pair that contains a design steered by the same rule. That counts the making result twice.
- The old picks are no evidence for patterns that were read off them. The shell pattern fits 10 of 12 and 9 of 9 pairs in two codings, "the shape is the weapon" 3 of 3 and 5 of 11 ([data/leads.json](data/leads.json)).
- The notes in Mythos were edited after the owner's picks between drafts. For any group that uses "the notes as they were", take commit [`27d2f19b`](https://github.com/BrandeisPatrick/mythos/blob/27d2f19b9312148363b22635868aba798b88cbdc/blender/decks/_JUDGE.md).
- The owner has read the ten rules a day before the second sitting. That cannot be avoided if we want their yes or no. Report it as a limit.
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
