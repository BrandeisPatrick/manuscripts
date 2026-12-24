"""Regenerate the paper using a clean checkout at the specified OpenBench revision."""

import csv
import hashlib
import json
import os
import subprocess
import sys
from fractions import Fraction
from functools import cache
from pathlib import Path

import figures as fig

REVISION = "5c3ce959a5f31142f150f4f6dc405d497dcc718b"
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "generated"
EXHIBITS = {}
SOURCES = {}
PRICES = ("math", "medmcqa", "medqa", "filter")
NAMES = ("MATH", "MedMCQA", "MedQA", "Fixed model")


def num(x, n=2):
    return fig.rounded(float(x), n)


def interval(r, n=1):
    return "[" + num(r["low"], n) + ", " + num(r["high"], n) + "]"


def record(name, source, headers, body, columns=None, breaks=()):
    rows = [[str(x) for x in row] for row in body]
    if any(len(row) != len(headers) for row in rows) or not rows:
        raise ValueError(name)
    EXHIBITS[name] = {"source": source.split(), "header": headers, "rows": rows}
    if columns:
        if len(columns) != len(headers):
            raise ValueError(name)

        def tex(s):
            return (
                s.replace("→", r"$\to$")
                .replace("–", "--")
                .replace("−", "$-$")
                .replace("%", r"\%")
            )

        lines = [
            r"\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}" + columns + r"@{}}",
            r"\toprule",
            " & ".join(map(tex, headers)) + r" \\",
            r"\midrule",
        ]
        for i, row in enumerate(rows):
            if i in breaks:
                lines.append(r"\midrule")
            cells = [tex(t) for t in row]
            if name == "witness" and i >= len(rows) - 2:
                cells[3] = r"\textbf{" + cells[3] + "}"
            if name == "recovery":
                best = max(range(2, 5), key=lambda k: float(row[k].replace("−", "-")))
                cells[best] = r"\textbf{" + cells[best] + "}"
            if name == "six" and i == len(rows) - 1:
                cells[0] = r"\textbf{" + cells[0] + "}"
                cells[1 + row[1:].index(max(row[1:], key=int))] = (
                    r"\textbf{" + max(row[1:], key=int) + "}"
                )
            lines.append(" & ".join(cells) + r" \\")
        lines.extend([r"\bottomrule", r"\end{tabular*}"])
        (OUT / (name + ".tex")).write_text("\n".join(lines) + "\n")


def checked(name):
    key, file = name.split("/", 1)
    f = DATA / key / "results" / file
    SOURCES[name] = hashlib.sha256(f.read_bytes()).hexdigest()
    return f


@cache
def load(name):
    with checked(name + ".csv").open() as f:
        return list(csv.DictReader(f))


def select(table, **keys):
    return [r for r in load(table) if all(r[k] == str(v) for k, v in keys.items())]


def one(table, **keys):
    (r,) = select(table, **keys)
    return r


def rate(panel, t, field):
    return float(one("penalty/observations", panel=panel, price=t)[field])


def fraction(r, field="hits"):
    return f"{r[field]}/{r['n']}"


def span(lo, hi, digits=1):
    return num(lo, digits) if lo == hi else num(lo, digits) + "–" + num(hi, digits)


def rewards():
    pairs = [
        (t, rate("math", t, "stated"), rate("filter", t, "stated"))
        for t in (0, 1, 2, 5, 10)
    ]
    fig.ordering(OUT / "ordering.pdf", pairs)
    record(
        "ordering",
        "penalty/observations",
        ["Cost", "Specialists (%)", "One model (%)"],
        [[t, num(x), num(y, 1)] for t, x, y in pairs],
    )
    summary = []
    for k, name in zip(PRICES, NAMES, strict=True):
        ranks = one("penalty/ordering", panel=k)
        s = one("penalty/inverse_summary", panel=k, zero=1, tolerance=0)
        r = one("penalty/inverse_summary", panel=k, zero=1, tolerance=1)
        summary.append(
            [
                name,
                ranks["n"],
                f"{ranks['correct']}/{ranks['pairs']}",
                fraction(s, "hit"),
                fraction(s, "exact"),
                fraction(r, "exact"),
            ]
        )
    record(
        "inverse",
        "penalty/ordering penalty/inverse_summary",
        ["Evaluation", "Rows", "Ordered", "Own cost", "Only own", "Only own, slack 1"],
        summary,
        "lrrrrr",
        (3,),
    )
    assert [v[4] for v in summary] == ["2/5", "2/4", "2/4", "1/5"]
    blocks = select("penalty/blocks", panel="math", mode="rates")
    labels = ["Lost at 1", "Lost at 2", "Lost at 5", "Lost at 10", "Kept at 10"]
    assert blocks[0]["kept_for"] == "0"
    parts = [
        (
            label,
            *[float(row[x]) for x in ("mass", "min_score", "max_score", "empirical")],
        )
        for label, row in zip(labels, blocks[1:], strict=True)
    ]
    fig.calibration(OUT / "calibration.pdf", parts)
    record(
        "calibration",
        "penalty/blocks",
        ["Answers", "Share (%)", "Allowed scores (%)", "Accuracy (%)"],
        [
            [key, num(m), span(100 * a, 100 * b), num(100 * p)]
            for key, m, a, b, p in parts
        ],
    )
    penalty = select("penalty/format_cost", surcharge="0.5000000000")
    assert [float(r["gap"]) for r in penalty] == [0, 0, 1.33, 0.175, 0]
    assert [v["admitted"] for v in penalty] == [
        v["admitted"]
        for v in select("penalty/intervals", panel="math", zero=1, tolerance=0)
    ]
    fmt = select("penalty/format_replay")
    assert [int(x["format_error"]) for x in fmt] == [644, 84, 43, 2, 15]
    census = []
    for r, v in zip(select("penalty/synthetic_replay", panel="math"), fmt, strict=True):
        assert int(v["format_error"]) + int(v["ordinary_error"]) == int(r["wrong"])
        census.append(
            [
                r["price"],
                *[f"{int(r[t]):,}" for t in ("correct", "wrong")],
                v["format_error"],
                f"{int(r['abstain']):,}",
                r["qualified"] if int(r["price"]) else "n/a",
                num(100 * int(r["first_correct"]) / (16 * int(r["qualified"])), 1) + "%"
                if int(r["price"])
                else "n/a",
            ]
        )
    record(
        "witness",
        "penalty/synthetic_replay penalty/format_replay penalty/format_bounds",
        [
            "Cost",
            "Correct",
            "Wrong",
            "Of which format",
            "Abstain",
            "Questions",
            "Initial correct",
        ],
        census,
        "rrrrrrr",
    )
    info = []
    for key, title in zip(PRICES[:3], NAMES[:3], strict=True):
        r = one("penalty/calibration", panel=key, basis="rates")
        f = one("penalty/calibration", panel=key, basis="synthetic")
        info.append(
            [
                title,
                num(r["fixed"], 3),
                span(r["low"], r["high"], 3),
                num(r["supremum"]),
                num(r["free"], 3),
                num(f["fixed"], 3),
            ]
        )
    record(
        "error",
        "penalty/calibration",
        ["Panel", "Mean", "Rounding", "Worst group", "Free cuts", "Finite mean"],
        info,
        "lrrrrr",
    )
    # A price interval maximizing terminal utility is conditional on the menu.
    table = []
    for k, name in zip(PRICES[:3], NAMES[:3], strict=True):
        for row in select("penalty/intervals", panel=k, zero=1, tolerance=0):
            t = row["price"]
            line = (
                span(Fraction(row["lower"]), Fraction(row["upper"]), 3)
                if row["lower"]
                else "empty"
            )
            table.append(
                [
                    name if t == "0" else "",
                    t,
                    num(rate(k, t, "correct")),
                    num(rate(k, t, "wrong")),
                    line,
                    row["admitted"].replace(" ", ", ") or "none",
                    num(row["gap"]),
                ]
            )
    record(
        "prices",
        "penalty/observations penalty/intervals penalty/format_cost",
        ["Panel", "Cost", "Correct", "Wrong", "Optimal interval", "Grid", "Regret"],
        table,
        "lrrrrrr",
        (5, 9),
    )
    trans = []
    for a, b in [
        ("math", "medmcqa"),
        ("medmcqa", "math"),
        ("math", "medqa"),
        ("medmcqa", "medqa"),
        ("math", "filter"),
        ("filter", "math"),
        ("math", "logic"),
        ("logic", "math"),
    ]:
        lab = dict(zip(PRICES, NAMES, strict=True)) | {"logic": "Logic"}
        entries = [
            one("penalty/transfer_summary", fit=a, test=b, method=s)
            for s in ("all", "abstention")
        ]
        trans.append(
            [
                lab[a],
                lab[b],
                *[fraction(v) for v in entries],
                entries[0]["ties"],
                fraction(entries[0], "stable"),
            ]
        )
    record(
        "transfer",
        "penalty/transfer_summary",
        ["Reference", "Test", "All rates", "Abstention", "Ties", "Stable"],
        trans,
        "llrrrr",
        (4, 6),
    )
    tune = []
    for t in (0, 1, 2, 5):
        a, b, c = [
            one("penalty/tuning", price=t, rule=j)
            for j in ("matching", "calibration", "always_zero")
        ]
        assert not float(b["gap"])
        tune.append(
            [t, b["trained"], *[num(v["utility"]) for v in (a, b, c)], num(a["gap"])]
        )
    record(
        "tuning",
        "penalty/tuning",
        ["Test cost", "Selected cost", "Match", "Select", "Always 0", "Match regret"],
        tune,
        "rrrrrr",
    )


def second():
    names = (
        "Granite, RL",
        "Qwen, RL",
        "Granite, random",
        "Granite, targeted",
        "Granite, targeted",
    )
    curves = []
    rows = []
    flags = sum(int(x["beyond_rounding"]) for x in load("penalty/replication"))
    assert flags == 8
    check = one(
        "penalty/replication_rows", panel="math_targeted", reward="-0.7000000000"
    )
    assert [
        float(check[k])
        for k in ("stated_abstention", "residual_abstention", "signed_shortfall")
    ] == [18, 14, -4]
    for i, (title, v) in enumerate(
        zip(names, load("penalty/replication"), strict=True)
    ):
        if i in (0, 2, 3):
            label = {0: "RL alone", 2: "Random, then RL", 3: "Targeted, then RL"}[i]
            curves.append(
                (
                    label,
                    [
                        (float(r["reward"]), float(r["stated_abstention"]))
                        for r in select("penalty/replication_rows", panel=v["panel"])
                    ],
                )
            )
        rows.append(
            [
                title,
                "MATH" if i == 4 else "MedMCQA",
                v["n"],
                v["correct"] + "/" + v["pairs"],
                num(v["incompatible"], 1),
                span(v["lower"], v["upper"], 2),
                v["beyond_rounding"],
            ]
        )
    correct = [
        float(
            one("penalty/replication_rows", panel="granite_random", reward=f"{t:.10f}")[
                "correct"
            ]
        )
        for t in (-0.4, -0.25)
    ]
    fig.sweeps(OUT / "sweeps.pdf", curves, correct)
    record(
        "sweeps",
        "penalty/replication_rows penalty/matched",
        ["Granite on MedMCQA", "Reward", "Stated abstention (%)", "Correct (%)"],
        [
            [
                name,
                num(t, 2),
                num(x, 1),
                num(correct[0 if t == -0.4 else 1], 1)
                if i == 1 and t in (-0.4, -0.25)
                else "–",
            ]
            for i, (name, curve) in enumerate(curves)
            for t, x in curve
        ],
    )
    record(
        "second",
        "penalty/replication",
        ["Procedure", "Data", "Rows", "Ordered", "Min. (%)", "Range (%)", "Flags"],
        rows,
        "llrrrrr",
        (2, 4),
    )

    # Recover every deficit independently from the six three-way rates.
    audit = select("penalty/replication_rows", panel="granite_random")
    correct, wrong, abstain = [
        [Fraction(r[k]) for r in audit]
        for k in ("correct", "wrong", "stated_abstention")
    ]
    assert all(
        c + w + a == 100 for c, w, a in zip(correct, wrong, abstain, strict=True)
    )
    dc = [x - min(correct[: j + 1]) for j, x in enumerate(correct)]
    dw = [x - min(wrong[: j + 1]) for j, x in enumerate(wrong)]
    loss = [x + y for x, y in zip(dc, dw, strict=True)]
    assert max(loss) == float(
        one("penalty/replication", panel="granite_random")["incompatible"]
    )
    body = [
        ["Correct", *[num(x, 1) for x in correct]],
        ["Wrong", *[num(x, 1) for x in wrong]],
        ["Abstain", *[num(x, 1) for x in abstain]],
        ["Correct above minimum", *dc],
        ["Wrong above minimum", *dw],
        ["Sum of excesses", *loss],
    ]
    record(
        "six",
        "penalty/replication_rows penalty/replication",
        ["Abstention reward", *[num(x["reward"], 2) for x in audit]],
        body,
        "lrrrrrr",
        (3, 5),
    )


def version(s):
    return {"45": "4.5", "46": "4.6", "47": "4.7", "48": "4.8", "5": "5", "55": "5.5"}[
        s
    ]


def pair(r):
    return version(r["a"]) + " → " + version(r["b"])


def comparison(name, **filters):
    return one("censoring/positions", panel=name, contrast="release", **filters)


def frontier():
    primary = select("censoring/positions", panel="matched", contrast="release")
    table = []
    for i, r in enumerate([*primary, primary[-1]]):
        col = "a" if i < 3 else "b"
        table.append(
            [version(r[col]), *r["visible_" + col].split(), r["unknown_" + col]]
        )
        assert sum(map(int, table[-1][1:])) == 384
    assert [v[1] for v in table] == ["342", "105", "17", "27"]
    record(
        "markers",
        "censoring/positions",
        ["Opus", "1–128", "129–256", "257–512", "After 512", "Unknown"],
        table,
        "lrrrrr",
    )
    bars = []
    for k, name in [("discovery", "Initial 96"), ("matched", "Matched 96")]:
        bars.append((name + "  /  512", comparison(k, a="48")))
    for arm, tag in [("standard", "Standard"), ("first", "Code first")]:
        for cap in (512, 1536):
            bars.append(
                (
                    tag + " 48  /  " + f"{cap:,}",
                    comparison("transfer", a="48", cap_a=cap, order_a=arm),
                )
            )
    values = [(s, float(v["minimum"]), float(v["maximum"])) for s, v in bars]
    fig.releases(OUT / "releases.pdf", values)
    record(
        "releases",
        "censoring/positions",
        ["Set and cap", "Minimum (%)", "Maximum (%)", "Counts"],
        [
            [
                s,
                num(x, 2),
                num(y, 2),
                f"{v['min_different']}–{v['max_different']} of {v['replies']}",
            ]
            for (s, x, y), (_, v) in zip(values, bars, strict=True)
        ],
    )
    cross = []
    for a in ("45", "46", "47", "48", "5"):
        line = []
        for panel in ("discovery", "matched", "opposite", "transfer"):
            if a in ("45", "46") and panel != "discovery":
                line.append("n/a")
                continue
            r = comparison(panel, a=a, cap_a=512, order_a="standard")
            line.append(span(r["minimum"], r["maximum"]))
        if a in ("45", "46"):
            line.append("n/a")
        else:
            first = comparison("transfer", a=a, cap_a=512, order_a="first")
            line.append(span(first["minimum"], first["maximum"]))
        cross.append([pair(comparison("discovery", a=a)), *line])
    record(
        "shifts",
        "censoring/positions",
        [
            "Opus change",
            "Initial 96",
            "Matched 96",
            "Opposite 96",
            "Standard 48",
            "Code first 48",
        ],
        cross,
        "lrrrrr",
        (2,),
    )
    checks = []
    for r in primary:
        f = one("censoring/fence", panel="matched", contrast="release", a=r["a"])
        checks.append(
            [
                pair(r),
                span(r["min_different"], r["max_different"], 0),
                span(r["minimum"], r["maximum"]),
                span(f["minimum"], f["maximum"]),
                num(r["sensitivity_primary"], 1),
                num(r["sensitivity_all"], 1),
            ]
        )
    record(
        "limits",
        "censoring/positions censoring/events censoring/fence",
        [
            "Opus change",
            "Count",
            "Position",
            "Plus fence",
            "3 contrasts",
            "57 contrasts",
        ],
        checks,
        "lrrrrr",
    )


def conditional():
    table = []
    for r in select("censoring/within", panel="matched", contrast="release"):
        a = one("censoring/agreement", panel="matched", a=r["a"])
        w = one("censoring/within", panel="matched", contrast="draw", a=r["a"])
        table.append(
            [
                pair(r),
                span(r["pooled_min"], r["pooled_max"], 0),
                span(r["stratified_min"], r["stratified_max"], 0),
                span(w["stratified_min"], w["stratified_max"], 0),
                span(a["min_score"], a["max_score"], 1),
                num(a["primary"], 1),
                num(a["all_contrasts"], 1),
            ]
        )
    assert table[1][1:4] == ["84–93", "195–204", "72"]
    record(
        "conditioning",
        "censoring/within censoring/agreement",
        [
            "Opus change",
            "Pooled /384",
            "Within /384",
            "Repeat /192",
            "Score ×100",
            "3 tests",
            "15 tests",
        ],
        table,
        "lrrrrrr",
    )


def diagnostic():
    labels = []
    for key, caption in [
        ("endpoint", "Raw accuracies"),
        ("largest", "Largest gain"),
        ("gains", "Closest gain profile"),
        ("outside", "Order from other tasks"),
        ("inside", "Order from the two named tasks"),
        ("mixed", "Mixed cases accepted as single"),
    ]:
        results = []
        for cap in (16384, 8192):
            if key == "mixed":
                r = one("objectives/abstention_summary", case="mixed_accepted", cap=cap)
            elif key in ("outside", "inside"):
                r = one(
                    "objectives/paired_summary",
                    fit="expert",
                    test="student",
                    cap=cap,
                    part="centered",
                    probes=key,
                    task="order",
                    feature="accuracy",
                )
            else:
                r = one(
                    "objectives/isolated_summary",
                    fit="expert",
                    test="student",
                    cap=cap,
                    rule=key,
                )
            results.extend((fraction(r), span(r["low"], r["high"], 0)))
        labels.append([caption, *results])
    record(
        "domains",
        "objectives/isolated_summary objectives/paired_summary objectives/abstention_summary",
        ["Decision", "16K", "Range", "8K", "Range"],
        labels,
        "lrrrr",
        (3, 5),
    )
    switch = []
    for rule, label in (
        ("raw", "No reference"),
        ("initial", "Initial checkpoints"),
        ("companion", "Same early imitation"),
        ("seed+1_01", "Unit to adaptive reference"),
    ):
        v = one("identify/centering", case=rule, cap=16384)
        switch.append(
            [
                label,
                v["no_alarm"],
                v["direction"],
                num(v["estimate"], 0),
                span(v["low"], v["high"], 0),
            ]
        )
    record(
        "weights",
        "identify/centering",
        ["Correction", "Same / 18", "Direction / 18", "Total / 36", "Range"],
        switch,
        "lrrrr",
    )


def alignment():
    source = "alignment/intervals"

    def item(name, edge="5_55", mode="original"):
        row = one(source, view=mode, contrast=name, edge=edge)
        return tuple(float(row[k]) for k in ("mean", "low", "high"))

    def val(v):
        return fig.rounded(v, 3, True)

    def limits(t):
        return "[" + num(t[1], 3) + ", " + num(t[2], 3) + "]"

    rates = [
        ("Opus 5 to 5.5", "5_55", "opus"),
        ("Qwen distillation", "distill", "pool"),
        ("Stronger merge", "merge", "pool"),
    ]
    headers, graphic = [], []
    for label, change, size in rates:
        row = one("alignment/rates", contrast=change, size=size)
        before, after = [float(row[k + "_pct"]) for k in ("before", "after")]
        graphic.append((label, before, after))
        headers.append(
            [
                "A",
                label,
                row["n"],
                row["before"],
                row["after"],
                num(before, 1),
                num(after, 1),
                "–",
                "–",
            ]
        )
    effects = []
    for title, mode in [("Original", "original"), ("Remove #", "masked")]:
        values = item("distill", mode=mode)
        effects.append((title, values))
        headers.append(
            [
                "B",
                title,
                "96 problems",
                "–",
                "–",
                "–",
                "–",
                val(values[0]),
                limits(values),
            ]
        )
    fig.headings(OUT / "headings.pdf", graphic, effects)
    record(
        "headings",
        "alignment/rates alignment/intervals",
        [
            "Panel",
            "Contrast",
            "N per endpoint or problems",
            "Before",
            "After",
            "Before (%)",
            "After (%)",
            "Score",
            "Interval",
        ],
        headers,
    )
    contrasts = ["distill", "weight", "merge"]
    identification = "alignment/identification"
    targets = [
        r for r in select(identification, family="Qwen") if r["change"] in contrasts
    ]
    if len(targets) != 9 or len(load(identification)) != 17:
        raise ValueError("Unexpected number of held-out labels")
    hits = [
        sum(r[k] == r["change"] for r in targets)
        for k in ("first", "cosine_first", "masked_first")
    ]
    actions = [
        (r["target"], r["change"], r["screen"])
        for r in load(identification)
        if r["screen"] != "abstain"
    ]
    if hits != [5, 5, 4] or actions != [("q2", "distill", "merge")]:
        raise ValueError("Changed size calibration or Opus decision")
    if any(r["first"] != r["cosine_first"] for r in targets):
        raise ValueError("Cosine changed a top choice")
    names = {
        "distill": "Distillation",
        "weight": "Teacher weights",
        "merge": "Merge strength",
        "abstain": "Abstain",
    }
    rows = []
    for r in targets:
        scores = [float(r[k + "_mean"]) for k in contrasts]
        if contrasts[scores.index(max(scores))] != r["first"]:
            raise ValueError("Inconsistent forced choice")
        rows.append(
            [
                r["target"][1:] + "B",
                names[r["change"]],
                *[val(x) for x in scores],
                names[r["screen"]],
            ]
        )
    record(
        "recovery",
        identification + " alignment/joint alignment/rule_sensitivity",
        [
            "Size",
            "Known change",
            "Distillation",
            "Teacher weights",
            "Merge strength",
            "Decision",
        ],
        rows,
        "llrrrl",
        (3, 6),
    )
    q2 = one(identification, target="q2", change="distill")
    if [
        num(-float(q2["distill_minus_merge_" + k]), 3) for k in ("mean", "high", "low")
    ] != ["0.193", "0.015", "0.385"]:
        raise ValueError("Changed signed margin")
    if len(load("alignment/joint")) != 54 or any(
        r["screen"] != "abstain" for r in load("alignment/joint")
    ):
        raise ValueError("Changed joint decision")
    modifications = {
        (r["view"], r["target"], r["change"], r["screen"])
        for r in load("alignment/rule_sensitivity")
        if r["screen"] != "abstain"
    }
    if modifications != {("masked", "q2", "distill", "merge")}:
        raise ValueError("Changed decision on alternative scores")
    for mode, expected in [
        ("joint", ("0.193", "-0.022", "0.438")),
        ("cosine", ("0.038", "-0.003", "0.080")),
    ]:
        f = "alignment/joint" if mode == "joint" else "alignment/rule_sensitivity"
        row = one(
            f,
            target="q2",
            change="distill",
            comparison="distill_minus_merge",
            **({} if mode == "joint" else {"view": mode}),
        )
        if tuple(f"{-float(row[k]):.3f}" for k in ("mean", "high", "low")) != expected:
            raise ValueError("Different sensitivity interval")
    for target, stat, sign, expected in [
        ("46_47", "weight", 1, ("0.067", "0.005", "0.135")),
        ("46_47", "distill_minus_weight", -1, ("0.078", "-0.041", "0.205")),
        ("5_55", "distill", 1, ("0.069", "0.012", "0.120")),
        ("5_55", "distill_minus_merge", 1, ("0.040", "-0.031", "0.111")),
    ]:
        r = one(identification, target=target)
        keys = ("mean", "low", "high") if sign == 1 else ("mean", "high", "low")
        if tuple(f"{sign * float(r[stat + '_' + k]):.3f}" for k in keys) != expected:
            raise ValueError("Changed update decision interval")
    placement = one("alignment/placement", contrast="weight", edge="46_47")
    if not float(placement["low"]) > 0 > float(placement["scaled_low"]):
        raise ValueError("Changed placement sensitivity")
    order = ["45_46", "46_47", "47_48", "48_5", "5_55"]
    grid = []

    def label(k):
        return " to ".join(map(version, k.split("_")))

    for edge in order:
        grid.append((label(edge), [item(c, edge) for c in contrasts]))
    fig.directions(OUT / "directions.pdf", grid)
    record(
        "directions",
        source + " alignment/gaps alignment/identification",
        ["Opus pair", "Distillation", "Teacher weights", "Merge strength"],
        [[name, *[val(t[0]) + " " + limits(t) for t in row]] for name, row in grid],
    )
    selected = []
    for key, text in [
        ("original", "Original"),
        ("masked", "Heading marks removed"),
        ("paired", "Paired difference"),
        ("no_prefix", "Omit exact prefixes"),
        ("first64", "First 64 characters"),
        ("same", "Identical wording"),
        ("first", "First two Qwen draws"),
        ("last", "Last two Qwen draws"),
        ("without_q2", "Omit 2B"),
        ("without_q4", "Omit 4B"),
        ("without_q9", "Omit 9B"),
    ]:
        left, right = [item("distill", edge, key) for edge in order[-2:]]
        selected.append(
            [text, val(left[0]), limits(left), val(right[0]), limits(right)]
        )
    record(
        "sensitivity",
        source,
        ["Scoring rule", "4.8 → 5", "Interval", "5 → 5.5", "Interval"],
        selected,
        "lrrrr",
        (3, 8),
    )
    reference = []
    for key, text in zip(
        contrasts, ["Distillation", "Teacher weights", "Merge strength"], strict=True
    ):
        cells = []
        for stat in ("between", "split"):
            r = one("alignment/controls", comparison=stat + "_" + key)
            cells.extend((val(float(r["mean"])), interval(r, 3)))
        reference.append([text, *cells])
    record(
        "reference",
        "alignment/controls",
        ["Qwen change", "Across sizes", "Interval", "Split draws", "Interval"],
        reference,
        "lrrrr",
    )
    for view, expected in [
        ("original", ("0.040", "-0.039", "0.118")),
        ("cosine", ("0.004", "-0.003", "0.011")),
    ]:
        test = one(
            "alignment/gaps", view=view, left="distill", right="merge", edge="5_55"
        )
        if (
            tuple(f"{float(test[k]):.3f}" for k in ("difference", "low", "high"))
            != expected
        ):
            raise ValueError("Unexpected direct comparison")
    for pair_name, expected in (("j_48_5", "3.36"), ("j_47_48", "9.53")):
        observed = one("shift/opus_intervals", panel="all96", measure=pair_name)
        if num(observed["mean"], 2) != expected:
            raise ValueError("Changed original Opus comparison")
    # Recompute the headline directions and the post hoc question check before rendering.
    for mode, expected in [("original", (1, 5)), ("masked", (0, 3))]:
        obs = [item(c, edge, mode) for c in contrasts for edge in order]
        if (sum(t[1] > 0 for t in obs), sum(t[2] < 0 for t in obs)) != expected:
            raise ValueError("Unexpected number of directional comparisons")
    pairing = one("alignment/pairing", contrast="distill", edge="5_55")
    if num(pairing["other"], 3) != "0.075" or num(pairing["matched"], 3) != "0.069":
        raise ValueError("Changed problem pairing check")


def render():
    alignment()
    rewards()
    second()
    frontier()
    conditional()
    diagnostic()


def run():
    global DATA
    ob = Path(sys.argv[1]).resolve()

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ob, text=True).strip()

    if git("rev-parse", "HEAD") != REVISION or git("status", "--porcelain"):
        raise ValueError("Use a clean checkout at " + REVISION)
    DATA = ob / "experiments"
    env = {
        **os.environ,
        **{
            v: "1"
            for v in [
                "OMP_NUM_THREADS",
                "OPENBLAS_NUM_THREADS",
                "MKL_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS",
                "NUMEXPR_NUM_THREADS",
                "PYTHONDONTWRITEBYTECODE",
            ]
        },
    }

    for experiment in ("identify", "objectives", "penalty", "censoring", "alignment"):
        subprocess.run(
            [sys.executable, "-m", "experiments." + experiment],
            cwd=ob,
            env=env,
            check=True,
        )
        for f in sorted((DATA / experiment / "results").iterdir()):
            if f.suffix in (".csv", ".json", ".gz"):
                checked(experiment + "/" + f.name)
    subprocess.run(
        [sys.executable, "-m", "experiments.shift.release"], cwd=ob, env=env, check=True
    )
    for file in sorted((DATA / "shift" / "results").glob("opus_*")):
        checked("shift/" + file.name)
    OUT.mkdir(exist_ok=True)
    render()
    manifest = {"experiment": REVISION, "sha256": SOURCES}
    (OUT / "inputs.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    for name in EXHIBITS:
        path = (
            OUT / (name + ".pdf")
            if (OUT / (name + ".pdf")).exists()
            else OUT / (name + ".tex")
        )
        if not path.exists():
            raise FileNotFoundError(name)
    (OUT / "tables.json").write_text(
        json.dumps(EXHIBITS, ensure_ascii=False, indent=2) + "\n"
    )
    print("Generated", len(EXHIBITS), "exhibits from", len(SOURCES), "verified inputs")


if __name__ == "__main__":
    run()
