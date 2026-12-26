# What to do next

**Everything on this page is proposed. Nothing here has been run, except the switch demo in the README.**

## 1. A judge that only uses confirmed rules (the lead idea)

A rule can look right only because it travels with something else. Does the owner like the open shell, or the light inside it? Ordinary picks cannot tell. A monster that is a script can.

1. **Guess.** An AI reads the owner's picks and writes one short rule, and names its strongest rival cause.
2. **Switch.** The script turns only that part on and off, on many monsters from several decks. Half the pairs add the part to a design without it, half remove it from a design that has it.
3. **Tap.** The owner picks blind: 20 pairs per rule, sides shuffled, decoy pairs mixed in, forced choice.
4. **Keep or drop.** 15 of 20 keeps the rule. Only kept rules may judge, guide the maker, or later reward a model.

**The claim to test** is not "a better judge". It is: *do rules the owner confirmed make better monsters than rules that only looked good?*

### The deciding week

| Step | What |
|---|---|
| Owner | About 130 taps: the 31 old pairs again, plus 20 switch pairs for each of five rules. Then a plain yes or no to each written rule |
| AI | Picks on the same switch pairs without seeing the owner's taps |
| **Go** | At least two rules get a different verdict from the owner's blind taps than from the AI, or from the owner's own yes or no |
| **Stop** | All three agree. Then the cheap way is good enough and there is no method paper |

Then the making test: the same brief with the rule and with a dummy rule of equal length, for the disputed rules first.

### Sample sizes (`power.py`)

- Pure luck keeps a rule in 2% of trials. A rule the owner follows 80% of the time is kept in 80%, one followed 70% of the time in only 42%.
- An owner who repeats only 60% of their picks would make a rule that is true for 90% of designs pass in about a third of trials. **So measure repeat picks first.**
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

Use confirmed rules as the reward for an open model. Train only on human-made or licensed material. **The monsters and verdicts here were made by Claude: use them for testing, not for training a model.** Public ratings that keep track of who voted: `bethgelab/PAMELA` (CC BY 4.0) and `purvanshi/TASTE` (MIT) on Hugging Face.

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
