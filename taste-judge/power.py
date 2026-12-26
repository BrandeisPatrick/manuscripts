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



def week(rules):
    """The deciding week of NEXT.md. rules: (how often the owner picks the predicted side, the same for the AI); the owner said yes to all.
    Returns the share of trials in which 2+ bare verdicts differ (the earlier go rule), and in which the go rule of NEXT.md fires."""
    seen = {(0, 0, 0): 1.}; differ = [1.]
    for owner, ai in rules:
        now = {}; d = 0
        for i, a in enumerate(B(owner)):
            for j, b in enumerate(B(ai)):
                split = (i >= 15) != (j >= 15); d += a * b * split
                for s, q in seen.items():
                    t = (s[0] | (split and abs(i - j) >= 7), s[1] | (i <= 10), s[2] | (i >= 15)); now[t] = now.get(t, 0) + a * b * q
        seen = now; differ = [x * (1 - d) + y * d for x, y in zip(differ + [0], [0] + differ)]
    return round(1 - sum(differ[:2]), 2), round(seen.get((1, 1, 1), 0), 2)


print('EXACT. The deciding week with five rules: (earlier rule says go, present rule says go)')
print('   owner and AI alike, both pick the predicted side this often:', {p: week([(p, p)] * 5) for p in (.5, .6, .7, .75, .8, .9)})
print('   owner taps at random, AI 80%:', week([(.5, .8)] * 5))
print('   owner 80% on three rules and 40% on two, AI 80% on all:', week([(.8, .8)] * 3 + [(.4, .8)] * 2), ' 50% on two:', week([(.8, .8)] * 3 + [(.5, .8)] * 2))
print('EXACT. Repeat test, 21 of 31 the same. Passed if the owner repeats this often:', {r: round(tail(31, 21, r), 2) for r in (.5, .6, .7, .75, .8, .9)})
print('EXACT. Check pairs, 8 of 10 right. Passed by random tapping:', round(tail(10, 8, .5), 3), ' by an owner who is right 95% of the time:', round(tail(10, 8, .95), 2))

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
