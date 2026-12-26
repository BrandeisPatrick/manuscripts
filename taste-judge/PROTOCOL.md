# Protocol of the blind judge test

## The plan, as written before any judge ran

*Pilot, written before any judge ran.*

Items: the 31 draft pairs (two different ideas for the same monster) where the owner picked one. The 8 "both meh" and 3 "both cool" are left out of accuracy.
Judges: fresh agents, blind to picks. Three kinds of knowledge: NONE; BOOK (the written taste book as it stood at 15:44, before the picks at 16:06); EXAMPLES (pictures of the owner's 139 rated new monsters, no words).
Each kind runs twice, second time with left/right swapped and pairs in another order (6 agents).
Primary: share of 31 picks matched (average over the two orders), against 50%.
Secondary: (1) same answer in both orders -> more accurate? (2) stated confidence, top half vs bottom half; (3) do the three kinds agree with each other more than with the owner?
31 items: only effects of roughly 25 points or more are visible. Exploratory. No re-runs to improve a number.
Open scorers (LAION aesthetic, PickScore) on the same 31 and on the 206 first votes: AUC against cool.

## What was done

- Six fresh AI agents, two for each kind of knowledge. The second agent of a kind saw the sides swapped and the pairs in another order (`shown` in `data/pairs.json`: position and left draft for each order).
- Sheets of up to four pairs, both pictures on the same grey ground.
- An audit of the agents' file access showed that each opened only its own folder.
- The taste notes were the first 72 lines of `blender/decks/_JUDGE.md` in Mythos at commit `27d2f19b9312148363b22635868aba798b88cbdc`, without the pointer to a picture in line 3. The rest of that file was removed: scores of earlier judges, the list of drafts, and a section on the Puppet deck with one more remark of the owner. So the judges got slightly less than the makers had.
- "Examples" were contact sheets of the 139 later ratings, cool and not cool, without words.

**Departures from the plan.** None in the judges. The plan named two open scorers; CLIP was added as a third. The coding check below was thought of after the results.

### Prompt (file paths shortened)

> You are a blind judge in a small research pilot. One person (the owner of a card game with 3D monsters) was shown two drafts of the same monster side by side and tapped the one that is cooler to them. Predict which one they tapped, for 31 pairs.
>
> Folder: … View sheet1.png to sheet8.png with the Read tool. Each sheet has up to four pairs, labelled "Pair N: LEFT" and "RIGHT".
>
> *Nothing:* You have no other information about this person: judge by your own eye what they would call cooler.
> *Notes:* First read book.md there: a written summary of this person's taste, made from about 360 of their earlier answers. … Predict with the help of the book.
> *Examples:* First view ex_cool1.png and ex_cool2.png (monsters this person called cool) and ex_notcool1.png (monsters this person called not cool), and form your own idea of their taste.
>
> Rules: use ONLY the files in that folder. Do not open, list or search any other file, folder, repository or web page (answers exist elsewhere and would spoil the pilot). Judge each pair separately. Do not try to balance left and right.
>
> For every pair give: pick ("L" or "R") and conf, your honest chance in percent that this person tapped that one (50 = pure guess, 100 = certain). Use the whole range honestly.

## The coding check, added afterwards

Two fresh AI agents, who saw neither the picks nor each other, marked each of the 62 drafts on seven rules taken from the notes: 1 met, 0 not met, −1 does not apply or cannot tell. Each picture was judged on its own.

| Key | Rule given to the coders |
|---|---|
| `whole` | it is ONE thing, completely (a whole dragon, a whole ship). No mixture of two things, nothing merely stuck on. |
| `noface` | if it is an object (vehicle, food, clock, building, ball, plant pot...): no eyes, eye slits, mouth, legs or arms. If it is a person or an animal: -1. |
| `danger` | it has one danger of its own that you can say in five words. |
| `line` | one clear, large outline or one long sweeping line; not blocks and boxes, not a person standing straight with arms at the sides. |
| `accent` | dark, calm or natural colours with one warm or glowing accent. |
| `few` | few parts; not busy, no many small props, no loose pieces. |
| `nottoy` | it does not look like a toy, mascot, doll or cartoon. |

The coders agree well (kappa 0.62 to 0.96, where 0 is chance and 1 is perfect). They are two runs of the same model, so this shows that the rules can be applied the same way twice, not that people would apply them so.
