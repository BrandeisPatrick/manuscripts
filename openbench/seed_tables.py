"""Display the separately documented reanalysis of public question scores."""

import hashlib
import json
import subprocess
import sys

from calibration_tables import GITHUB, interval, numbers, read, spaced, tabnum
from evidence_figures import axes, bar, dot, fmt, label
from figures import BLUE, GRID, INK, MUTED, RED, RULE, W, chart, line, text

ALTERNATIVES = {"dn_label": "Label", "dn_fixed": "Common", "dn_frozen": "Initial"}
REFS = {"same": "Same size", "other": "Other sizes"}
CONTROLS = {
    "dn_label": "DN",
    "fixed_label": "Common",
    "frozen_label": "Initial",
    "rerun_label": "Rerun",
    "math_only_label": "Math only",
    "if_only_label": "Instructions only",
}
PAIRED = {
    "same_minus_other": "Same size $-$ other sizes",
    "instructions_minus_math": "Instructions only $-$ math only",
    "joint_minus_instructions": "Common $-$ instructions only",
    "joint_minus_math": "Common $-$ math only",
    "interaction": "Interaction",
    "dn_minus_instructions": "DN $-$ instructions only",
}
SIZES = ("2B", "4B", "9B")
SOURCE = "7a973203a765f6d54ec6e5457debd5015f90b667"


def plot(out, data):
    c = chart(
        out / "seeds.pdf", 176, "Do the same questions improve across training runs?"
    )
    text(c, 0, 162, "DN minus", 10.15, INK, True)
    text(c, 76, 162, "Reference", 10.15, INK, True)
    text(c, 166, 162, "Accuracy per reference SD", 9.9, INK, True)
    text(c, 479, 162, "Slope [99.17% interval]", 10, INK, True, "right")
    text(c, 0, 147, "Alternative", 9.45, MUTED)
    text(c, 76, 147, "Model size", 9.45, MUTED)
    text(c, 166, 147, "Change in percentage points", 9.45, MUTED)
    text(c, 479, 147, "1,243 paired questions", 9.45, MUTED, False, "right")
    pos = axes(c, 166, 342, 18, 139, [-2, -1, 0, 1, 2, 3, 4, 5])
    line(c, 0, 139, W, 139, INK, 0.9)
    for i, (key, title) in enumerate(ALTERNATIVES.items()):
        y = 128 - 40 * i
        if i:
            line(c, 0, y + 11, W, y + 11, RULE, 0.7)
        text(c, 0, y - 12.4, title, 10.2, INK, True)
        for j, (side, tag) in enumerate(REFS.items()):
            r = data["16384", side, key, "pooled"]
            assert -2 < float(r["adjusted_low"]) < float(r["adjusted_high"]) < 5
            color = RED if j else BLUE
            mid = y - 18 * j
            text(c, 76, mid - 3.5, tag, 9.65, INK)
            bar(
                c,
                mid,
                pos,
                r,
                color,
                "square" if j else "circle",
                keys=("estimate", "adjusted_low", "adjusted_high"),
                size=2.8,
            )
            label(c, 387, mid - 3.4, fmt(r["estimate"], 2, True), 39, 10, color, True)
            msg = (
                "["
                + fmt(r["adjusted_low"], 2)
                + ", "
                + fmt(r["adjusted_high"], 2)
                + "]"
            )
            label(c, 479, mid - 3.4, msg, 89, 9.55, INK, False)
    c.save()


def tabulate(data, changes, table):
    main = []
    checks = []
    seeds = []
    domains = []
    for side, tag in REFS.items():

        def get(k, subset="pooled", cap="16384", ref=side):
            return data[cap, ref, k, subset]

        for j, (k, n) in enumerate(ALTERNATIVES.items()):
            r = get(k)
            size_values = [tabnum(get(k, v)["estimate"], 2) for v in SIZES]
            main.append(
                [
                    spaced(tag, bool(main)) if not j else "",
                    n,
                    tabnum(r["estimate"], 2),
                    interval(r, "adjusted_", 2),
                    *size_values,
                    tabnum(get(k, cap="8192")["estimate"], 2),
                ]
            )
            domains.append(
                [
                    spaced(tag, bool(domains)) if not j else "",
                    n,
                    *numbers(
                        r,
                        "math code instructions omit_math omit_code omit_instructions",
                        2,
                    ),
                ]
            )
        for j, (k, n) in enumerate(CONTROLS.items()):
            r = get(k)
            checks.append(
                [
                    spaced(tag, bool(checks)) if not j else "",
                    n,
                    *(
                        tabnum(
                            data.get(("16384", side, k, s), {}).get("estimate", ""), 2
                        )
                        for s in SIZES
                    ),
                    tabnum(r["estimate"], 2),
                    interval(r, decimals=2),
                ]
            )
        for j, k in enumerate(("dn_label", "dn43_label", "dn44_label")):
            r = get(k)
            other = get(k, cap="8192")
            seeds.append(
                [
                    spaced(tag, bool(seeds)) if not j else "",
                    r["held_seed"],
                    tabnum(r["estimate"], 2),
                    interval(r, decimals=2),
                    *(tabnum(get(k, s)["estimate"], 2) for s in SIZES),
                    tabnum(other["estimate"], 2),
                    interval(other, decimals=2),
                ]
            )
    table("seed_main.tex", main)
    table("seed_controls.tex", checks)
    table("seed_holds.tex", seeds)
    table("seed_domains.tex", domains)
    paired = []
    for index, (k, n) in enumerate(PAIRED.items()):
        line = [spaced(n, index == 1)]
        for cap in ("16384", "8192"):
            r = changes[cap, k]
            line.extend([tabnum(r["estimate"], 2), interval(r, "adjusted_", 2)])
        paired.append(line)
    table("seed_paired.tex", paired)


def position_rows(root, main, paired, table):
    values = read(root, "positions", "cap reference contrast size")
    assert len(values) == 164
    for (cap, ref, key, size), r in values.items():
        parent = paired[cap, key] if ref == "paired" else main[cap, ref, key, size]
        assert abs(float(parent["estimate"]) - float(r["original"])) < 1.1e-7
        assert (
            abs(float(r["original"]) - float(r["estimate"]) - float(r["drop_estimate"]))
            < 2.0e-7
        )
    rows = []
    for j, (side, k, sz, title) in enumerate(
        [
            *(("same", "dn_label", s, s + " DN $-$ Label") for s in SIZES),
            ("same", "dn_label", "pooled", "DN $-$ Label"),
            ("other", "dn_label", "pooled", "DN $-$ Label, other sizes"),
            ("same", "fixed_label", "pooled", "Common $-$ Label"),
            ("same", "frozen_label", "pooled", "Initial $-$ Label"),
            ("same", "rerun_label", "pooled", "Rerun $-$ Label"),
            ("same", "dn_fixed", "pooled", "DN $-$ Common"),
            ("same", "dn_frozen", "pooled", "DN $-$ Initial"),
            ("paired", "same_minus_other", "pooled", PAIRED["same_minus_other"]),
            (
                "paired",
                "instructions_minus_math",
                "pooled",
                PAIRED["instructions_minus_math"],
            ),
        ]
    ):
        r = values["16384", side, k, sz]
        digits = 3 if k == "dn_fixed" else 2
        rows.append(
            [
                spaced(title, j in (3, 5, 8, 10)),
                tabnum(r["original"], 2),
                tabnum(r["estimate"], digits),
                interval(r, decimals=2),
                tabnum(r["drop_estimate"], 2),
                interval(r, "drop_", 2),
            ]
        )
    table("seed_positions.tex", rows)


SUBSETS = {
    "dn_label": "DN > Label",
    "fixed_label": "Common > Label",
    "dn_fixed": "DN > Common",
    "dn_frozen": "DN > Initial",
    "above_all": "DN above all three",
    "rerun_label": "Rerun > Label",
}


def budget_figure(out, results):
    c = chart(
        out / "subsamples.pdf",
        206,
        "How often did each model rank higher on the selected questions?",
    )
    text(c, 0, 192, "Share of selections (%)", 10.65, INK, True)
    dot(c, 157, 195, BLUE, size=2.8)
    text(c, 166, 192, "150 questions", 9.9, INK)
    dot(c, 257, 195, RED, "square", 2.6)
    text(c, 266, 192, "1,243 questions", 9.9, INK)
    text(c, 478, 192, "5,000 selections", 9.8, MUTED, False, "right")
    line(c, 0, 184, W, 184, INK, 0.85)
    text(c, 0, 162, "Positive slope", 10.05, INK, True)
    levels = [132, 112, 88, 68, 44, 24]
    for y in [144, 100, 56, 34]:
        line(c, 0, y, W, y, INK if y == 144 else RULE, 0.75 if y == 144 else 0.5)
    for y, title in zip(levels, SUBSETS.values(), strict=True):
        text(c, 0, y - 3.5, title, 9.8, INK, title == "DN > Common")
    line(c, 294, 10, 294, 180, RULE, 0.65)
    for j, (name, heading) in enumerate(
        [("same", "Same-size references"), ("other", "Other-size references")]
    ):
        x = 119 + 184 * j
        text(c, x + 79, 169, heading, 10, INK, True, "center")
        for k in (0, 50, 100):
            location = x + k * 0.84
            if k == 50:
                # The joint ranking has no even-split benchmark.
                for start, stop in ((12, 34), (56, 144)):
                    line(c, location, start, location, stop, MUTED, 0.85)
            else:
                line(c, location, 12, location, 144, GRID, 0.85)
            text(c, location, 150, str(k) + "%", 9.05, MUTED, False, "center")
        numx = [x + 126, x + 166]
        for h, title in enumerate(("150", "1,243")):
            text(c, numx[h], 150, title, 9.55, BLUE if h == 0 else RED, True, "right")
        for y, k in zip(levels, SUBSETS, strict=True):
            values = [
                float(results[n, name, "pooled", k]["percent"]) for n in ("150", "1243")
            ]
            a, b = [x + 0.84 * v for v in values]
            line(c, a, y + 3.5, b, y - 3.5, RULE, 1)
            dot(c, a, y + 3.5, BLUE, "circle", 2.2)
            dot(c, b, y - 3.5, RED, "square", 2.15)
            for x0, v, col in zip(numx, values, (BLUE, RED), strict=True):
                text(c, x0, y - 3.35, fmt(v, 1), 10, col, k == "dn_fixed", "right")
    c.save()


def smaller_study(root, out, table):
    rows = read(root, "subsamples", "questions reference size comparison")
    assert len(rows) == 96
    for row in rows.values():
        assert int(row["replicates"]) == 5000
        assert abs(int(row["positive"]) / 50 - float(row["percent"])) < 1e-8
    budget_figure(out, rows)
    # Group the four DN rankings together for the two-tier table header.
    columns = (
        "dn_label",
        "dn_fixed",
        "dn_frozen",
        "above_all",
        "fixed_label",
        "rerun_label",
    )
    assert set(columns) == set(SUBSETS)
    blocks = []
    for g, tag in REFS.items():
        for n in ("150", "1243"):
            for j, size in enumerate((*SIZES, "pooled")):
                word = spaced(tag, g != "same") if j == 0 and n == "150" else ""
                if j == 0 and n == "1243":
                    word = r"\addlinespace[3pt]"
                blocks.append(
                    [
                        word,
                        f"{int(n):,}" if not j else "",
                        "Pooled" if size == "pooled" else size,
                        *(tabnum(rows[n, g, size, k]["percent"], 1) for k in columns),
                    ]
                )
    table("seed_subsets.tex", blocks)


def exhibits(ob, out, table, revision):
    for module in (
        "experiments.weighting",
        "experiments.weighting.sensitivity",
        "experiments.weighting.positions",
        "experiments.weighting.subsamples",
    ):
        subprocess.run([sys.executable, "-m", module], cwd=ob, check=True)
    base = ob / "experiments/weighting"
    root = base / "results"
    meta = json.loads((root / "provenance.json").read_text())
    assert meta["revision"] == SOURCE and meta["questions"] == 1243
    assert meta["checkpoints_used"] == 31 and meta["draws_in_selected_cells"] == 1199576
    data = read(root, "projections", "cap reference contrast size")
    changes = read(root, "sensitivity", "cap comparison")
    assert (len(data), len(changes)) == (152, 12)
    for (c, r, k, g), row in data.items():
        if g == "pooled":
            vals = [
                float(data[c, r, k, n]["estimate"]) for n in SIZES[: int(row["sizes"])]
            ]
            assert abs(sum(vals) / len(vals) - float(row["estimate"])) < 1.1e-7
        if k in ("dn_fixed", "dn_frozen"):
            assert (
                abs(
                    float(data[c, r, "dn_label", g]["estimate"])
                    - float(data[c, r, k[3:] + "_label", g]["estimate"])
                    - float(row["estimate"])
                )
                < 2e-7
            )
    assert [k for k, r in data.items() if r["passed"] == "True"] == [
        ("16384", "same", "dn_label", "pooled")
    ]
    plot(out, data)
    tabulate(data, changes, table)
    position_rows(root, data, changes, table)
    smaller_study(root, out, table)
    names = (
        subprocess.check_output(
            ["git", "ls-files", "-z", "--", "experiments/weighting"], cwd=ob
        )
        .decode()
        .split("\0")
    )
    paths = {f: hashlib.sha256((ob / f).read_bytes()).hexdigest() for f in names if f}
    (out / "seed_inputs.json").write_text(
        json.dumps(
            {"revision": revision, "source": SOURCE, "inputs": paths},
            indent=2,
            sort_keys=True,
        )
        + "\n"
    )
    (out / "seed_link.tex").write_text(
        "\\newcommand{\\seedfiles}{"
        + GITHUB
        + "/blob/"
        + revision
        + "/experiments/weighting}\n"
    )
