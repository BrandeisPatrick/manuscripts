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

REVISION = "c6ddc4e95d8cafe83faf0f03e2f7af2b3a39994f"
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "generated"
EXHIBITS = {}
SOURCES = {}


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


def vals(rows, key):
    return sum(float(x[key]) for x in rows)


def count(a, b):
    if a != int(a) or b != int(b):
        raise ValueError("Fractional count")
    return f"{int(a)}/{int(b)}"


def pct(x, n=1):
    return num(100 * x, n) + "%"


def signed(x, n=2):
    return fig.rounded(float(x), n, float(x) != 0)


def related():
    details = []
    for task, label in (
        ("stages", "Prior"),
        ("test", "Short"),
        ("work", "With work"),
    ):
        for engine, display in (("ridge", "Ridge"), ("full", "Lexical")):
            rows = [
                one("paths/assignment", task=task, group=g, subset="all", engine=engine)
                for g in ("tu", "ol")
            ]
            details.append(
                [
                    label,
                    display,
                    *(str(int(float(r["constrained"]))) + "/3" for r in rows),
                    *(pct(float(r["share"]), 1) for r in rows),
                ]
            )
    record(
        "stages",
        "paths/assignment",
        ["Format", "Rule", "To Tülu", "To Olmo", "Tülu stability", "Olmo stability"],
        details,
        "llrrrr",
        (2, 4),
    )
    controls = []
    for cap in (16384, 8192):
        for side, key in (("same", "Same size"), ("other", "Other sizes")):
            a = {
                "panel": cap,
                "view": "distinct",
                "reference": side,
                "measure": "correct",
            }
            r = one("paths/matches", **a)
            allrows = select("paths/baselines", **a)
            regular = [t for t in allrows if t["contrast"].isdigit()]
            fixed = [t for t in allrows if t["contrast"].startswith("unit_")]
            more = [t for t in allrows if t["contrast"].endswith("_adaptive")]

            def hit(items, k):
                return count(sum(float(t[k]) > 0 for t in items), len(items))

            controls.append(
                [
                    f"{cap:,}",
                    key,
                    count(int(r["correct"]), int(r["targets"])),
                    hit(regular, "raw"),
                    hit(regular, "overall"),
                    hit(fixed, "raw"),
                    hit(more, "raw"),
                ]
            )
    record(
        "matched",
        "paths/matches paths/baselines",
        [
            "Tokens",
            "References",
            "Alone",
            "Paired",
            "Accuracy",
            "Fixed vs Unit",
            "Adaptive vs Fixed",
        ],
        controls,
        "rlrrrrr",
        (2,),
    )
    rows = []
    for family, name in (("q2", "2B"), ("q4", "4B"), ("q9", "9B")):
        group = select("alignment/identification", family="Qwen", target=family)
        for t in group:
            if t["change"] == "unchanged":
                continue
            labels = {
                "distill": "Distill",
                "merge": "Merge",
                "weight": "Reweight",
                "abstain": "Abstain",
            }
            rows.append(
                [
                    name,
                    labels[t["change"]],
                    *(
                        signed(t[k + "_mean"], 3)
                        for k in ("distill", "weight", "merge")
                    ),
                    labels[t["first"]],
                    labels[t["screen"]],
                ]
            )
    assert len(rows) == 9 and sum(v[1] == v[5] for v in rows) == 5
    record(
        "directions",
        "alignment/identification",
        ["Size", "True shift", "Distill", "Reweight", "Merge", "Highest", "Screened"],
        rows,
        "llrrrll",
        (3, 6),
    )


def held():
    rows = sorted(load("cutoffs/scores"), key=lambda r: int(r["rank"]))
    assert [int(r["rank"]) for r in rows] == list(range(1, 21))
    assert all(float(r["code"]) < 0 < float(r["rewrite"]) for r in rows)
    groups = {
        "wu4": "Wu 4B",
        "wu8": "Wu 8B",
        "smol": "SmolLM3",
        "tu": "Tülu",
        "ol": "Olmo",
        "vl9": "M3OPD",
    }
    roles = {
        "mopd": "student",
        "parent": "parent",
        "merge": "merge",
        "mix": "mixed RL",
        "sft": "SFT",
        "dpo": "DPO",
        "rlvr": "final RL",
    }

    def title(key):
        family, role = key.split(".")
        return groups[family] + " " + roles[role]

    fig.ordering(OUT / "ordering.pdf", rows)
    headings = ["Rank", "Checkpoint", "Class", "Solve", "Code", "Rewrite", "Mean"]
    ranking = [
        [
            r["rank"],
            title(r["name"]),
            "control" if r["class"] == "outside" else r["class"],
            *(
                signed(100 * float(r[k]), 5 if k == "gap" else 3)
                for k in ("solve", "code", "rewrite", "gap")
            ),
        ]
        for r in rows
    ]
    record("ordering", "cutoffs/scores", headings, ranking)
    calls = [a + [r["earlier_decision"]] for a, r in zip(ranking, rows, strict=True)]
    record("roster", "cutoffs/scores", [*headings, "Call"], calls, "rllrrrrl", (6, 15))
    targets = sorted(
        (r for r in rows if r["class"] != "outside"), key=lambda r: float(r["code"])
    )
    # Anchor the post-hoc limits to decisions made before threshold search.
    assert sum((float(r["gap"]) > 0) == (r["class"] == "student") for r in targets) == 3
    assert sum(r["earlier_decision"] == r["class"] for r in targets) == 2
    assert (
        sum(
            r["class"] == "outside" and r["earlier_decision"] != "abstain" for r in rows
        )
        == 7
    )
    assert sum(r["earlier_decision"] == "abstain" for r in rows) == 9
    binary = [
        one(
            "paths/classification",
            question="recipe",
            split="repeat",
            centering="raw",
            group=g,
            scope="all",
            reference="other",
            labels=2,
        )
        for g in ("q2", "q4", "q9")
    ]
    assert [r["predicted"] for r in binary] == ["0|0|0|0", "0|0|0|0", "1|1|1|1"]
    assert all(float(r["correct"]) == 2 for r in binary)
    assert (
        sum(
            r["correct"] == "3"
            for r in load("paths/lengths")
            if r["format"] != "repeat"
        )
        == 1
    )
    assert all(float(r["rl"]) == 1 for r in select("paths/lengths", format="test"))
    ordered = load("cutoffs/signed")
    assert (ordered[0]["name"], ordered[-1]["name"]) == ("wu8.merge", "vl9.mopd")
    assert num(float(ordered[1]["score"]) - float(ordered[0]["score"]), 5) == "0.00024"
    assert len(load("cutoffs/task_hulls")) == 20
    orig = select("cutoffs/frontier", orientation=1)
    assert (
        min(
            int(r["false"])
            for r in select("cutoffs/cuts", orientation=1, correct=3, wrong=0)
        )
        == 6
    )
    rev = select("cutoffs/frontier", orientation=-1)
    assert [r["min_false"] for r in orig] == ["0", "4", "4", "6", "10", "11", "13", ""]
    assert len(select("cutoffs/cuts", orientation=1)) == 231
    assert [r["false"] for r in select("cutoffs/cuts", orientation=1, correct=6)] == [
        "13"
    ]
    assert rows[10]["class"] == "merge" and rows[11]["class"] == "student"
    closed = one("cutoffs/cuts", orientation=1, merge_calls=11, student_calls=9)
    assert [int(closed[k]) for k in ("correct", "wrong", "false")] == [6, 1, 13]
    assert targets[0]["class"] == "student" and targets[-1]["class"] == "merge"
    assert (
        max(int(r["correct"]) for r in select("cutoffs/cuts", orientation=1, wrong=0))
        == 3
    )
    assert all(
        r["cap"] == "512" and r["standard"] == "47"
        for r in load("cutoffs/contrasts")
        if float(r["high"]) >= 0
    )
    route = one("graders/routing", panel="both", model="ordinary")
    assert [int(route[k]) for k in ("n", "changed")] == [3840, 832]
    assert (
        min(
            int(r["min_false"])
            for r in select("cutoffs/blockers", criterion="interval")
        )
        == 4
    )
    assert (
        sum(
            float(r["gap_change"]) > 0
            for r in load("cutoffs/parent")
            if r["name"].endswith((".merge", ".mopd"))
        )
        == 7
    )
    record(
        "cost",
        "cutoffs/frontier",
        ["At least this many correct", *map(str, range(1, 8))],
        [
            [name, *[r["min_false"] or "—" for r in cars[1:]]]
            for name, cars in [
                ("Original direction", orig),
                ("Reversed direction", rev),
            ]
        ],
        "lrrrrrrr",
    )
    controls = load("cutoffs/dominance")
    cells = []
    for r in controls:
        tgt = r["comparison"]
        c = title(r["control"])
        t = "Mean of 8B and 9B students" if "|" in tgt else title(tgt)
        cells.append(
            [
                *((t, c) if r["direction"] == "-1" else (c, t)),
                *(num(float(r[k]) * 100, 3) for k in ("solve", "code", "rewrite")),
            ]
        )
    record(
        "inequality",
        "cutoffs/dominance",
        ["Higher scorer", "Lower scorer", "Solve", "Code", "Rewrite"],
        cells,
        "llrrr",
        (3,),
    )
    assert len(controls) == 6 and all(
        float(r[k]) > 0 for r in controls for k in ("solve", "code", "rewrite")
    )
    rows = load("cutoffs/sensitivity")
    diag = []
    for change, description in [
        ("all", "Full panel"),
        ("drop_problem", "Omit a problem"),
        ("drop_topic", "Omit a topic"),
        ("drop_project", "Omit a project"),
        ("drop_controls", "Omit a control group"),
        ("draw_half", "Half of draws"),
        ("problem_half", "Half of problems"),
        ("wording", "One wording"),
    ]:
        sub = [r for r in rows if r["change"] == change]

        def limits(k, sub=sub):
            ns = [int(r[k]) for r in sub]
            return str(min(ns)) if min(ns) == max(ns) else f"{min(ns)}–{max(ns)}"

        diag.append(
            [
                description,
                len(sub),
                *(
                    limits(k)
                    for k in (
                        "targets",
                        "controls",
                        "least_false",
                        "clean_equal",
                        "clean_weighted",
                    )
                ),
            ]
        )
    record(
        "stability",
        "cutoffs/sensitivity",
        ["Panel", "Sets", "Targets", "Controls", "Min. false", "Equal", "Weighted"],
        diag,
        "lrrrrrr",
        (1, 5),
    )
    assert (
        int(one("cutoffs/resamples", statistic="false_to_first", value=0)["count"])
        == 80
    )
    assert [
        int(r["count"])
        for r in select("cutoffs/resamples", statistic="max_clean_reweighted")
    ] == [13660, 5759, 580, 1]
    assert len(select("cutoffs/hulls", coordinates="outputs")) == 6
    other = select("paths/cohort", panel="shared", ref="other")
    assert [int(vals(other, k)) for k in ("raw", "centered", "joint")] == [3, 7, 8]
    q = one("paths/precision", panel="shared", ref="other")
    assert pct(float(q["rate"])) == "26.0%"
    actual = select("alignment/identification", family="Opus")
    assert len(actual) == 5 and all(r["screen"] == "abstain" for r in actual)


def deployment():
    data = load("cutoffs/opus")
    releases = {"47": "4.7", "48": "4.8", "5": "5", "55": "5.5"}
    fig.span(OUT / "span.pdf", data)
    record(
        "span",
        "cutoffs/opus",
        ["Limit", "Opus", "Standard", "Code first"],
        [
            [
                r["cap"],
                releases[r["release"]],
                signed(r["standard"], 4),
                signed(r["first"], 4),
            ]
            for r in data
        ],
    )
    pairs = load("cutoffs/contrasts")
    assert len(pairs) == 32 and max(float(r["difference"]) for r in pairs) < 0
    assert sum(float(r["high"]) < 0 for r in pairs) == 28
    assert all(r["stable_split"] == "0" for r in load("cutoffs/overlap"))
    levels = []
    for n, combos in (
        (512, [(k, "47") for k in releases]),
        (512, [("5", "48"), ("48", "5")]),
        (1536, [("5", "48"), ("48", "5")]),
    ):
        for a, b in combos:
            r = one("cutoffs/contrasts", cap=n, first=a, standard=b)
            levels.append(
                [
                    f"{n:,}",
                    releases[a],
                    releases[b],
                    signed(r["difference"], 3),
                    interval(r, 3),
                ]
            )
    record(
        "spans",
        "cutoffs/contrasts",
        [
            "Limit",
            "Code-first release",
            "Standard release",
            "Difference",
            "Adjusted interval",
        ],
        levels,
        "rrrrr",
        (4,),
    )
    for view, target in [("original", "0.069"), ("masked", "−0.003")]:
        assert (
            num(
                one("alignment/intervals", edge="5_55", view=view, contrast="distill")[
                    "mean"
                ],
                3,
            )
            == target
        )


def grading():
    labels = ["Both fail (F)", "Both pass (P)", "Opposite (O)", "Agree (A)"]
    body = []
    for name, code in zip(labels, "FPOA", strict=True):
        r = one("cutoffs/grade_types", panel="two", type=code)
        body.append(
            [
                name,
                f"{int(r['count']):,}",
                *[signed(r[k], 0) for k in ("program", "ai", "rescue", "bonus")],
            ]
        )
    fig.contrast(OUT / "contrast.pdf", body)
    record(
        "contrast",
        "cutoffs/grade_types",
        ["Program result", "Pairs", "Program", "AI", "Rescue", "Bonus"],
        body,
    )
    a = load("cutoffs/identification")
    assert len(a) == 15 and all(r["radius"] == "0" for r in a[:10])
    assert [r["radius"] for r in a[10:]] == ["1/4", "1/4", "1/8", "1/8", "1/4"]
    record(
        "radii",
        "cutoffs/identification",
        [
            "Types",
            "M vs J",
            "M vs R",
            "M vs B",
            "J vs R",
            "J vs B",
            "R vs B",
            "Minimum",
        ],
        [[r["types"], *list(r.values())[8:], r["radius"]] for r in a[4:]],
        "lrrrrrrr",
        (6, 10),
    )
    cov = one("graders/coverage", panel="count/2")
    assert int(cov["rows"]) == 420305 and int(cov["complete"]) == 294551
    assert (
        sum(int(r["count"]) for r in select("cutoffs/grade_types", panel="two"))
        == 106338
    )
    assert [
        int(r["count"]) for r in select("cutoffs/grade_types", panel="source/cn_k12")
    ] == [26090, 59482, 2245, 4280]
    assert len(select("cutoffs/grade_types", type="A")) == 9


def selector_power():
    rows = []
    for key, name, event in (
        ("rescue", "Rescue", "negative"),
        ("bonus", "Bonus", "positive"),
        ("unchanged", "Unchanged", "either"),
        ("program", "Program", "either"),
        ("judge", "AI judge", "either"),
    ):
        r = one("probe/pooling", rule=key)
        n = int(r["experiments"])
        assert (n, int(r["pools"]), int(r["replies"])) == (4096, 191, 6112)
        counts = []
        for method in ("blocks", "pooled"):
            a, b, c = [
                int(r[method + "_" + field])
                for field in ("negative", "positive", "inconclusive")
            ]
            assert a + b + c == n
            counts.append({"negative": a, "positive": b, "either": a + b}[event])
        assert abs((counts[1] - counts[0]) / n - float(r["difference"])) < 1e-8
        rows.append(
            [
                name,
                event,
                f"{n:,}",
                f"{counts[0]:,}",
                pct(counts[0] / n),
                f"{counts[1]:,}",
                pct(counts[1] / n),
            ]
        )
    assert [r[3:7:2] for r in rows] == [
        ["3,975", "4,096"],
        ["392", "3,001"],
        ["133", "203"],
        ["108", "173"],
        ["123", "185"],
    ]
    fig.pooling(OUT / "pooling.pdf", rows)
    record(
        "pooling",
        "probe/pooling probe/selectors",
        [
            "Selector",
            "Event",
            "Trials",
            "Block calls",
            "Blocks",
            "Full calls",
            "Full table",
        ],
        rows,
    )
    r = one("probe/pooling", rule="bonus")
    assert [
        r["pooled_only"],
        r["blocks_only"],
        r["blocks_negative"],
        r["pooled_negative"],
    ] == ["2654", "45", "3", "0"]
    assert (
        num(100 * float(r["mc_se"])) == "0.79"
        and num(100 * float(r["difference"]), 1) == "63.7"
    )
    for k, event, levels in (
        ("rescue", "negative", ["7.16%", "97.19%"]),
        ("bonus", "positive", ["0.33%", "8.72%"]),
    ):
        assert [
            pct(
                float(
                    one("probe/selectors", rule=k, blocks_per_pool=i)["prob_" + event]
                ),
                2,
            )
            for i in (1, 8)
        ] == levels
    cov = one("probe/coverage", draws="4plus")
    assert [
        int(cov[x]) for x in ("rows", "original", "reparsed", "both", "stable")
    ] == [67659, 302, 250, 205, 191]
    assert [list(map(int, list(r.values())[1:])) for r in load("probe/split")] == [
        [9644, 14, 20, 2, 9608],
        [9644, 10, 14, 0, 9620],
    ]
    assert [
        (int(r["prompts"]), int(r["informative"]), num(r["two_sided"], 3))
        for r in load("probe/order")
    ] == [(367229, 141, "0.665"), (367229, 107, "0.470")]
    rates = []
    for rule, label in (
        ("rescue", "Rescue"),
        ("bonus", "Bonus"),
        ("unchanged", "Unchanged"),
        ("program", "Program"),
        ("judge", "AI judge"),
    ):
        row = one("probe/pooling", rule=rule)
        rates.append(
            [
                label,
                *[
                    f"{int(row[k]):,}"
                    for k in (
                        "blocks_negative",
                        "blocks_positive",
                        "blocks_inconclusive",
                        "pooled_negative",
                        "pooled_positive",
                        "pooled_inconclusive",
                    )
                ],
            ]
        )
    record(
        "counts",
        "probe/pooling",
        ["Selector", "Block −", "Block +", "No call", "Full −", "Full +", "No call"],
        rates,
        "lrrrrrr",
        (2,),
    )
    z = select("probe/opus", earlier="48", later="5")
    assert [
        vals(z, k)
        for k in ("messages", "resolved", "upper_resolved", "unresolved", "upper_all")
    ] == [384, 381, 25, 3, 26]


def selectors():
    a = one("probe/challenge", rule="additive")
    assert [
        a[k]
        for k in (
            "experiments",
            "blocks_negative",
            "pooled_negative",
            "pooled_positive",
        )
    ] == ["4096", "1575", "4096", "0"]
    h = load("probe/histograms")
    assert len(h) == 70 and sum(int(r["rows"]) for r in h) == 191
    assert h[0]["rows"] == "65"
    for r in h:
        n, x, y = int(r["k"]), int(r["n00"]), int(r["n01"]) + int(r["n10"])
        assert (
            Fraction(r["rescue"])
            == Fraction(x, n + x)
            < Fraction(r["additive"])
            == Fraction(x * (n + x + y), (2 * x + y) ** 2)
            < 1
            < Fraction(r["bonus"])
        )
    assert [
        one("probe/effects", rule=k)["k_median"]
        for k in ("rescue", "additive", "bonus")
    ] == ["1/5", "7/16", "7/5"]
    assert (
        pct(float(one("probe/effects", rule="bonus")["random_positive"]), 2) == "12.49%"
    )
    assert (
        max(float(r["upper"]) for r in select("probe/likelihood", rival="all"))
        < 0.000026
    )
    with (DATA / "probe/addresses.csv").open() as f:
        assert (
            sum(
                r["stable"] == "1" and r["source"] == "olympiads"
                for r in csv.DictReader(f)
            )
            == 143
        )
    rows = []
    for name, k, d in (
        ("Rescue", "rescue", 2),
        ("Addition", "additive", 2),
        ("Addition", "additive", 3),
    ):
        for label, menu in (("2", "two_only"), ("2 or 3", "allow_three")):
            z = one("probe/magnitude", menu=menu, selector=k, draws=d)
            assert (
                int(z["trials"]) == 1024 and int(z["neutral"]) == int(z["bonus"]) == 0
            )
            assert (
                sum(int(z[s]) for s in ("rescue", "additive", "several", "none"))
                == 1024
            )
            rows.append(
                [
                    name,
                    d,
                    label,
                    *[int(z[s]) for s in ("rescue", "additive", "several", "none")],
                ]
            )
    assert [r[3:] for r in rows] == [
        [973, 0, 0, 51],
        [266, 25, 707, 26],
        [0, 975, 0, 49],
        [0, 985, 0, 39],
        [891, 57, 72, 4],
        [11, 57, 952, 4],
    ]
    record(
        "known",
        "probe/magnitude",
        [
            "Rule",
            "Draws",
            "Additive draws allowed",
            "Rescue",
            "Addition",
            "Several",
            "None",
        ],
        rows,
        "lccrrrr",
        (2, 4),
    )

    first = select("paths/choices", model="foreign", panel="repeat")
    second = select("paths/tails", model="foreign", panel="repeat")
    assert len(first) == len(second) == 20

    def counts(decisions):
        v = [0, 0, 0, 0]
        for r in first:
            (d,) = [
                x
                for x in decisions
                if (x["group"], x["label"]) == (r["group"], r["label"])
            ]
            i = (
                3
                if d["decision"] == "abstain"
                else 2
                if r["expected"] == "outside"
                else int(d["decision"] != r["expected"])
            )
            v[i] += 1
        return v

    assert counts(first) == [2, 2, 7, 9] and counts(second) == [3, 2, 7, 8]
    assert (
        one(
            "paths/choices", model="foreign", panel="repeat", group="vl9", label="mopd"
        )["low"]
        == "-0.00020806"
    )
    assert (
        one("paths/tails", model="foreign", panel="repeat", group="vl9", label="mopd")[
            "low"
        ]
        == "0.00040230"
    )


def profiles():
    spec = [
        ("Rescue (2)", "rescue", 2),
        ("Addition (2)", "additive", 2),
        ("Addition (3)", "additive", 3),
        ("Bonus (2)", "bonus", 2),
        ("Unchanged", "unchanged", 2),
        ("Program (2)", "program", 2),
        ("AI judge (2)", "judge", 2),
    ]
    data = []
    for panel in ("stable", "other"):
        for label, selector, draws in spec:

            def get(source, test, panel=panel, selector=selector, draws=draws):
                return one(
                    "probe/" + source,
                    panel=panel,
                    selector=selector,
                    draws=draws,
                    test=test,
                )

            t, p, k, w = (
                get("profile", "total"),
                get("profile", "profile"),
                get("selected", "profile"),
                get("selected", "maximum"),
            )
            target = t["truth"]
            for r in (t, p, k, w):
                assert (
                    r["trials"] == "1024"
                    and sum(
                        int(r[col])
                        for col in (
                            "rescue",
                            "additive",
                            "neutral",
                            "bonus",
                            "several",
                            "none",
                        )
                    )
                    == 1024
                )
            assert int(p[target]) - int(t[target]) == int(p["gains"]) - int(p["losses"])
            data.append(
                [
                    label,
                    int(t[target]),
                    int(p[target]),
                    int(k[target]),
                    int(k["several"]),
                    1024 - int(k[target]) - int(k["several"]),
                    1024 - int(w[target]),
                ]
            )
    assert data[0][1:] == [266, 618, 909, 115, 0, 9]
    assert data[1][1:] == [985, 987, 1021, 3, 0, 0]
    assert data[2][1:] == [57, 22, 68, 956, 0, 215]
    assert data[3][1:] == [714, 457, 780, 243, 1, 25]
    assert data[7][3:] == [441, 580, 3, 65] and data[9][3:] == [24, 1000, 0, 276]
    for method, span in (("total", (15, 51)), ("profile", (0, 3))):
        excluded = [
            int(r["excludes_true"])
            for r in select("probe/profile", panel="stable", test=method)
        ]
        assert (min(excluded), max(excluded)) == span
    fig.profiles(OUT / "profiles.pdf", data[:7])
    record(
        "profiles",
        "probe/profile probe/selected",
        [
            "Selector (candidates)",
            "Total",
            "By question",
            "Known odds",
            "Known ambiguous",
            "Known wrong",
            "Forced errors",
        ],
        data[:7],
    )
    assert [
        sum(
            r["min_false"] == k
            for r in select("cutoffs/six_calls", change="drop_problem")
        )
        for k in ("13", "12", "11", "10", "")
    ] == [21, 12, 9, 5, 1]
    higher = lower = 0
    for r in load("probe/histograms"):
        n, x, y = int(r["k"]), int(r["n00"]), int(r["n01"]) + int(r["n10"])
        # Common denominator n^2 cancels from the three best-of-three multipliers.
        z = Fraction(
            x**2 * (n * n + n * (x + y) + (x + y) ** 2),
            (3 * x * x + 3 * x * y + y * y) ** 2,
        )
        higher += int(r["rows"]) * (z > Fraction(r["rescue"]))
        lower += int(r["rows"]) * (z < Fraction(r["rescue"]))
    assert (higher, lower) == (151, 40)


def render():
    held()
    deployment()
    grading()
    selector_power()
    selectors()
    profiles()
    related()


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

    sys.path.insert(0, str(ob))
    for experiment in ("paths", "alignment", "graders", "cutoffs", "probe"):
        subprocess.run(
            [sys.executable, "-m", "experiments." + experiment],
            cwd=ob,
            env=env,
            check=True,
        )
        for f in sorted((DATA / experiment / "results").iterdir()):
            if f.suffix in (".csv", ".json", ".gz"):
                checked(experiment + "/" + f.name)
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
