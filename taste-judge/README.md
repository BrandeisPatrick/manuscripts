# Can written taste notes make, or judge, designs one person likes?

**Status: study notes, unfinished and paused (26 December 2026). This is not a paper and has had no academic review rounds.** Everything here is exploratory and comes from one person's votes on one afternoon.

The owner of a 3D card game rated monsters that an AI built as Blender scripts. An AI wrote down what the ratings had in common (the "taste notes") and used the notes to build new monsters. We asked two questions: did the notes help to *make* designs the owner likes, and do they help to *choose* between two drafts?

## What we found

| Question | Result | How far to trust it |
|---|---|---|
| Making | Against the old version, redesigns from general advice won 13 of 38 times (34%). Of the designs made from the taste notes, 78 of 119 were cool (66%). Counting only monsters whose old version the owner had disliked: 8 of 27 (30%) and 76 of 117 (65%). Of 18 monsters where general advice had failed and which were remade with the notes, 14 became cool | A hint. No control group, see the limits below |
| Choosing | On 31 draft pairs a blind AI judge matched the owner in 31 of 62 calls knowing nothing, 33 of 62 with the notes and 29 of 62 with 139 rated pictures | Chance level. Luck alone gives 10 to 21 of 31, so a true accuracy up to about two thirds is not ruled out |
| Confidence | Judges said 63% on average and were right in 50%. The surest half was no better than the rest | Same 31 pairs |
| Agreement | Judges with different knowledge agreed with each other in 79% (70–88) and with the owner in 50% (35–65). All six agreed on 17 pairs and were right on 9 | Known effect, see [RELATED.md](RELATED.md) |
| Why choosing fails | The notes still separated most pairs (25 and 27 of 31 for two blind coders), but the draft they favoured was the owner's pick in only 12 of 23 and 12 of 24 | Not planned in advance. Some notes may be wrong. The counts per note are too small to say which |
| Earlier judges, one design at a time | The Mythos notes report 33 and 32 of 40 right for "cool or not". Always saying "cool" gives 27, knowing only the deck 30 | Not our test and not rechecked. It fits: good at weak decks, little better than a guess inside one |
| Open scorers | Three public models that score pictures: PickScore 19, CLIP 15, LAION aesthetic 13 of 31. Scoring the public image files instead gave 18, 17 and 14 | All within luck. On the 206 first and 139 later ratings they ranked cool above not cool in 46 to 52% of comparisons, and 50% is a guess |
| The owner's own steadiness | Thirteen designs were judged twice, with different questions; five verdicts changed | Nobody has yet asked the *same* question twice |
| Group shortcut | Which deck a monster belongs to explains 43% of the variation in the first ratings (11% expected by chance) | Any judge must beat "know only the deck", not just 50% |

**Two corrections to remember.** Early counts gave general advice 9 of 34 and the taste notes first 88 of 133, then 81 of 123. Both were wrong. Four comparisons of general-advice designs were overlooked, all won by the new version, and 14 designs counted for the notes came from general advice: 13 were shown again and one was only touched up. The Mythos history shows that the scripts and pictures of the remaining 119 were all changed after the notes were written.

## Why this does not show that the notes caused the gain

- The questions differed. General advice was tested as old against new. Later designs were mostly shown a deck at a time, and anything not tapped counted as cool (66 of 101 there, 12 of 18 one at a time).
- The notes came later, and held a few remarks the owner had made in words (three quoted, one about deck colours), not only what the ratings showed. The general advice also began with a short remark of the owner.
- Ten of the 38 general-advice redesigns replaced monsters the owner had already called cool, so the new version had to beat a liked one. The split by the old verdict above allows for that.
- Some general-advice redesigns were light touch-ups. One tank only got yellow trim.
- One owner, one AI model family that both made and judged the monsters, one afternoon.
- All 31 draft pairs are for monsters whose previous version the owner had rejected. In one pair (trefyrn) draft A was an earlier design, not one made with the notes.

## The idea worth building

A judge that may only use rules the owner has confirmed, blind, on pairs where the script changes one part. The plan, the stop rule and the other directions are in **[NEXT.md](NEXT.md)**. Only the picture switch exists so far:

| Shell open, light on | Shell closed, light on | Shell open, light off | Shell closed, light off |
|---|---|---|---|
| ![Armoured shell, open, lit core](switch/open_lit.webp) | ![Shell nearly closed, lit core](switch/shut_lit.webp) | ![Shell open, dark core](switch/open_dark.webp) | ![Shell nearly closed, dark core](switch/shut_dark.webp) |

Two switches in one monster's script, no other edits. The closed shell is wider, so its lettering shifts a little. The owner has not rated these.

## Files

| File | What it is |
|---|---|
| [data/pairs.json](data/pairs.json) | The 31 pairs: owner's pick, all six judge calls with confidence, both coders, three open scorers |
| [data/ratings_summary.json](data/ratings_summary.json) | Counts from the individual ratings |
| [data/leads.json](data/leads.json) | Two patterns read off the picks, coded twice. Leads, not evidence |
| [data/decks.json](data/decks.json) | Which deck each of the 206 monsters belongs to |
| [PROTOCOL.md](PROTOCOL.md) | The plan as written before any judge ran, the prompts and the coding rules |
| [NEXT.md](NEXT.md) · [RELATED.md](RELATED.md) | Proposed study and directions · closest published work |
| [EARLIER.md](EARLIER.md) | An earlier pilot with small flat designs and why its paper plan was dropped |
| `analyse.py` · `ratings.py` · `scorers.py` · `power.py` | See below |
| `switch/` | The patch and four renders of the switch demo, and a patch that renders a monster without paint |

**Not in this repository:** the raw export of the owner's 437 answers (206 first ratings, 139 later ones, 38 old against new, 42 between two drafts, 12 between two other monsters, with times and order) and 12 "why" answers. Only the owner has it. *Most verdicts themselves are already public in Mythos:* which monsters were cool is shown [for the first 206](https://github.com/BrandeisPatrick/mythos/blob/8febb8408def1bd8801c7caba220e5a3fc969775/blender/decks/_taste.webp) and [for 121 later ones](https://github.com/BrandeisPatrick/mythos/blob/8febb8408def1bd8801c7caba220e5a3fc969775/blender/decks/_round3.webp) as pictures, and `_JUDGE.md` names others. The 31 draft picks are here because that file lists them too, together with three picked where both drafts were cool.

## Rerun

```sh
python analyse.py                        # judge and coder numbers, scorer counts 19, 15, 13; standard library only
python power.py                          # sample sizes for NEXT.md, needs numpy
python ratings.py <folder with exports>  # the making counts, needs the owner's private export
```

The second scorer counts (18, 17, 14) come from comparing the output of `scorers.py` with the picks by hand. The 46 to 52% need the owner's export and have no script here. `analyse.py` also prints *kappa*: agreement between the two coders beyond chance, where 0 is chance and 1 is perfect.

The monsters come from the public [Mythos repository](https://github.com/BrandeisPatrick/mythos), commit `8febb8408def1bd8801c7caba220e5a3fc969775`. That commit sits on the branch `bp/confident-ride-y6ram9`, not on main. The drafts are in `blender/decks/draft3`, the owner's winners in `blender/decks/_JUDGE.md`.

```sh
git clone --filter=blob:none --sparse https://github.com/BrandeisPatrick/mythos.git && git -C mythos sparse-checkout set blender   # 90 MB, a full clone needs 7 GB
git -C mythos checkout 8febb8408def1bd8801c7caba220e5a3fc969775
python scorers.py mythos/blender/decks/draft3      # about four minutes on four CPU cores after a download of roughly 5 GB

python3.13 -m venv bv && bv/bin/pip install bpy==5.3.1 numpy pillow
cd mythos && cp blender/decks/trooper_draft3.py blender/decks/switch.py && patch blender/decks/switch.py <this folder>/switch/switch.patch
../bv/bin/python blender/decks/switch.py open_lit --texture=1024 --out=out   # also shut_lit, open_dark, shut_dark
```

The committed renders are cropped and scaled to 420 pixels. The judge calls cannot be repeated exactly: the judges were AI agents in one session, and the model version is not recorded here.
