"""Recompute the blind judge test, the coding check the open scorers and the leads from data/. Standard library only: python analyse.py"""
import json
import random
from math import comb
from pathlib import Path

PAIRS = json.loads((Path(__file__).parent / 'data/pairs.json').read_text())
RULES = {'whole': 'One whole thing', 'noface': 'No face on objects', 'danger': 'A danger of its own', 'line': 'One clear outline',
         'accent': 'One glowing accent', 'few': 'Few parts', 'nottoy': 'Not toy-like'}
KINDS = ['nothing', 'notes', 'examples']


def tail(n, k):
    return sum(comb(n, i) for i in range(k, n + 1)) / 2 ** n


def judges():
    print('BLIND JUDGES, 31 pairs in two orders')
    for kind in KINDS:
        right = [[p['judges'][kind][r]['pick'] == p['owner'] for p in PAIRS] for r in (0, 1)]
        same = [p for p in PAIRS if p['judges'][kind][0]['pick'] == p['judges'][kind][1]['pick']]
        print(f"  {kind:9} order 1 {sum(right[0])}/31, order 2 {sum(right[1])}/31, together {sum(map(sum, right))}/62;"
              f" same pick in both orders {len(same)}, of those right {sum(p['judges'][kind][0]['pick'] == p['owner'] for p in same)}")
    rows = [(j['confidence'], j['pick'] == p['owner']) for kind in KINDS for p in PAIRS for j in p['judges'][kind]]
    print('  mean stated confidence', round(sum(c for c, _ in rows) / len(rows), 1), 'actually right', round(100 * sum(r for _, r in rows) / len(rows), 1))
    top = low = 0
    for kind in KINDS:
        z = sorted(((p['judges'][kind][r]['confidence'], p['judges'][kind][r]['pick'] == p['owner']) for p in PAIRS for r in (0, 1)), key=lambda t: -t[0])
        top += sum(r for _, r in z[:31]); low += sum(r for _, r in z[31:])
    print(f'  surest half {top}/93, least sure half {low}/93')
    picks = {p['monster']: [p['judges'][k][r]['pick'] for k in KINDS for r in (0, 1)] for p in PAIRS}
    una = [p for p in PAIRS if len(set(picks[p['monster']])) == 1]
    print(f"  all six agree on {len(una)}, right on {sum(picks[p['monster']][0] == p['owner'] for p in una)};"
          f" wrong on: {', '.join(p['monster'] for p in una if picks[p['monster']][0] != p['owner'])}")

    def rates(sample):
        jj = [picks[p['monster']][a] == picks[p['monster']][b] for p in sample for a in range(6) for b in range(a + 1, 6) if a // 2 != b // 2]
        jo = [x == p['owner'] for p in sample for x in picks[p['monster']]]
        return sum(jj) / len(jj), sum(jo) / len(jo)
    rng = random.Random(3); boot = [rates([rng.choice(PAIRS) for _ in PAIRS]) for _ in range(5000)]
    ci = lambda x: '-'.join(f'{100 * q:.0f}' for q in (sorted(x)[125], sorted(x)[4874])); a, b = rates(PAIRS)
    print(f'  judges with different knowledge agree {100 * a:.0f}% ({ci([q[0] for q in boot])}), with the owner {100 * b:.0f}% ({ci([q[1] for q in boot])})')
    print('  luck alone gives 10 to 21 of 31 in', round(100 * (1 - 2 * tail(31, 22)), 1), 'percent of cases')


def diff(code, rule):
    (_, x), (_, y) = sorted(code.items()); a, b = x[rule], y[rule]
    return 0 if -1 in (a, b) else a - b          # above 0: the draft with the earlier letter fits the rule better


def coding():
    print('CODING CHECK: do the written notes still separate the two drafts?')
    first = lambda p: min(p['codes'][0])
    for c in (0, 1):
        net = [(sum(diff(p['codes'][c], r) for r in RULES), p) for p in PAIRS]; dec = [(n, p) for n, p in net if n]
        print(f"  coder {c + 1}: some note separates {sum(any(diff(p['codes'][c], r) for r in RULES) for p in PAIRS)}/31;"
              f" the notes together prefer a draft in {len(dec)}, the owner picked it in {sum((n > 0) == (p['owner'] == first(p)) for n, p in dec)}")
    print('  per rule, only pairs where both coders separate the drafts the same way (owner picked the better fit / pairs):')
    for r, name in RULES.items():
        z = [(diff(p['codes'][0], r), p) for p in PAIRS if diff(p['codes'][0], r) and diff(p['codes'][0], r) == diff(p['codes'][1], r)]
        x = [(p['codes'][0][d][r], p['codes'][1][d][r]) for p in PAIRS for d in p['codes'][0]]; x = [t for t in x if -1 not in t]
        po = sum(a == b for a, b in x) / len(x); u, v = (sum(t[i] for t in x) / len(x) for i in (0, 1)); pe = u * v + (1 - u) * (1 - v)
        print(f"    {name:20} {sum((n > 0) == (p['owner'] == first(p)) for n, p in z)}/{len(z)}   coder agreement {po:.2f}, kappa {(po - pe) / (1 - pe):.2f}")


def scorers():
    print('OPEN SCORERS on the 31 pairs')
    for s in ('pickscore', 'clip', 'laion'):
        print(f"  {s:9} {sum(max(p['scorers'][s], key=p['scorers'][s].get) == p['owner'] for p in PAIRS)}/31")


def leads():
    print('LEADS read off the same picks, two codings each (owner picked the favoured draft / pairs that differ)')
    own = {p['monster']: p['owner'] for p in PAIRS}
    for name, codings in json.loads((Path(__file__).parent / 'data/leads.json').read_text())['patterns'].items():
        print(f"  {name}: {' and '.join(f'{sum(own[m] == d for m, d in c.items())}/{len(c)}' for c in codings)}")


if __name__ == '__main__':
    judges(); coding(); scorers(); leads()
