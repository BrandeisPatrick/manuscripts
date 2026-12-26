"""Recompute the counts in data/ratings_summary.json from the owner's individual ratings, which are not in this repository.

    python ratings.py <folder>

The folder holds three exports of the vote page's collections, votes.json, pairs.json and fresh.json: lists of {id, updatedAt, data}.
votes:  id = monster, data.v = cool | meh | creepy
pairs:  id = monster-round. Rounds 1 to 5 show old against new: data.old is the side of the old one, data.v the side picked, none = both meh.
        Round 6 shows two different monsters and is not used here.
        Rounds d1 to d5 show two drafts: data.old holds the two draft letters, side a first; same = both cool.
fresh:  id = monster-round, data.v = cool | meh, data.how = deck when a whole deck was shown and only the ones NOT cool were tapped."""
import json
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

# Designs from the general advice that were shown again in the later round, at most with another camera frame. They are repeats and no
# designs made with the notes. Found by comparing the pictures. The Mythos history shows that every other design shown later was changed
# after the notes were written.
REPEATS = {'geodrun', 'glacendra', 'grandslam', 'kasaguro', 'kondorath', 'nodurath', 'pavorion', 'sandwyrm', 'trefyrn', 'tricoryx',
           'taraxleon', 'torteron', 'confectra'}
RENAMED = {'goalgrim': 'bullmitt', 'helikar': 'bullmitt', 'vellumyr': 'leafgnaw'}  # new name, and the disliked monster it replaced (Mythos deck notes)
REWORKED = {'verdantis'}  # the same idea from the general advice, touched up later: neither a repeat nor a new design
folder = Path(sys.argv[1]); load = lambda n: json.loads((folder / f'{n}.json').read_text())
when = lambda r: datetime.fromisoformat(r['updatedAt'].replace('Z', '+00:00')).timestamp()
votes, pairs, fresh = load('votes'), load('pairs'), sorted(load('fresh'), key=when); out = {}

out['first_ratings'] = dict(Counter(r['data']['v'] for r in votes)); t = sorted(map(when, votes)); gaps = sorted(b - a for a, b in zip(t, t[1:]))
out['median_seconds_per_first_rating'] = round(gaps[len(gaps) // 2], 2)
general = {}
for r in pairs:
    m = re.match(r'(.+)-[1-5]$', r['id']); v, old = r['data']['v'], r['data']['old']
    if m: general[RENAMED.get(m[1], m[1])] = 'both meh' if v == 'none' else 'old won' if v == old else 'new won'
out['general_advice'] = dict(Counter(general.values()), total=len(general))
notes, again = {}, {}
for r in fresh:
    s, n = r['id'].rsplit('-', 1); s = RENAMED.get(s, s)
    if n == '10' and s in REWORKED: continue
    if n == '10' and s in REPEATS: again[s] = r['data']['v']
    else: notes.setdefault(s, (r['data']['v'], r['data'].get('how', 'single')))
out['taste_notes_first_showing'] = dict(Counter(v for v, _ in notes.values()), total=len(notes), by_screen={f'{h} {v}': n for (v, h), n in sorted(Counter(notes.values()).items())})
first = {r['id']: r['data']['v'] for r in votes}; disliked = lambda s: first.get(s) in ('meh', 'creepy')
old = [v for s, v in general.items() if disliked(s)]; new = [v for s, (v, _) in notes.items() if disliked(s)]
out['only_monsters_disliked_before'] = dict(general_advice_new_won=old.count('new won'), general_advice_total=len(old), taste_notes_cool=new.count('cool'), taste_notes_total=len(new))
failed = [s for s, v in general.items() if v == 'both meh']; redo = [notes[s][0] for s in failed if s in notes]
out['failed_with_general_advice'] = dict(total=len(failed), remade_with_notes=len(redo), then_cool=redo.count('cool'))
out['same_design_judged_twice'] = dict(total=len(again), verdict_changed=sum((general[s] == 'new won') != (v == 'cool') for s, v in again.items()))
drafts = [r['data']['v'] for r in pairs if re.search(r'-d\d$', r['id'])]
out['draft_pairs'] = dict(total=len(drafts), one_picked=sum(v in ('a', 'b') for v in drafts), both_meh=drafts.count('none'), both_cool=drafts.count('same'))

deck = json.loads((Path(__file__).parent / 'data/decks.json').read_text()); rows = [(deck[r['id']], r['data']['v'] == 'cool') for r in votes]
def share(rows):
    by = defaultdict(list); [by[d].append(c) for d, c in rows]; m = sum(c for _, c in rows) / len(rows)
    return sum(len(v) * (sum(v) / len(v) - m) ** 2 for v in by.values()) / (len(rows) * m * (1 - m)), len(by)
s0, n = share(rows); rng = random.Random(7); c = [c for _, c in rows]; hits = 0
for _ in range(5000):
    rng.shuffle(c); hits += share([(d, q) for (d, _), q in zip(rows, c)])[0] >= s0
out['deck_explains'] = dict(share_of_variation=round(s0, 3), expected_by_chance=round((n - 1) / (len(rows) - 1), 3), permutation_p=round((hits + 1) / 5001, 4), decks=n)
print(json.dumps(out, indent=1))
