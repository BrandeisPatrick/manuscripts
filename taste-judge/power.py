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
    """The deciding week of NEXT.md. rules: (how often the owner picks the predicted side, the same for the AI, whether the owner said yes).
    Returns the share of trials in which: go | only the AI fails | no rule is kept."""
    seen = {(0, 0, 0): 1.}
    for owner, ai, yes in rules:
        now = {}
        for i, a in enumerate(B(owner)):
            for j, b in enumerate(B(ai)):
                one = max(i, j) >= 15 and min(i, j) <= 10 and abs(i - j) >= 7
                for s, q in seen.items():
                    t = (s[0] | one, s[1] | (i <= 10 if yes else i >= 15), s[2] | (i >= 15)); now[t] = now.get(t, 0) + a * b * q
        seen = now
    return tuple(round(x, 2) for x in (seen.get((1, 1, 1), 0), seen.get((1, 0, 1), 0), sum(q for s, q in seen.items() if not s[2])))


def earlier(owner, ai):
    """The first version of the go rule: two or more of five verdicts (15 of 20 or not) differ."""
    d = sum(a * b * ((i >= 15) != (j >= 15)) for i, a in enumerate(B(owner)) for j, b in enumerate(B(ai))); return round(1 - (1 - d) ** 5 - 5 * d * (1 - d) ** 4, 2)


Y, N = True, False
print('EXACT. The deciding week with five rules: (go, only the AI fails, no rule kept)')
print('   no difference, owner and AI both pick the predicted side this often, yes to all:', {p: week([(p, p, Y)] * 5) for p in (.5, .6, .7, .75, .8, .9)})
print('   the same, no to all:', {p: week([(p, p, N)] * 5) for p in (.6, .65, .7, .8)})
print('   same direction, but the AI is steadier (AI 95%), owner:', {p: week([(p, .95, Y)] * 5) for p in (.6, .65, .7, .75)})
print('   owner taps at random, AI 80%:', week([(.5, .8, Y)] * 5), ' AI 95%:', week([(.5, .95, Y)] * 5))
print('   real difference, owner 80% on three rules and 40% on two, AI 80%, yes to all:', week([(.8, .8, Y)] * 3 + [(.4, .8, Y)] * 2),
      ' no to one of the two:', week([(.8, .8, Y)] * 3 + [(.4, .8, Y), (.4, .8, N)]))
print('   the same with 50% on two:', week([(.8, .8, Y)] * 3 + [(.5, .8, Y)] * 2), ' no to one of them:', week([(.8, .8, Y)] * 3 + [(.5, .8, Y), (.5, .8, N)]))
print('   four rules left, two and two at 40%:', week([(.8, .8, Y)] * 2 + [(.4, .8, Y)] * 2), ' three and one:', week([(.8, .8, Y)] * 3 + [(.4, .8, Y)]))
print('   earlier go rule, no difference:', {p: earlier(p, p) for p in (.6, .7, .72, .75, .8)}, ' random owner:', earlier(.5, .8))
print('EXACT. Repeat test, 21 of 31 the same. Passed if the owner repeats this often:', {r: round(tail(31, 21, r), 2) for r in (.5, .6, .7, .75, .8, .9)})
print('EXACT. Check pairs, 8 of 10 right. Random tapping passes one try in', round(tail(10, 8, .5), 3), 'and one of two tries in', round(1 - (1 - tail(10, 8, .5)) ** 2, 3))
print('EXACT. Originals picked in 41 to 59 of 100 pairs by luck:', round(tail(100, 41, .5) - tail(100, 60, .5), 2), ' at least one of five rules kept by luck:', round(1 - (1 - tail(20, 15, .5)) ** 5, 2))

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
