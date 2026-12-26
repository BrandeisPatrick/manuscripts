"""Sample sizes for the proposed test in NEXT.md. The first part is exact. The second is a simulation with INVENTED effect sizes: rerun it
once the owner's repeat agreement has been measured. Needs numpy: python power.py"""
from math import comb, sqrt

import numpy as np

tail = lambda n, k, p: sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))
print('EXACT. A rule is kept at 15 of 20 picks. Chance to be kept if the owner truly follows it this often:')
print('  ', {p: round(tail(20, 15, p), 2) for p in (.5, .6, .7, .75, .8, .85, .9)})
print('EXACT. A rule that is true for 90% of designs, seen through an owner who repeats a pick this often:')
for r in (.6, .7, .8, .9):
    e = (1 - sqrt(2 * r - 1)) / 2; p = .9 * (1 - e) + .1 * e; print(f'   repeats {r:.0%}: shows as {p:.0%}, kept in {tail(20, 15, p):.0%} of trials')
print('EXACT. Making test, one new draft with the rule against one without. Smallest win that beats luck (5%, one-sided), and its power:')
for n in (40, 60, 96, 110):
    k = next(k for k in range(n + 1) if tail(n, k, .5) <= .05); print(f'   {n} pairs: {k} wins;', {p: round(tail(n, k, p), 2) for p in (.6, .62, .65, .7)})

B = lambda p: [comb(20, k) * p ** k * (1 - p) ** (20 - k) for k in range(21)]


def go_rule(owner, ai, yes=True, rules=5):
    """Go/stop rule of NEXT.md for five rules alike. Returns: share of trials where 2+ bare verdicts (15 of 20 or not) differ, and where the real Go rule fires."""
    bare = 0; cell = {(0, 0): 0, (0, 1): 0, (1, 0): 0, (1, 1): 0}
    for i, a in enumerate(B(owner)):
        for j, b in enumerate(B(ai)):
            differ = (i >= 15) != (j >= 15); bare += a * b * differ
            cell[int(differ and abs(i - j) >= 7), int(i <= 10 if yes else i >= 15)] += a * b
    no_ai, no_yn, none = cell[0, 0] + cell[0, 1], cell[0, 0] + cell[1, 0], cell[0, 0]
    return round(1 - (1 - bare) ** rules - rules * bare * (1 - bare) ** (rules - 1), 2), round(1 - no_ai ** rules - no_yn ** rules + none ** rules, 2)


print('EXACT. Go rule for five rules. First number: 2+ bare verdicts differ. Second: the rule in NEXT.md fires.')
print('   No real difference, owner and AI both follow every rule this often, owner said yes:', {p: go_rule(p, p) for p in (.6, .7, .75, .8, .9)})
print('   Real difference, owner says yes to all: owner follows 50%, AI 80%:', go_rule(.5, .8), ' owner 40%, AI 80%:', go_rule(.4, .8))

rng = np.random.default_rng(7); sig = lambda z: 1 / (1 + np.exp(-z))


def power(people, rules, briefs, strength=.6, mean=.2, between=.6, person=.6, noise=.45, item=.6, runs=1500):
    """Does a rule's score in the blind trial predict how well it steers new designs? One-sided 5% test on the correlation over rules."""
    crit = {8: 1.94, 12: 1.81, 16: 1.76}[rules]; hit = 0
    for _ in range(runs):
        b = rng.normal(mean, between, rules)[None] + rng.normal(0, person, (people, rules)); trial = b + rng.normal(0, noise, (people, rules))
        win = (rng.random((people, rules, briefs)) < sig(strength * b[:, :, None] + rng.normal(0, item, (rules, briefs))[None])).mean(2)
        r = np.corrcoef(trial.mean(0), win.mean(0))[0, 1]; hit += r * sqrt((rules - 2) / max(1 - r * r, 1e-9)) > crit
    return round(hit / runs, 2)


print('SIMULATED, invented effects. Power to show that the blind trial predicts steering:')
for people, rules, briefs in ((1, 8, 8), (1, 8, 12), (1, 16, 8), (8, 8, 12), (12, 8, 12)):
    print(f'   {people} people, {rules} rules, {briefs} briefs per rule: {power(people, rules, briefs)}')
