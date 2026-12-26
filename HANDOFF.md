# Handoff

Written 26 December 2026 for whoever continues here with only the repository to go on. Read [AGENTS.md](AGENTS.md) first: it holds the owner's rules for this repository, which is public.

## What exists

| Folder | State | Next step known to us |
|---|---|---|
| [post-training/](post-training/) | Working paper with PDF, sources and rebuild steps. Not touched in this round | By its own account the new probe is untested on matched training interventions, and no verified training histories exist for Opus |
| [openbench/](openbench/) | Working paper with PDF, sources and rebuild steps. Not touched in this round | None recorded here. The source replies are private |
| [taste-judge/](taste-judge/) | **Unfinished study notes, paused.** Data, scripts and findings, no manuscript | The owner decides about the deciding week, see below |

Experiments for the two papers live in the [OpenBench repository](https://github.com/BrandeisPatrick/openbench); each paper's README pins the commits.

## Branches

- **`main`** at `237893d` holds the two papers.
- **`bp/wizardly-albattani-rwp2s4`** is current for the taste study. It is `main` plus `taste-judge/`, this file and an entry in the root README. It changes nothing in the two papers. No pull request is open. See it with `git diff --stat origin/main...origin/bp/wizardly-albattani-rwp2s4`.

## Taste study in one minute

**Found.** Designs made from written notes on the owner's taste were liked more often than redesigns from general advice (81 of 123 against 9 of 34). The same notes gave a blind AI judge no edge in choosing between two drafts (33 of 62 against 31 of 62 without them). Two blind coders showed that the notes do favour a draft in most pairs, just not the one the owner picks (12 of 23 and 12 of 24).

**Not found.** That the notes *caused* the better designs: there was no control and the questions differed. That judges can never do it: 31 pairs cannot rule out about two thirds right. Which notes are wrong. How steady the owner's own picks are. Anything about other people.

**Proposed, not built.** A judge that may only use rules the owner has confirmed on pairs where a Blender script changes one part. Only a four-picture demo of the switch exists.

Details: [findings and limits](taste-judge/README.md) · [plan and directions](taste-judge/NEXT.md) · [protocol](taste-judge/PROTOCOL.md) · [related work](taste-judge/RELATED.md)

## Rerun

```sh
cd taste-judge && python analyse.py     # all judge, coder and scorer numbers, no packages needed
python power.py                         # sample sizes, needs numpy
```

The picture steps and the private export are described in [taste-judge/README.md](taste-judge/README.md#rerun). To rebuild a paper, follow the README in its folder. The papers were not rebuilt for this handoff.

## Decisions waiting on the owner

1. **Run the deciding week?** About 130 taps, roughly ten minutes. Before that someone must build about 100 one-part-changed pairs for five rules and a private page to tap on. Neither exists. The owner has not answered yet, so do not start it unasked.
2. **May the individual ratings be published?** They are kept out as private responses. Without them the "making" counts can be read but not recomputed from this repository.
3. **Where should the study live?** AGENTS.md wants experiments in their own repository. The scripts and data are here only for this handoff.
4. **Merge this branch into `main`?**
5. **Which workshop, if any?** The known deadline is 1 February 2027 (SciEval at ICLR 2027).

## Future directions, in order

1. The confirmed-rules judge, with "do confirmed rules make better designs than rules that only looked good?" as the main result.
2. A short paper on making versus choosing, after a fair repeat of both tests.
3. Training an open model on confirmed rules, with human-made or licensed material only.

## Not in the repository

- The owner's individual ratings and "why" answers. They remain in the data of the owner's private page "Mythos taste test".
- The picture report for the owner, a private page called "Taste research verdict". Its findings are all in `taste-judge/README.md` and `NEXT.md`.
- Internal review notes and full papers downloaded for the literature check.
- The exact model version behind the AI judges and coders.

## Cautions

- The monsters and taste notes come from an unmerged branch of the Mythos repository. The study pins the commit. If that branch is deleted, the pictures may become hard to reach.
- Read the related papers in full before citing them, and search again before claiming anything is new.
