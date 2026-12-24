"""Regenerate the paper using a clean checkout at the specified OpenBench revision."""

import csv
import hashlib
import itertools
import json
import os
import subprocess
import sys
from functools import cache
from pathlib import Path

import numpy as np

import figures as fig

REVISION = "ae5b376f9e7902e2a36281b1f6a0a52ef76406c2"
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
        groups = {
            "alternate": (1, 3, "Per-reply accuracy", "Full text, checkpoints"),
            "projects": (2, 2, "Per-reply accuracy", "Transfer, checkpoints"),
            "joint": (4, 1, "", "Checkpoint decisions"),
            "calibration": (
                2,
                3,
                "Correct labels out of 12",
                "Exact assignment stability",
            ),
            "matched": (2, 3, "Unit versus Adaptive", "Who gets the Adaptive label?"),
            "signs": (2, 2, "Mean sign", "Exception bound"),
        }
        if name == "readouts":
            lines[2:2] = [
                r" & \multicolumn{3}{c}{Initial (384 per release)} & \multicolumn{3}{c}{Matched (376 per release)} \\",
                r"\cmidrule(lr){2-4}\cmidrule(lr){5-7}",
            ]
        if name == "refit":
            lines[2:2] = [
                r" & & \multicolumn{2}{c}{Initial fit} & \multicolumn{2}{c}{Standard fit} & \multicolumn{2}{c}{Code-first fit} \\",
                r"\cmidrule(lr){3-4}\cmidrule(lr){5-6}\cmidrule(lr){7-8}",
            ]
        if name in groups:
            first, width, title, second = groups[name]
            last = 2 if name != "calibration" else 3
            after = 1 if name == "signs" else 0
            if name == "joint":
                first = 3
            prefix = (
                " & " * first
                + rf"\multicolumn{{{width}}}{{c}}{{{title}}} & \multicolumn{{{last}}}{{c}}{{{second}}}"
            )
            prefix += " & " * after + r" \\"
            rules = rf"\cmidrule(lr){{{first + width + 1}-{first + width + last}}}"
            if title:
                rules = rf"\cmidrule(lr){{{first + 1}-{first + width}}}" + rules
            lines[2:2] = [prefix, rules]
        for i, row in enumerate(rows):
            if i in breaks:
                lines.append(r"\midrule")
            cells = [tex(t) for t in row]
            lines.append(" & ".join(cells) + r" \\")
        lines.extend([r"\bottomrule", r"\end{tabular*}"])
        (OUT / (name + ".tex")).write_text("\n".join(lines) + "\n")
        if name == "refit":
            EXHIBITS[name]["header"] = [
                "Classifier",
                "Cap",
                *[
                    f"Fit {fit}, test {test}"
                    for fit in ("initial", "standard", "first")
                    for test in ("standard", "first")
                ],
            ]
        if name == "signs":
            EXHIBITS[name]["header"] = [
                "Panel",
                "Labels",
                "Mean sign (1)",
                "Mean sign (2)",
                "Bound (1)",
                "Bound (2)",
                "Batch E",
            ]
        if name == "placement":
            EXHIBITS[name]["header"] = [
                "Opus",
                "Assigned",
                "Assigned interval",
                "Reversed",
                "Reversed interval",
            ]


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


def share(rows, numerator="hits", denominator="calls"):
    return vals(rows, numerator) / vals(rows, denominator)


def count(a, b):
    if a != int(a) or b != int(b):
        raise ValueError("Fractional count")
    return f"{int(a)}/{int(b)}"


def pct(x, n=1):
    return num(100 * x, n) + "%"


def signed(x, n=2):
    return fig.rounded(float(x), n, float(x) != 0)


def group(q, ref, *, split="assigned", labels=4, scope="all", centering="raw"):
    rows = select(
        "paths/classification",
        question=q,
        reference=ref,
        scope=scope,
        split=split,
        centering=centering,
        labels=labels,
    )
    if not rows:
        raise ValueError((q, ref, split, labels, scope))
    return rows


def total(rows, key="correct"):
    return count(vals(rows, key), vals(rows, "units"))


def identification():
    blocks = []
    data = []
    settings = (
        ("Opus release", "release", "same"),
        ("Qwen recipe, seen size", "recipe", "same"),
        ("Qwen recipe, new size", "recipe", "other"),
    )
    for title, q, ref in settings:
        x = group(q, ref)
        z = share(x)
        by = [share(group(q, ref, scope=task)) for task in ("solve", "code", "rewrite")]
        data.append((title, 100 * z, [100 * v for v in by]))
        blocks.append(
            [title, int(vals(x, "hits")), int(vals(x, "calls")), pct(z), *map(pct, by)]
        )
    assert [r[1] for r in blocks] == [3265, 4051, 3601]
    fig.recognition(OUT / "recognition.pdf", data)
    record(
        "recognition",
        "paths/classification",
        ["Target", "Correct", "Total", "All", "Solve", "Code", "Rewrite"],
        blocks,
    )
    # Use the integer scores that produce the decisions, without re-reading text.
    from experiments.paths import classification as cl
    from experiments.paths import crossfit

    fields = ("Mean", "Sum", "Unit", "Adaptive")
    labels = []
    data = []
    for (q, panel, g), x in crossfit.read():
        if q != "recipe" or panel != "assigned":
            continue
        idx = crossfit.DESIGNS[q][0].index(g)
        z = np.delete(x, idx, axis=-2).sum(axis=-2).sum((0, 1, 2, 4))[:4]
        table = z / (2 * 96 * 6 * 2 * 1e8)
        correct, order = cl.assign(z)
        r = one(
            "paths/classification",
            question=q,
            group=g,
            reference="other",
            scope="all",
            split=panel,
            centering="raw",
            labels=4,
        )
        assert float(r["assignment_credit"]) == correct
        assert r["balanced"] == order and r["predicted"] == cl.names(cl.vote(z))
        assignment = [int(a) for a in order.split("|")]
        sums = sorted(
            [table[np.arange(4), k].sum() for k in itertools.permutations(range(4))],
            reverse=True,
        )
        if g == "q4":
            assert num(sums[0], 5) == "0.97468" and num(sums[1], 5) == "0.97251"
        size = g[1] + "B"
        data.append((size, table, assignment))
        for j, values in enumerate(table):
            labels.append(
                [
                    size,
                    fields[j],
                    *(num(t * 100, 2) for t in values),
                    fields[values.argmax()],
                    fields[assignment[j]],
                ]
            )
    record(
        "matrix",
        "paths/crossfit.csv.gz paths/classification",
        ["Size", "True", *fields, "Alone", "One each"],
        labels,
    )
    fig.matrix(OUT / "matrix.pdf", data)
    for ref, numbers in (("same", (52.3, 51.4)), ("other", (51.3, 50.1))):
        for split, q in zip(("assigned", "repeat"), numbers, strict=True):
            assert num(
                100 * share(group("recipe", ref, labels=2, split=split)), 1
            ) == str(q)
    alt = []
    for target, ref, title in (
        ("release", "same", "Opus release"),
        ("recipe", "same", "Qwen recipe, seen size"),
        ("recipe", "other", "Qwen recipe, new size"),
    ):
        baseline = group(target, ref)
        rr = [
            select(
                "paths/alternatives",
                study=target,
                engine=engine,
                source="unseen" if ref == "other" else "same",
            )
            for engine in ("opening", "full")
        ]
        alt.append(
            [
                title,
                *(pct(share(block)) for block in (baseline, *rr)),
                total(rr[1]),
                total(rr[1], "assignment_credit"),
            ]
        )
    record(
        "alternate",
        "paths/classification paths/alternatives",
        ["Prediction", "Ridge", "Lexical 128", "Lexical full", "Separate", "Balanced"],
        alt,
        "lrrrrr",
    )
    for split, center, counts in (
        ("remaining", "raw", (3, 6)),
        ("opposite", "raw", (3, 6)),
        ("assigned", "parent", (4, 8)),
    ):
        v = group("recipe", "other", split=split, centering=center)
        assert (vals(v, "correct"), vals(v, "assignment_credit")) == counts


def external():
    body = []
    for task, name in (
        ("stages", "Training stage"),
        ("mean", "Specialists, Mean"),
        ("sum", "Specialists, Sum"),
        ("mixed", "Mixed RL / student"),
    ):
        for engine, label in (("ridge", "Ridge"), ("full", "Lexical")):
            case = select(
                "paths/alternatives", study=task, engine=engine, source="unseen"
            )
            sub = select("paths/alternatives", study=task, engine=engine, source="same")
            body.append(
                [
                    name,
                    label,
                    pct(share(sub)),
                    pct(share(case)),
                    total(case),
                    total(case, "assignment_credit"),
                ]
            )
    record(
        "projects",
        "paths/alternatives",
        ["Labels", "Rule", "Familiar", "Transfer", "Separate", "Balanced"],
        body,
        "llrrrr",
        (2, 4, 6),
    )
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
        ["Task", "Rule", "To Tülu", "To Olmo", "Tülu stability", "Olmo stability"],
        details,
        "llrrrr",
        (2, 4),
    )
    cases = []
    totals = [0, 0, 0, 0]
    for name, kind, flag in (
        ("Qwen, other sizes", "other", 0),
        ("Other projects", "foreign", 0),
        ("Qwen parents", "other", 1),
        ("Other controls", "foreign", 1),
    ):
        rows = [
            r
            for r in select("paths/choices", model=kind, panel="repeat")
            if int(r["expected"] == "outside") == flag
        ]
        assert all(int(r["family"]) == 45 for r in rows)
        right = sum(r["expected"] == r["decision"] for r in rows)
        no = sum(r["decision"] == "abstain" for r in rows)
        wrong = len(rows) - right - no
        totals[2 * flag] += wrong
        totals[2 * flag + 1] += len(rows)
        cases.append([name, len(rows), right if not flag else "—", wrong, no])
    assert totals == [12, 25, 10, 16]
    record(
        "outside",
        "paths/choices",
        ["Target", "Checkpoints", "Correct", "Wrong label", "Abstain"],
        cases,
        "lrrrr",
        (2,),
    )


def intervals(table, key0="gap", lo="low", hi="high"):
    return tuple(float(table[k]) for k in (key0, lo, hi))


def paths():
    points = []
    labels = []
    for recipe, name in (
        ("merge", "Merge"),
        ("unit", "Unit"),
        ("adaptive", "Adaptive"),
    ):
        for size in ("q2", "q4", "q9"):
            args = {"group": size, "path": recipe, "view": "original"}
            est = intervals(one("paths/timing", panel="initial", **args))
            repeat = one("paths/timing", panel="repeat", **args)
            points.append((name, size[1] + "B", est, float(repeat["gap"])))
            labels.append(
                [name, size[1] + "B", *map(signed, est), signed(repeat["gap"])]
            )
    fig.timing(OUT / "timing.pdf", points)
    record(
        "timing",
        "paths/timing",
        ["Path", "Size", "Initial", "Lower", "Upper", "Prior"],
        labels,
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
            "Cap",
            "References",
            "Alone",
            "Paired",
            "Accuracy",
            "Fixed vs Unit",
            "Adaptive vs fixed",
        ],
        controls,
        "rlrrrrr",
        (2,),
    )
    shifts = []
    for start in (23000, 13000, 3000):
        for shots in (0, 5):
            v = select("paths/pretraining", start=start, shots=shots)
            assert len(v) == 48
            by = {
                (r["size"], r["corpus"], int(r["middle"]) - start): float(r["gap"])
                for r in v
            }
            groups = {(s, c) for s, c, _ in by}
            assert len(groups) == 16 and not any(x == 0 for x in by.values())
            a, b, c = [
                sum(by[s, t, step] > 0 for s, t in groups)
                for step in (40000, 60000, 80000)
            ]
            change = sum(by[s, t, 40000] * by[s, t, 80000] < 0 for s, t in groups)
            if start == 23000:
                assert all(
                    x > 0 for (s, _, _), x in by.items() if s in ("2.8b", "6.9b", "12b")
                )
            shifts.append(
                [f"{start // 1000}k to {start // 1000 + 120}k", shots, a, b, c, change]
            )
    record(
        "windows",
        "paths/pretraining",
        ["Updates", "Shots", "One third", "Half", "Two thirds", "Changed sign"],
        shifts,
        "lrrrrr",
        (2, 4),
    )


def releases():
    versions = ("45", "46", "47", "48", "5", "55")
    pretty = {"45": "4.5", "46": "4.6", "47": "4.7", "48": "4.8", "5": "5", "55": "5.5"}
    edges = {}
    for panel in ("initial", "matched"):
        for r in select("paths/timing", panel=panel, group="opus", view="original"):
            a, b, c = r["path"].split("_")
            for key, u in (((a, b), "ab"), ((b, c), "bc")):
                k = (panel, *key)
                if k in edges:
                    assert edges[k] == float(r[u])
                edges[k] = float(r[u])
    rows = [
        (
            pretty[x] + " to " + pretty[y],
            edges["initial", x, y],
            edges.get(("matched", x, y)),
        )
        for x, y in itertools.pairwise(versions)
    ]
    fig.changes(OUT / "changes.pdf", rows)
    record(
        "changes",
        "paths/timing",
        ["Update", "Initial", "Matched"],
        [(name, num(x), num(y) if y is not None else "—") for name, x, y in rows],
    )
    t = []
    for v in versions[2:]:
        row = one("paths/releases", panel="matched", scope="all", label=v)
        t.append(
            [
                pretty[v],
                *(int(float(row["to_" + j])) for j in versions[2:]),
                pct(float(row["accuracy"])),
            ]
        )
    record(
        "confusion",
        "paths/releases",
        ["True label", "4.7", "4.8", "5", "5.5", "Correct"],
        t,
        "lrrrrr",
    )
    shifts = []
    for kind, name in (
        ("original", "All views"),
        ("masked", "Headings removed"),
        ("first64", "64 characters"),
        ("no_prefix", "Trigrams only"),
        ("same", "Same wording"),
    ):
        row = one("alignment/intervals", edge="5_55", view=kind, contrast="distill")
        shifts.append([name, signed(row["mean"], 3), interval(row, 3)])
    record(
        "projection",
        "alignment/intervals",
        ["Features or pairing", "Score", "Adjusted interval"],
        shifts,
        "lrr",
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


def bounds():
    rows = []
    for title, engine, kind in (
        ("Accuracy", "ridge", "accuracy"),
        ("Sign, 1 reply", "ridge", "sign"),
        ("Sign, 2 replies", "kernel", "sign"),
    ):
        for n in (2, 3):
            score = kind + str(n + 1) if kind == "sign" else kind
            k = "except_two" if n == 2 else "except_three"
            pair = [
                one(
                    "paths/thresholds",
                    engine=engine,
                    panel=panel,
                    score=score,
                    threshold=280,
                )
                for panel in ("initial", "matched")
            ]
            assert all(
                float(z["batch_lower"]) < 0.5
                if kind == "accuracy"
                else float(z["batch_lower"]) == 0
                for z in pair
            )
            rows.append((n, title, *(100 * float(z[k]) for z in pair)))
    rows.sort(key=lambda x: x[0])
    fig.limits(OUT / "limits.pdf", [r[1:] for r in rows])
    record(
        "limits",
        "paths/thresholds",
        ["Sources allowed", "Statistic", "Initial (%)", "Matched (%)"],
        [[n, label, num(a), num(b)] for n, label, a, b in rows],
    )
    detail = []
    for k in (3, 4):
        for panel, title in (("initial", "Initial"), ("matched", "Matched")):
            obs = one(
                "paths/sources",
                panel=panel,
                group="opus",
                test="four",
                view="original",
                k=k,
            )
            alt = one("paths/single", panel=panel, score="sign" + str(k))
            detail.append(
                [
                    title,
                    k,
                    num(obs["score"], 3),
                    num(alt["mean"], 3),
                    pct(float(obs["lower_exception"])),
                    pct(
                        float(
                            alt[
                                "lower_exception_two"
                                if k == 3
                                else "lower_exception_three"
                            ]
                        )
                    ),
                    num(obs["batch_e"]),
                ]
            )
    detail = [[r[0], r[1], r[3], r[2], r[5], r[4], r[6]] for r in detail]
    record(
        "signs",
        "paths/sources paths/single",
        [
            "Panel",
            "Labels",
            "One reply",
            "Two replies",
            "One reply",
            "Two replies",
            "Batch E",
        ],
        detail,
        "lrrrrrr",
        (2,),
    )
    sim = []
    for panel, title in (("initial", "Initial"), ("matched", "Matched")):
        for k in (3, 4):
            z = select("paths/simulation", panel=panel, subset_size=k)
            assert [float(row["specific_fraction"]) for row in z] == [
                0,
                0.25,
                0.5,
                0.75,
                1,
            ]
            sim.append([title, k, *(int(r["passes"]) for r in z)])
    record(
        "simulation",
        "paths/simulation",
        ["Panel", "k", "0%", "25%", "50%", "75%", "100%"],
        sim,
        "lrrrrrr",
        (2,),
    )
    calls = []
    for prefix, tag in (
        ("ridge", "Ridge, 128"),
        ("opening", "Lexical, 128"),
        ("full", "Lexical, full"),
    ):
        for panel, label in (("initial", "Initial"), ("matched", "Matched")):
            if prefix == "ridge":
                r = one("paths/releases", label="all", scope="all", panel=panel)
                q = r["accuracy"]
            else:
                r = one("paths/lexical", panel=panel, engine=prefix)
                q = r["rate"]
            low = one(
                "paths/thresholds",
                panel=panel,
                engine=prefix,
                threshold=280,
                score="accuracy",
            )
            calls.append(
                [
                    tag,
                    label,
                    int(float(r["hits"])),
                    pct(float(q)),
                    pct(float(r["low"])),
                    pct(float(r["high"])),
                    pct(float(low["lower"])),
                ]
            )
    record(
        "external",
        "paths/releases paths/lexical paths/thresholds",
        ["Classifier", "Test panel", "Correct", "Rate", "2.5%", "97.5%", "Lower bound"],
        calls,
        "llrrrrr",
        (2, 4),
    )


def cohorts():
    qlabels = ("Separate", "Centered", "Balanced")
    via = []
    for ref, title in (("same", "Seen"), ("other", "New")):
        values = []
        for n in (1, 4, 16, 48, 96):
            rows = [
                r
                for r in select("paths/budget", panel="shared", problems=n, ref=ref)
                if r["group"] != "opus"
            ]
            assert len(rows) == 3
            vals_n = [vals(rows, k) for k in ("raw", "centered", "joint")]
            values.append([n, *vals_n])
            via.append([title, n, *map(num, vals_n)])
        if ref == "same":
            seen = values
        else:
            new = values
    fig.queries(OUT / "queries.pdf", [seen, new])
    record("queries", "paths/budget", ["Size", "Problems", *qlabels], via)
    allrows = []
    for panel, title in (("shared", "Initial"), ("repeat", "Prior")):
        for ref, label in (("same", "Seen"), ("other", "New")):
            rows = [
                one("paths/cohort", panel=panel, ref=ref, group=q)
                for q in ("q2", "q4", "q9")
            ]
            allrows.append(
                [
                    title,
                    label,
                    *(int(vals(rows, n)) for n in ("raw", "centered", "joint")),
                    *(pct(float(row["stable"])) for row in rows),
                ]
            )
    record(
        "calibration",
        "paths/cohort",
        ["Panel", "Size", "Separate", "Centered", "Balanced", "2B", "4B", "9B"],
        allrows,
        "llrrrrrr",
        (2,),
    )
    sizes = []
    for code, label in (
        ("q2", "Qwen 2B"),
        ("q4", "Qwen 4B"),
        ("q9", "Qwen 9B"),
        ("pooled", "Qwen mean"),
        ("opus", "Opus"),
    ):
        r = one("paths/scale", group=code)
        sizes.append(
            [
                label,
                num(r["distance"]),
                pct(float(r["retain"])),
                pct(float(r["accuracy"])),
            ]
        )
    record(
        "scale",
        "paths/scale",
        ["Target separation", "Mean distance", "Retain Opus", "Expected accuracy"],
        sizes,
        "lrrr",
        (3,),
    )
    assert [
        int(vals(group("recipe", "other", scope=f), "assignment_credit"))
        for f in ("fold0", "fold1")
    ] == [3, 8]
    cols = ["rate", "low", "high"]
    for ref, truth in (
        ("opus", ("70.9", "69.2", "72.5")),
        ("same", ("29.3", "28.8", "29.8")),
        ("other", ("26.0", "25.5", "26.6")),
    ):
        obs = one("paths/precision", panel="shared", ref=ref)
        assert tuple(num(100 * float(obs[s]), 1) for s in cols) == truth
    edits = []
    for t in load("paths/tails"):
        base = one(
            "paths/choices", **{k: t[k] for k in ("model", "panel", "group", "label")}
        )
        if t["decision"] != base["decision"]:
            edits.append(
                (
                    t["group"],
                    t["label"],
                    num(float(base["low"]), 5),
                    num(float(t["low"]), 5),
                )
            )
    assert edits == [("vl9", "mopd", "−0.00021", "0.00040")]
    for arm, expected in (("tu", [200, 253, 245]), ("ol", [224, 244, 235])):
        row = one("paths/lengths", format="repeat", group=arm)
        assert [round(float(row[k])) for k in ("sft", "dpo", "rl")] == expected
    assert (
        sum(
            r["format"] != "repeat" and r["correct"] == "3"
            for r in load("paths/lengths")
        )
        == 1
    )
    for panel, x in (("initial", "46.3"), ("matched", "50.7")):
        assert (
            num(
                100
                * float(
                    one(
                        "paths/thresholds",
                        design="two",
                        panel=panel,
                        score="sign4",
                        threshold=280,
                    )["lower"]
                ),
                1,
            )
            == x
        )


def changed_instruction():
    panels = []
    rows = []
    keys = ("47", "48", "5", "55")
    for cap in (512, 1536):
        series = {}
        for mode, title in (("standard", "Standard"), ("first", "Code first")):
            series_vals = []
            for v, tag in zip(keys, ("4.7", "4.8", "5", "5.5"), strict=True):
                x = one(
                    "paths/code_sensitivity",
                    effect="level",
                    cap=cap,
                    order=mode,
                    first=v,
                )
                obs = intervals(x, "value")
                series_vals.append(obs)
                rows.append([f"{cap:,}", title, tag, *[signed(r, 3) for r in obs]])
            series[mode] = series_vals
        panels.append((cap, series))
    fig.prompt(OUT / "prompt.pdf", panels)
    record(
        "prompt",
        "paths/code_sensitivity",
        ["Cap", "Instruction", "Release", "Score", "Lower", "Upper"],
        rows,
    )
    for cap in (512, 1536):
        edges = select(
            "paths/code_sensitivity", cap=cap, effect="release", order="standard"
        )
        gap = one("paths/code_sensitivity", cap=cap, effect="prompt", first="5")
        assert all(
            -float(gap["high"]) > max(abs(float(z["low"])), abs(float(z["high"])))
            for z in edges
        )
        if cap == 512:
            assert (
                signed(gap["value"], 3) == "−0.354"
                and signed(edges[1]["value"], 3) == "+0.207"
            )
        else:
            assert (
                signed(gap["value"], 3) == "−0.353"
                and signed(edges[1]["value"], 3) == "+0.222"
            )
    rates = []
    for engine, tag in (
        ("ridge", "Ridge, 128"),
        ("opening", "Lexical, 128"),
        ("full", "Lexical, full"),
    ):
        for cap in (512, 1536):

            def get(fit, test, engine=engine, cap=cap):
                z = one("paths/refit", engine=engine, fitted=fit, cap=cap, order=test)
                assert z["calls"] == "384"
                return pct(float(z["rate"]))

            rates.append(
                [
                    tag,
                    f"{cap:,}",
                    get("initial", "standard"),
                    get("initial", "first"),
                    get("standard", "standard"),
                    get("standard", "first"),
                    get("first", "standard"),
                    get("first", "first"),
                ]
            )
    record(
        "refit",
        "paths/refit",
        ["Classifier", "Cap", "Std.", "First", "Std.", "First", "Std.", "First"],
        rates,
        "lrrrrrrr",
        (2, 4),
    )
    records = []
    for r in load("paths/code_transfer"):
        cap = int(r["cap"])
        tag = r["order"] == "first"
        assert int(float(r["hits"])) == (108 if tag else 309)
        other = select("paths/code_confusion", cap=cap, order=r["order"])
        assert vals(other, "changed_call") == (20 if tag else 41)
        records.append(
            [
                f"{cap:,}",
                "Code first" if tag else "Standard",
                int(float(r["hits"])),
                pct(float(r["accuracy"])),
                num(r["sign"], 3),
                pct(float(r["exception360"])),
            ]
        )
    record(
        "oneshot",
        "paths/code_transfer",
        ["Cap", "Instruction", "Correct", "Rate", "Sign", "Exception bound"],
        records,
        "rlrrrr",
        (2,),
    )
    assert [num(float(x["mean"]) * 100, 1) for x in load("paths/accuracy_changes")] == [
        "−52.3",
        "−52.3",
        "0.0",
        "0.0",
    ]
    for p in ("initial", "matched"):
        z = one("paths/boundary", panel=p, subset_size=4, specific_fraction="0.5")
        assert z["replicates"] == "1000" and z["passes"] == "1000"
        assert one("paths/boundary", panel=p, specific_fraction="0.0")["passes"] == "0"


def extra_controls():
    by_version = []
    for v, tag in zip(("47", "48", "5", "55"), ("4.7", "4.8", "5", "5.5"), strict=True):
        row = [tag]
        for setting in ("matched", "alternate"):
            item = one("paths/choices", panel=setting, group="opus", label=v)
            row.extend([signed(item["gap"], 3), interval(item, 3)])
        by_version.append(row)
    record(
        "placement",
        "paths/choices",
        ["Opus", "Assigned", "Adjusted interval", "Reversed", "Adjusted interval"],
        by_version,
        "lrrrr",
    )
    changes = []
    for r in load("paths/accuracy_changes"):
        effect = (
            "Code first minus standard"
            if r["effect"] == "first_minus_standard"
            else "1,536 minus 512 tokens"
        )
        setting = {
            "512": "512 tokens",
            "1536": "1,536 tokens",
            "first": "Code first",
            "standard": "Standard",
        }[r["fixed"]]
        changes.append(
            [
                effect,
                setting,
                *[signed(float(r[k]) * 100, 1) for k in ("mean", "low", "high")],
            ]
        )
    record(
        "effects",
        "paths/accuracy_changes",
        ["Contrast", "Held fixed", "Change", "Lower", "Upper"],
        changes,
        "llrrr",
        (2,),
    )


def graders():
    boxes = []
    rows = []
    for a, b in itertools.pairwise(("45", "46", "47", "48", "5", "55")):

        def name(r):
            return r if len(r) == 1 else r[0] + "." + r[1]

        label = name(a) + " → " + name(b)
        counts = []
        for panel in ("initial", "matched"):
            if panel == "matched" and a in ("45", "46"):
                counts.append(None)
                continue
            r = one(
                "graders/invariance",
                panel=panel,
                first=a,
                second=b,
                grade="pass",
                feature="used_box",
                kind="adjacent",
                match="first",
            )
            vec = [int(r[k]) for k in ("first_only", "second_only", "eligible")]
            counts.append(vec)
            rows.append(
                [label, panel.title(), *vec, r["neither"], r["both"], r["bonferroni"]]
            )
        boxes.append((label, *counts))
    record(
        "boxes",
        "graders/invariance graders/batches graders/matching",
        [
            "Step",
            "Panel",
            "Earlier only",
            "Later only",
            "Paired problems",
            "Neither",
            "Both",
            "Adjusted p",
        ],
        rows,
    )
    fig.boxes(OUT / "boxes.pdf", boxes)

    groups = []
    rows = []
    for measure, name in (
        ("plain", "Plain"),
        ("boxed", "Boxed"),
        ("interaction", "Change"),
    ):
        for panel in ("initial", "matched"):
            r = one("graders/contrasts", panel=panel, measure=measure)
            val = tuple(float(r[k]) for k in ("pp", "low", "high"))
            groups.append((name, panel.title(), val))
            rows.append(
                [
                    name,
                    panel.title(),
                    r["problems"],
                    r["draws_per_release"],
                    r["delta"],
                    signed(val[0]),
                    num(val[1]),
                    num(val[2]),
                ]
            )
    record(
        "referrals",
        "graders/contrasts graders/routing graders/sensitivity",
        [
            "Key",
            "Panel",
            "Problems",
            "Replies per release",
            "Count gap",
            "Gap (pp)",
            "Low",
            "High",
        ],
        rows,
    )
    fig.referrals(OUT / "referrals.pdf", groups)

    cells = []
    for k, title in [
        ("program_fails", "Both fail"),
        ("program_passes", "Both pass"),
        ("program_wins", "Opposite winners"),
    ]:
        r = one("graders/rewards", panel="two", stratum=k)
        cells.append(
            [
                title,
                f"{int(r['pairs']):,}",
                *[
                    {"0": "Tie", "1": "AI", "-1": "Program"}[r[u]]
                    if k != "program_wins"
                    else {"0": "Tie", "1": "Program", "-1": "AI"}[r[u]]
                    for u in ("program", "ai", "after_failure", "pass_bonus")
                ],
            ]
        )
    record(
        "rules",
        "graders/rewards graders/pairs",
        ["Program grade", "Pairs", "Program", "AI", "Second chance", "Pass bonus"],
        cells,
        "lrcccc",
        (2,),
    )

    rows = []
    for key in ("program", "reparsed"):
        t = one("graders/pairs", panel="two", first=key, second="ai")
        rows.append(
            [
                "Original" if key == "program" else "Reparsed",
                *[
                    f"{int(t[k]):,}"
                    for k in (
                        "both_tie",
                        "first_only",
                        "second_only",
                        "same",
                        "opposite",
                    )
                ],
            ]
        )
    record(
        "rankings",
        "graders/pairs graders/coverage graders/missing graders/macro",
        ["Key", "Both tie", "Program only", "AI only", "Same winner", "Opposite"],
        rows,
        "lrrrrr",
    )

    rate = []
    for n in (1, 24, 96, 384):
        row = one("graders/transfer", source="macro", strength="1.0", n=n)
        rate.append(
            [
                n,
                *[
                    num(row[k], 1) + "%"
                    for k in ("known", "transfer", "positive", "ai_as_fallback")
                ],
            ]
        )
    record(
        "sourcecheck",
        "graders/transfer graders/sampling graders/separation",
        [
            "Questions",
            "Known rates",
            "Other sources",
            "Fallback flagged",
            "Direct AI flagged",
        ],
        rate,
        "rrrrr",
    )

    rows = []
    for group, display in (
        ("program", "Checker pass"),
        ("marked", "Marked number"),
        ("last_line", "Final line"),
        ("last", "Last number"),
        ("last_three", "Last three"),
        ("any", "Anywhere"),
    ):
        row = [display]
        for panel in ("initial", "matched"):
            sel = "marked" if group == "program" else group
            v = [
                one("graders/mentions", panel=panel, model=m, sample="all", window=sel)
                for m in ("48", "5")
            ]
            n = int(v[0]["draws"])
            x, y = [
                int(t["program_pass" if group == "program" else "found"]) for t in v
            ]
            row.extend([x, y, signed(100 * (y - x) / n, 1)])
        rows.append(row)
    record(
        "readouts",
        "graders/mentions graders/answers",
        ["Rule", "4.8", "5", "Gap", "4.8", "5", "Gap"],
        rows,
        "lrrrrrr",
        (1,),
    )
    EXHIBITS["readouts"]["header"] = [
        "Rule",
        "Initial 4.8",
        "Initial 5",
        "Initial gap (pp)",
        "Matched 4.8",
        "Matched 5",
        "Matched gap (pp)",
    ]
    tested = select("graders/published", route="ai")
    assert [
        sum(t["direction"] == k for t in tested)
        for k in ("negative", "positive", "near zero")
    ] == [6, 1, 1]
    assert sum(int(r["n"]) for r in load("graders/items")) == 1104
    assert (
        sum(
            r["match"] == "first" and float(r["bonferroni"]) < 0.05
            for r in load("graders/invariance")
        )
        == 4
    )


def render():
    graders()
    extra_controls()
    changed_instruction()
    cohorts()
    identification()
    external()
    paths()
    releases()
    bounds()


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
    for experiment in ("paths", "alignment", "graders"):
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
