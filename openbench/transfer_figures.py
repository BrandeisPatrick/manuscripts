"""Reproducible figures and tables for the transfer study."""

import csv
import hashlib
import json
import math
import subprocess
import sys
from decimal import Decimal

from reportlab.lib.colors import HexColor

from figures import (
    BLUE,
    GRID,
    INK,
    MUTED,
    RED,
    RULE,
    WHITE,
    W,
    chart,
    line,
    marker,
    rounded,
    text,
)

FAMILIES = {"q4": "Qwen3 4B", "q8": "Qwen3 8B", "q9": "Qwen3.5 9B", "sm": "SmolLM3 3B"}
ROLES = {
    "parent": "Parent",
    "mix": "Mixed RL",
    "mopd": "MOPD",
    "merge": "Task arithmetic",
    "math": "Math teacher",
    "code": "Code teacher",
    "if": "Instruction teacher",
}


def number(x, digits=1):
    return "$" + rounded(x, digits).replace("−", "-") + "$"


def bounds(row, lo="low", hi="high"):
    v = ", ".join(rounded(row[k]).replace("−", "-") for k in [lo, hi])
    return "$[" + v + "]$"


def accuracy(row, key):
    return number(100 * Decimal(row[key]) / int(row["n_per_condition"]))


def load(root, out):
    """Use only immutable inputs and independently reproduced aggregate tables."""
    subprocess.run(
        [sys.executable, "-m", "experiments.transfer.analyze"], cwd=root, check=True
    )
    subprocess.run(
        [sys.executable, "-m", "experiments.transfer.placement"], cwd=root, check=True
    )
    folder = root / "experiments/transfer"
    tables = {}
    hashes = {}
    for name in [
        "pins.json",
        "protocol.md",
        "problems.tsv",
        "results/provenance.json",
        "results/counts.csv",
        "results/contrasts.csv",
        "results/levels.csv",
        "results/screen.csv",
        "results/planning.csv",
        "placement.md",
        "results/locations.csv",
        "results/order_provenance.json",
        "results/location_totals.csv",
        "results/order_effects.csv",
        "results/parser_contrasts.csv",
    ]:
        path = folder / name
        hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        if name.endswith(".csv"):
            with path.open(newline="") as f:
                tables[path.stem] = list(csv.DictReader(f))
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=root, text=True
    ).strip()
    record = {"revision": commit, "inputs": hashes}
    url = f"https://github.com/BrandeisPatrick/openbench/tree/{commit}/experiments/transfer"
    (out / "transfer_link.tex").write_text(
        r"\newcommand{\transferrepo}{"
        + url
        + "}\n"
        + r"\newcommand{\transferfiles}{"
        + url.replace("/tree/", "/blob/")
        + "/results}\n"
    )
    (out / "transfer_inputs.json").write_text(
        json.dumps(record, sort_keys=True, indent=2) + "\n"
    )
    return tables


def scale(values, width):
    """Axis that includes zero, the five-point screen and every confidence interval."""
    lower = min([-2, *values])
    upper = max([7, *values])
    step = 5 if upper - lower <= 26 else 10
    lower = math.floor(lower / step) * step
    upper = math.ceil(upper / step) * step
    ticks = range(lower, upper + 1, step)
    return lambda v: width * (v - lower) / (upper - lower), ticks


def comparison_plot(out, rows):
    """Aligned group costs and their paired difference on a common percentage-point scale."""
    c = chart(
        out / "transfer.pdf",
        179,
        "Differences in the accuracy cost of a three-line report",
    )
    positions, ticks = scale([float(r[k]) for r in rows for k in ("low", "high")], 147)

    def x(v):
        return 216 + positions(v)

    text(c, 1, 165, "Checkpoints", 10, INK, True)
    text(c, 156, 165, "Report cost (pp)", 10, INK, True, "center")
    text(c, 290, 165, "Difference (pp)", 10, INK, True, "center")
    text(c, 425, 165, "Estimate [95% CI]", 9.8, INK, True, "center")
    text(c, 1, 149, "Model (items)", 9.65, MUTED)
    text(c, 128, 149, "MOPD", 9.5, MUTED, False, "center")
    text(c, 182, 149, "Mixed RL", 9.5, MUTED, False, "center")
    text(c, 290, 149, "MOPD minus mixed RL", 9.4, MUTED, False, "center")
    line(c, 0, 142, W, 142, INK, 0.7)
    line(c, 0, 96, W, 96, RULE, 0.7)
    line(c, x(ticks[0]), 22, x(ticks[-1]), 22, MUTED, 0.65)
    for v in ticks:
        if v == 5:
            continue
        line(c, x(v), 22, x(v), 141, MUTED if v == 0 else GRID, 0.9 if not v else 0.5)
        text(c, x(v), 7, rounded(v, 0), 9.0, MUTED, align="center")
    c.saveState()
    c.setDash([3, 2])
    line(c, x(5), 22, x(5), 141, RED, 1.0)
    c.restoreState()
    if 5 in ticks or x(5) - x(0) >= 13:
        text(c, x(5), 7, "5", 9, RED, True, "center")
    for idx, (row, y) in enumerate(zip(rows, (130, 108, 81, 59, 37), strict=True)):
        color = MUTED if idx < 2 else BLUE
        text(c, 1, y - 3.4, row["name"], 10, INK, idx >= 2)
        for pos, k in [(143, "mopd"), (197, "mix")]:
            text(c, pos, y - 3.5, rounded(row[k]), 10.1, INK, False, "right")
        val, lo, hi = [float(row[k]) for k in ("mean", "low", "high")]
        if not lo <= val <= hi:
            raise ValueError("Unexpected position relative to interval")
        line(c, x(lo), y, x(hi), y, color, 1.6)
        for v in (lo, hi):
            line(c, x(v), y - 3.7, x(v), y + 3.7, color, 1.15)
        c.setFillColor(HexColor(WHITE if idx < 2 else color))
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(1.4)
        c.circle(x(val), y, 3.4, fill=1, stroke=1)
        text(c, 404, y - 3.3, rounded(val), 10, color, True, "right")
        text(
            c,
            479,
            y - 3.3,
            "[" + rounded(lo) + ", " + rounded(hi) + "]",
            9.4,
            INK,
            False,
            "right",
        )
    c.showPage()
    c.save()


def exhibits(repo, out, table, pilot):
    files = load(repo, out)
    levels = {(r["series"], r["model"], int(r["limit"])): r for r in files["levels"]}
    pairs = {
        (r["series"], r["left"], r["right"], int(r["limit"])): r
        for r in files["contrasts"]
    }
    screens = {(r["left"], r["right"]): r for r in files["screen"]}
    if (len(levels), len(pairs), len(screens)) != (42, 44, 8):
        raise ValueError("Missing comparisons")
    previous = {r["model"]: r for r in pilot("results/4b/costs_pp.csv")}
    ref = next(
        r
        for r in pilot("results/4b/comparisons.csv")
        if r["left"] == "MOPD" and r["right"] == "Mix" and r["metric"] == "cost"
    )
    rows = [
        {
            "name": "4B pilot (24)",
            "mopd": previous["MOPD"]["cost"],
            "mix": previous["Mix"]["cost"],
            "mean": ref["mean_pp"],
            "low": ref["low_pp"],
            "high": ref["high_pp"],
        }
    ]
    for series, m, label in (
        ("pilot", "q4", "4B repeat (24)"),
        ("fresh", "q4", "Qwen3 4B (150)"),
        ("fresh", "q8", "Qwen3 8B (150)"),
        ("fresh", "q9", "Qwen3.5 9B (150)"),
    ):
        a, b = m + "_mopd", m + "_mix"
        pair = pairs[series, a, b, 1024]
        left, right = [levels[series, k, 1024]["cost"] for k in (a, b)]
        if abs(float(left) - float(right) - float(pair["mean"])) > 0.00001:
            raise ValueError("Loss mismatch")
        rows.append(dict(pair, name=label, mopd=left, mix=right))
    comparison_plot(out, rows)

    decisions = []
    for m in ("q4", "q8", "q9"):
        name = FAMILIES[m]
        r = screens[m + "_mopd", m + "_mix"]
        decisions.append(
            [
                name,
                *[
                    number(r[k])
                    for k in ("a", "b", "long_a", "long_b", "first", "last")
                ],
            ]
        )
    table("stability.tex", decisions)
    controls = []
    for (left, right), r in screens.items():
        if r["group"] != "control":
            continue
        family, role = left.split("_")
        controls.append(
            [
                FAMILIES[family],
                ROLES[role],
                number(r["mean"]),
                bounds(r),
                number(r["a"]),
                number(r["b"]),
                "Yes" if r["meets_rule"] == "True" else "No",
            ]
        )
    table("controls.tex", controls)
    costs = []
    for fam, group in (
        ("q4", ("parent", "mix", "mopd", "merge")),
        ("q8", ("parent", "mix", "mopd", "merge")),
        ("q9", ("parent", "mix", "mopd")),
        ("sm", ("parent", "mopd", "merge", "math", "code", "if")),
    ):
        for idx, role in enumerate(group):
            key = fam + "_" + role
            r = levels["fresh", key, 1024]
            long = levels["fresh", key, 2048]
            header = "" if idx else FAMILIES[fam]
            if costs and idx == 0:
                header = r"\addlinespace[3pt]" + header
            costs.append(
                [
                    header,
                    ROLES[role],
                    accuracy(r, "plain_correct"),
                    accuracy(r, "report_correct"),
                    accuracy(r, "report_compliant"),
                    accuracy(r, "report_joint"),
                    number(r["cost"]),
                    number(long["cost"]),
                ]
            )
    table("checkpoints.tex", costs)
    merged = []
    for key in ("q4", "q8", "sm"):
        a, b = key + "_mopd", key + "_merge"
        r = pairs["fresh", a, b, 1024]
        alt = pairs["fresh", a, b, 2048]
        merged.append(
            [
                FAMILIES[key],
                number(levels["fresh", a, 1024]["cost"]),
                number(levels["fresh", b, 1024]["cost"]),
                number(r["mean"]),
                bounds(r),
                number(alt["mean"]),
            ]
        )
    table("merge.tex", merged)
    sensitivity = []
    for m in ("q4", "q8", "q9"):
        r = pairs["fresh", m + "_mopd", m + "_mix", 1024]
        sensitivity.append(
            [
                FAMILIES[m],
                number(r["mean"]),
                number(r["strict"]),
                number(r["closed"]),
                bounds(r, "min_leave_topic", "max_leave_topic"),
                bounds(r, "lower_bound", "upper_bound"),
            ]
        )
    table("sensitivity.tex", sensitivity)
    location_exhibits(out, table, files)


def paired_rates(c, x0, y, first, second):
    """Avoid collisions when two scores coincide by placing numbers outside the scale."""
    x1 = x0 + 111
    a = x0 + first * 1.11
    b = x0 + second * 1.11
    for pos, val in [(x0 - 7, first), (x1 + 7, second)]:
        text(
            c,
            pos,
            y - 3.3,
            rounded(val),
            9.6,
            BLUE if pos<x0 else RED,
            False,
            "right" if pos < x0 else "left",
        )
    # Offset marks vertically when the two printed glyphs would touch.
    delta = 3.65 if abs(a - b) < 7.8 else 0
    line(c, a, y + delta, b, y - delta, MUTED, 1.2)
    c.setStrokeColor(HexColor(BLUE))
    c.setFillColor(HexColor(WHITE))
    c.setLineWidth(1.45)
    c.circle(a, y + delta, 3.0, fill=1, stroke=1)
    c.setFillColor(HexColor(RED))
    c.rect(b - 3.1, y - delta - 3.1, 6.2, 6.2, fill=1, stroke=0)


def order_plot(out, observed):
    c = chart(out / "order.pdf", 198, "Changing the location of the result instruction")
    text(c, 1, 184, "Exact result labels", 10, INK, True)
    for x, role, label in [
        (133, "direct", "Result rule first"),
        (291, "explicit", "Report rule first"),
    ]:
        marker(c, x, 187.4, role)
        text(c, x + 9, 184, label, 10, INK)
    line(c, 281.5, 18, 281.5, 178, RULE, 0.7)
    for index, (metric, title) in enumerate(
        [
            ("strict", "Correct on last line (%)"),
            ("anywhere", "Correct on any line (%)"),
        ]
    ):
        x0 = 134 + 195 * index
        text(c, x0 + 55.5, 166, title, 9.55, INK, True, "center")
        marker(c, x0 - 20, 169.5, "direct")
        marker(c, x0 + 131, 169.5, "explicit")
        for tick in [0, 25, 50, 75, 100]:
            pos = x0 + tick * 1.11
            line(c, pos, 18, pos, 158, GRID, 0.7)
            text(c, pos, 4, str(tick), 9, MUTED, False, "center")
        line(c, x0, 18, x0 + 111, 18, RULE, 0.75)
        for i, fam in enumerate(["q4", "q8", "q9"]):
            y = 145 - 47 * i
            for role, cy in (("mix", y), ("mopd", y - 19)):
                if not index:
                    if role == "mix":
                        text(c, 1, cy - 3.3, fam[-1] + "B", 10.25, INK, True)
                    text(c, 26, cy - 3.3, ROLES[role], 10.0, INK)
                values = [
                    100 * int(observed[fam + "_" + role, k][metric]) / 900
                    for k in ("original", "moved")
                ]
                paired_rates(c, x0, cy, *values)
    for y in (159, 112, 65):
        line(c, 0, y, W, y, RULE if y < 159 else INK, 0.6)
    text(c, 1, 166, "Checkpoint", 10, INK, True)
    c.showPage()
    c.save()


def location_exhibits(out, table, files):
    observed = {
        (r["model"], r["form"]): r
        for r in files["location_totals"]
        if r["limit"] == "1024"
    }
    effects = {
        (r["model"], r["metric"]): r
        for r in files["order_effects"]
        if r["limit"] == "1024"
    }
    parsers = {
        (r["left"][:2], r["metric"], r["wording"]): r
        for r in files["parser_contrasts"]
        if r["limit"] == "1024"
    }
    screens = {(r["left"], r["right"]): r for r in files["screen"]}
    wording_contrasts(out, screens, parsers)
    order_plot(out, observed)
    changes = []
    raw = []
    parser = []
    for f in ("q4", "q8", "q9"):
        row = [FAMILIES[f]]
        for metric in ("correct", "strict", "anywhere"):
            r = parsers[f, metric, "pooled"]
            row.extend((number(r["mean"]), bounds(r)))
        parser.append(row)
        for role in ("mix", "mopd"):
            key = f + "_" + role
            name = f[-1] + "B" if role == "mix" else ""
            entry = [name, ROLES[role]]
            for metric in ("strict", "anywhere", "location_gap"):
                r = effects[key, metric]
                entry.extend([number(r["mean"]), bounds(r)])
            changes.append(entry)
            r = observed[key, "report_b"]
            raw.append(
                [
                    name,
                    ROLES[role],
                    *[
                        r[k]
                        for k in (
                            "correct",
                            "strict",
                            "anywhere",
                            "displaced",
                            "label_only",
                            "joint",
                        )
                    ],
                ]
            )
    table("order_effects.tex", changes)
    table("locations.tex", raw)
    table("parsers.tex", parser)


def wording_contrasts(out, screens, parsers):
    """Put the two prompt estimates on one axis and keep the deadline checks beside it."""
    c = chart(
        out / "contrast.pdf",
        135,
        "Dependence of the report cost gap on instruction wording",
    )
    text(c, 1, 122, "Model", 10, INK, True)
    text(c, 143, 122, "MOPD − mixed RL cost (pp)", 9.6, INK, True, "center")
    for x, title in [(275, "1,024"), (352, "2,048"), (435, "Pooled draws")]:
        text(c, x, 122, title, 10, INK, True, "center")
    for x, message, kind in [
        (73, "Original A", "direct"),
        (160, "Reworded B", "explicit"),
    ]:
        marker(c, x, 106, kind)
        text(c, x + 9, 102.8, message, 9.3, INK)
    positions = [256, 293, 333, 370, 413, 455]
    for x, msg in zip(positions, ("A", "B", "A", "B", "1–3", "4–6"), strict=True):
        text(c, x, 102.7, msg, 9.5, MUTED, True, "center")
    for y in (95, 69, 43):
        line(c, 0, y, W, y, INK if y == 95 else GRID, 0.7)
    for x in [234, 313, 391]:
        line(c, x, 17, x, 132, RULE, 0.6)

    def at(v):
        return 72 + 2.4 * (v + 17)

    for tick in [-10, 0, 10, 20, 30, 40]:
        x = at(tick)
        line(c, x, 17, x, 94, MUTED if tick == 0 else GRID, 0.7)
        text(c, x, 4, rounded(tick, 0), 9, MUTED, False, "center")
    line(c, at(-17), 17, at(46), 17, RULE, 0.7)
    for i, fam in enumerate(("q4", "q8", "q9")):
        y = 82 - 26 * i
        text(c, 1, y - 3.4, FAMILIES[fam], 9.8, INK, True)
        s = screens[fam + "_mopd", fam + "_mix"]
        for x, key in zip(
            positions, ("a", "b", "long_a", "long_b", "first", "last"), strict=True
        ):
            text(
                c, x + 12, y - 3.4, rounded(s[key]), 10, INK, key in ("a", "b"), "right"
            )
        for j, (word, col, kind) in enumerate(
            [("A", BLUE, "direct"), ("B", RED, "explicit")]
        ):
            r = parsers[fam, "correct", word]
            avg, lo, hi = [float(r[k]) for k in ("mean", "low", "high")]
            if (
                abs(avg - float(s[word.lower()])) > 1e-5
                or not -17 <= lo <= avg <= hi <= 46
            ):
                raise ValueError("Unexpected wording contrast")
            level = y + 5 - j * 10
            line(c, at(lo), level, at(hi), level, col, 1.4)
            for v in (lo, hi):
                line(c, at(v), level - 2.6, at(v), level + 2.6, col, 1)
            c.setStrokeColor(HexColor(col))
            c.setLineWidth(1.35)
            if kind == "direct":
                c.setFillColor(HexColor(WHITE))
                c.circle(at(avg), level, 2.65, fill=1, stroke=1)
            else:
                c.setFillColor(HexColor(col))
                c.rect(at(avg) - 2.75, level - 2.75, 5.5, 5.5, fill=1, stroke=0)
    c.showPage()
    c.save()
