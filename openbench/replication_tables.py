"""Reproduce the independent study's figure and tables from the public numerical files."""

import csv
import hashlib
import json
import subprocess
import sys
from statistics import fmean

from calibration_tables import GITHUB, interval, numbers, read, spaced, tabnum, yes
from evidence_figures import axes, bar, dot, extent, fmt, label
from figures import BLUE, GRID, INK, MUTED, RED, RULE, W, chart, line, text

PLAN = "113744dae92b6807bdfe7ec78a65891a3602188193a00d45180cceca347d0aa9"
SIZES = {"q2": "2B", "q4": "4B", "q9": "9B"}
NAMES = {
    "base": "Parent",
    "mean": "Mean",
    "sum": "Sum",
    "label80": "Label 80",
    "norm80": "DN 80",
    "label160": "Label 160",
    "norm160": "DN 160",
}
ALTERNATIVES = ("base", "mean", "sum", "norm80")
PRIMARY = tuple(("label80", b) for b in ALTERNATIVES)


def ranking(out, levels):
    """Show that the student lies between two merges of its own teachers."""
    c = chart(
        out / "merge_rank.pdf",
        144,
        "How do two ways to merge the teachers compare with the student?",
    )
    text(c, 0, 131, "Qwen3.5", 10.35, INK, True)
    text(c, 65, 131, "Rewrite score (points)", 10.35, INK, True)
    labels = [
        ("mean", "Mean", 320, 354, INK, "square", True),
        ("label80", "Student", 372, 419, BLUE, "circle", False),
        ("sum", "Sum", 441, 478, RED, "square", False),
    ]
    for _, name, x, _, color, shape, hollow in labels:
        dot(c, x, 134.5, color, shape, 3.3, hollow)
        text(c, x + 7, 131, name, 9.75, color, True)
    line(c, 0, 121, W, 121, INK, 0.9)

    def axis(t):
        assert -1 <= t <= 6
        return 65 + (t + 1) * 33.8

    for tick in range(-1, 7):
        x = axis(tick)
        line(c, x, 20, x, 121, GRID if tick else MUTED, 0.65 if tick else 0.85)
        text(c, x, 5, fmt(tick, 0), 9.6, MUTED, align="center")
    line(c, 0, 47, W, 47, RULE, 0.65)
    line(c, axis(-1), 20, axis(6), 20, RULE, 0.65)
    for (size, name), y in zip(
        [*SIZES.items(), ("pooled", "Pooled")], [108, 84, 60, 33], strict=True
    ):
        text(c, 0, y - 3.6, name, 10.2, INK, size == "pooled")
        scores = [float(levels["new", size, key]["rewrite"]) for key, *_ in labels]
        assert scores[0] < scores[1] < scores[2]
        line(c, axis(scores[0]), y, axis(scores[-1]), y, RULE, 1.6)
        for value, (_, _, _, x, color, shape, hollow) in zip(
            scores, labels, strict=True
        ):
            dot(c, axis(value), y, color, shape, 3.75, hollow)
            text(
                c,
                x,
                y - 3.6,
                fmt(value, 2),
                10.35,
                color,
                size == "pooled",
                align="right",
            )
    c.save()


def main_figure(out, gaps):
    """Label minus alternative. Use the same scale and show all sizes."""
    c = chart(out / "weighting.pdf", 150, "Does Label score higher at 80 updates?")
    rows = [gaps["new", "pooled", *k] for k in PRIMARY]
    text(c, 0, 136, "Label 80 minus alternative", 10.4, INK, True)
    text(c, 352, 136, "96 situations, pooled", 9.85, INK, True, align="right")
    text(c, 479, 136, "By size", 10, INK, True, align="right")
    text(c, 0, 119, "Alternative", 9.8, MUTED)
    text(c, 84, 119, "Rewrite gap (points)", 9.8, MUTED)
    text(c, 352, 119, "Gap [98.75% interval]", 9.65, MUTED, align="right")
    xs = [393, 436, 479]
    for s, x in zip(SIZES.values(), xs, strict=True):
        text(c, x, 119, s, 9.8, MUTED, align="right")
    ticks = extent(rows, keys=("primary_low", "primary_high"), target=3)
    pos = axes(c, 82, 212, 19, 111, ticks)
    line(c, 0, 111, W, 111, INK, 0.9)
    line(c, 0, 46, W, 46, RULE, 0.75)
    for j, (key, r) in enumerate(zip(PRIMARY, rows, strict=True)):
        y = [100, 79, 58, 32][j]
        focus = j == 3
        color = RED if focus else BLUE
        text(c, 0, y - 3.5, NAMES[key[1]], 10.15, INK, focus)
        bar(
            c,
            y,
            pos,
            r,
            color,
            "square" if focus else "circle",
            keys=("rewrite", "primary_low", "primary_high"),
        )
        label(c, 259, y - 3.5, fmt(r["rewrite"], 2, True), 43, 9.9, color, True)
        msg = "[" + fmt(r["primary_low"], 2) + ", " + fmt(r["primary_high"], 2) + "]"
        label(c, 352, y - 3.5, msg, 90, 9.45, INK, False)
        for s, x in zip(SIZES, xs, strict=True):
            label(
                c,
                x,
                y - 3.5,
                fmt(gaps["new", s, *key]["rewrite"], 2, True),
                40,
                9.5,
                INK,
                False,
            )
    c.save()


def comparisons(gaps, table):
    full, main, components, diagnostic, refs = [], [], [], [], []
    for size in (*SIZES, "pooled"):
        for k, (a, b) in enumerate(PRIMARY):
            row = gaps["new", size, a, b]
            group = SIZES.get(size, "Pooled")
            name = spaced(group, bool(full)) if k == 0 else ""
            fields = "form0 form1 form2 form3 block0 block1"
            full.append(
                [
                    name,
                    NAMES[b],
                    tabnum(row["rewrite"], 2),
                    interval(row, "rewrite_", 2),
                    *numbers(row, fields, 2),
                ]
            )
            if size == "pooled":
                main.append(
                    [
                        NAMES[b],
                        *numbers(row, "rewrite", 2),
                        interval(row, "primary_", 2),
                        *numbers(row, "omit_low omit_high", 2),
                        yes(row),
                    ]
                )
                diagnostic.append(
                    [
                        NAMES[b],
                        *numbers(row, "all_tasks", 2),
                        interval(row, "all_tasks_", 2),
                        *numbers(row, "adjusted", 2),
                        interval(row, "adjusted_", 2),
                        *numbers(row, "concentration", 2),
                        interval(row, "concentration_", 2),
                    ]
                )
                components.append(
                    [
                        NAMES[b],
                        *numbers(
                            row,
                            "instruction others prefix literal shape solve program",
                            2,
                        ),
                    ]
                )
            else:
                assert row["rewrite"] == row[size]
                refs.append(
                    [
                        name,
                        NAMES[b],
                        *numbers(row, "q2 q4 q9", 2),
                        *numbers(row, "placement", 2),
                        interval(row, "placement_", 2),
                    ]
                )
    table("dn_by_size.tex", full)
    table("dn_main.tex", main)
    table("dn_features.tex", components)
    table("dn_measures.tex", diagnostic)
    table("dn_substitute.tex", refs)
    pairs = (
        *PRIMARY,
        ("label160", "norm160"),
        ("label160", "label80"),
        ("norm160", "norm80"),
        ("mean", "base"),
        ("sum", "base"),
        ("sum", "mean"),
    )
    series = []
    for j, (a, b) in enumerate(pairs):
        r = gaps["new", "pooled", a, b]
        v = gaps["repeat", "pooled", a, b]
        series.append(
            [
                spaced(NAMES[a], j in (4, 7)),
                NAMES[b],
                tabnum(r["rewrite"], 2),
                interval(r, "rewrite_", 2),
                *(tabnum(gaps["new", s, a, b]["rewrite"], 2) for s in SIZES),
                tabnum(v["rewrite"], 2),
                interval(v, "rewrite_", 2),
            ]
        )
    table("dn_repeated.tex", series)

    # Hold the contrast fixed as the prompt panel, size and update count vary.
    checks = []
    for metric, fixed, other, description in [
        ("adjusted", "label80", "sum", "Label 80 vs. Sum"),
        ("adjusted", "label80", "norm80", "Label 80 vs. DN 80"),
        ("concentration", "label80", "norm80", "Label 80 vs. DN 80"),
        ("concentration", "label160", "norm160", "Label 160 vs. DN 160"),
        ("concentration", "sum", "mean", "Sum vs. Mean"),
    ]:
        group = []
        for s, t in {**SIZES, "pooled": "Pooled"}.items():
            first = gaps["new", s, fixed, other]
            second = gaps["repeat", s, fixed, other]
            group.append(
                [
                    spaced(description, bool(checks)) if s == "q2" else "",
                    t,
                    tabnum(first[metric], 2),
                    interval(first, metric + "_", 2),
                    tabnum(second[metric], 2),
                    interval(second, metric + "_", 2),
                ]
            )
        checks.extend(group)
    table("dn_adjustment.tex", checks[:8])
    checks[8][0] = checks[8][0].removeprefix(r"\addlinespace[3pt]")
    table("dn_concentration.tex", checks[8:])


def levels_and_counts(root, levels, teachers, table):
    with (root / "counts.csv").open(newline="") as f:
        counts = list(csv.DictReader(f))
    assert len(counts) == 180 and sum(int(r["n"]) for r in counts) == 172800
    check = []
    for s, name in SIZES.items():
        v = teachers["new", s]
        check.append(
            [
                name,
                *numbers(v, "routed uniform advantage", 2),
                interval(v, decimals=2),
                tabnum(teachers["repeat", s]["advantage"], 2),
                interval(teachers["repeat", s], decimals=2),
            ]
        )
    table("dn_assay.tex", check)
    absolute = []
    for j, (m, n) in enumerate(NAMES.items()):
        items = [spaced(n, j in (3, 5))]
        for p in ("new", "repeat"):
            items.extend(
                tabnum(levels[p, s, m]["rewrite"], 2) for s in (*SIZES, "pooled")
            )
        absolute.append(items)
    table("dn_levels.tex", absolute)
    usage = []
    for p in ("new", "repeat"):
        for j, t in enumerate(("math", "code", "if")):
            block = [r for r in counts if (r["panel"], r["task"]) == (p, t)]
            assert len(block) == 30
            values = [
                f"{sum(int(r[k]) for r in block):,}"
                for k in (
                    "n",
                    "empty",
                    "short",
                    "capped",
                    "input_tokens",
                    "output_tokens",
                )
            ]
            usage.append(
                [
                    spaced(p.title(), bool(usage)) if j == 0 else "",
                    ["Solve", "Program", "Rewrite"][j],
                    *values,
                ]
            )
    table("dn_usage.tex", usage)


def transport(root, table):
    with (root / "transfer.csv").open(newline="") as f:
        transfer = list(csv.DictReader(f))
    revised = read(root, "transfer_correction", "left right")
    assert len(transfer) == len(revised) == 9
    rows = []
    for i, r in enumerate(transfer):
        update = revised[r["left"], r["right"]]
        assert update["gap"] == r["gap"]
        assert update["original_low"] == r["adjusted_low"]
        assert update["original_high"] == r["adjusted_high"]
        assert update["original_flag"] == r["flag"] == update["nine_flag"] == "False"
        assert (
            float(update["nine_low"])
            <= float(r["adjusted_low"])
            < float(r["adjusted_high"])
            <= float(update["nine_high"])
        )
        assert abs((float(r["qwen3"]) + float(r["smol"])) / 2 - float(r["gap"])) < 2e-8
        rows.append(
            [
                spaced(NAMES[r["left"]], i in (3, 6)),
                NAMES[r["right"]],
                tabnum(r["gap"], 3),
                interval(r, "adjusted_", 2),
                interval(update, "nine_", 2),
                *numbers(r, "q2 q4 q9 first last", 2),
            ]
        )
    table("dn_transfer.tex", rows)


def verify(gaps, levels, decisions, teachers):
    assert (len(gaps), len(levels), len(teachers)) == (152, 56, 6)
    assert all(
        (float(teachers["new", s]["low"]) > 1e-6)
        == (teachers["new", s]["distinct"] == "True")
        for s in SIZES
    )
    for (p, s, a, b), r in gaps.items():
        w = float(r["rewrite"])
        assert (
            abs(
                w
                - float(levels[p, s, a]["rewrite"])
                + float(levels[p, s, b]["rewrite"])
            )
            < 2e-8
        )
        assert abs(w - float(r["instruction"]) + float(r["others"])) < 2e-8
        assert (
            abs(w - fmean(float(r[k]) for k in ("prefix", "literal", "shape"))) < 2e-8
        )
        if s == "pooled":
            assert (
                abs(w - fmean(float(gaps[p, v, a, b]["rewrite"]) for v in SIZES)) < 2e-8
            )
        main = p == "new" and s == "pooled" and (a, b) in PRIMARY
        assert bool(r["passed"]) == main
        if main:
            assert (r["passed"] == "True") == decisions["comparisons"][b]


def exhibits(ob, out, table, revision):
    for module, args in [
        ("experiments.replication", ["--check"]),
        ("experiments.replication.transfer_correction", []),
        ("experiments.replication.rerun", []),
    ]:
        subprocess.run([sys.executable, "-m", module, *args], cwd=ob, check=True)
    base = ob / "experiments/replication"
    root = base / "results"
    assert json.loads((root / "provenance.json").read_text())["plan"] == PLAN
    gaps = read(root, "comparisons", "panel size left right")
    levels = read(root, "levels", "panel size model")
    teachers = read(root, "teacher_checks", "panel size")
    decisions = json.loads((root / "decision.json").read_text())
    verify(gaps, levels, decisions, teachers)
    ranking(out, levels)
    main_figure(out, gaps)
    comparisons(gaps, table)
    levels_and_counts(root, levels, teachers, table)
    transport(root, table)
    reruns = read(root, "rerun", "score")
    rerun_rows = []
    for key, name in (
        ("rewrite", "Rewrite"),
        ("all_tasks", "All tasks"),
        ("transfer", "Transfer"),
    ):
        r = reruns[key,]
        assert (
            abs(float(r["later"]) - float(r["earlier"]) - float(r["change"])) < 1.1e-7
        )
        rerun_rows.append(
            [
                name,
                *numbers(r, "earlier later change", 3),
                interval(r, decimals=3),
                *numbers(r, "first last", 3),
            ]
        )
    table("dn_rerun.tex", rerun_rows)
    files = (
        subprocess.check_output(
            ["git", "ls-files", "-z", "--", "experiments/replication"], cwd=ob
        )
        .decode()
        .split("\0")
    )
    inputs = {p: hashlib.sha256((ob / p).read_bytes()).hexdigest() for p in files if p}
    (out / "replication_inputs.json").write_text(
        json.dumps(
            {"revision": revision, "plan": PLAN, "inputs": inputs},
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )
    links = {"repstudy": "tree", "repfiles": "blob"}
    (out / "replication_link.tex").write_text(
        "".join(
            "\\newcommand{\\"
            + name
            + "}{"
            + GITHUB
            + "/"
            + kind
            + "/"
            + revision
            + "/experiments/replication}\n"
            for name, kind in links.items()
        )
    )
