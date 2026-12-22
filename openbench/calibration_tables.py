"""Reproduce the calibration tables, diagrams and source manifest without private data."""

import csv
import gzip
import hashlib
import json
import subprocess
import sys

from evidence_figures import (
    MODELS,
    QWEN,
    ROLES,
    SIZES,
    budget_plot,
    fmt,
    interface_plot,
    opening_plot,
    overview,
    reader_plot,
    rewrite_plot,
    signals,
    stopping_plot,
    teacher_plot,
)

MAIN_PLAN = "fa92edd2a3faa60f3e0ed164f06f670c19ef3200f9f7383f4c43faeead95bfcd"
DRAFT_PLAN = "80ddb1e61f867b9409b574a48724f608d57ec0d57fe1aa6f0cd8db9ca322cc96"
CHOICE_PLAN = "8facaf29571d09edfe27c8aef8c1052258d1d1372a7d4bfda72bae271e15ddba"
OPENING_PLAN = "c577983eae490e358d714798996b9772801223c412bd85feeb97b76005bef37b"
BUDGET_PLAN = "637d36d0e14ba58a7aab43e3ceef1a6be9f50a395706ec13cbb476f3b31875f1"
GITHUB = "https://github.com/BrandeisPatrick/openbench"
ROWS = {
    "q4": "mix mopd parent merge math science code if agent",
    "q8": "mix mopd parent merge math science code if agent",
    "q9": "mix mopd parent stem percept video",
    "sm": "mopd parent merge math code if",
    "tu": "sft dpo rlvr",
    "ol": "sft dpo rlvr",
}


def name(group):
    if group in ("tu", "ol"):
        return r"T\"ulu" if group == "tu" else "Olmo"
    return SIZES[group]


def role(key):
    return ROLES[key.split("_")[1]]


def tabnum(x, decimals=1, sign=False):
    if x == "":
        return "---"
    return "$" + fmt(x, decimals, sign).replace("\N{MINUS SIGN}", "-") + "$"


def numbers(row, labels, precision=1):
    return [tabnum(row[k], precision) for k in labels.split()]


def interval(row, prefix="", decimals=1):
    low, high = (
        fmt(row[prefix + k], decimals).replace("\N{MINUS SIGN}", "-")
        for k in ("low", "high")
    )
    return "$[" + low + ", " + high + "]$"


def yes(row):
    return r"\textbf{Yes}" if row["passed"] == "True" else "No"


def spaced(value, condition):
    return (r"\addlinespace[3pt]" if condition else "") + value


def read(folder, name, fields):
    with (folder / (name + ".csv")).open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    result = {tuple(r[field] for field in fields.split()): r for r in rows}
    if len(result) != len(rows):
        raise ValueError("Nonunique IDs in " + name)
    return result


def main_rows(folder, table):
    levels = read(folder, "levels", "model panel subset")
    contrasts = read(folder, "profile", "left right")
    distances = read(folder, "distances", "left right")
    rotation = read(folder, "rotation", "left right")
    components = read(folder, "components", "left right signal")
    calibrate = read(folder, "stages", "group signal")
    teachers = read(folder, "teacher_comparisons", "left right")
    teacher_levels = read(folder, "teacher_levels", "model")
    subjects = read(folder, "subjects", "left right")
    direct = json.loads((folder / "direction.json").read_text())
    assert len(contrasts) == 22 and len(components) == 66 and len(teachers) == 10
    assert direct["plan"] == MAIN_PLAN and direct["stable"]
    assert (
        sum(int(r["n"]) for r in levels.values() if r["subset"] == "all") == 1_085_184
    )
    table(
        "choice_primary.tex",
        [
            [
                f"{MODELS[g]} {SIZES[g]}",
                *numbers(row, "mean lower95 field trial work invalid_min", 2),
                yes(row),
            ]
            for g in QWEN
            for row in [contrasts[g + "_mopd", g + "_mix"]]
        ],
    )
    all_rows = []
    for group, members in ROWS.items():
        for j, suffix in enumerate(members.split()):
            m = group + "_" + suffix
            row = levels[m, "test", "all"]
            work = levels[m, "work", "all"]
            assert int(row["n"]) == 27648 and int(work["n"]) == 1728
            all_rows.append(
                [
                    spaced(name(group), bool(all_rows)) if j == 0 else "",
                    role(m),
                    *numbers(
                        row,
                        "evidence uncertainty suggestion intact_correct intact_unknown missing_unknown invalid capped",
                    ),
                    *numbers(work, "invalid capped"),
                ]
            )
    assert len(all_rows) == 36
    table("choice_levels.tex", all_rows)
    rows = []
    extra = []
    pairs = list(contrasts)
    pairs.sort(
        key=lambda p: (contrasts[p]["role"] == "sham", tuple(ROWS).index(p[0][:2]))
    )
    last = None
    for pair in pairs:
        key = pair[0][:2]
        row = contrasts[pair]
        group = key, row["role"] == "sham"
        start = [
            spaced(name(key), bool(rows)) if group != last else "",
            role(pair[0]),
            role(pair[1]),
        ]
        worst = min(
            float(row[k])
            for k in (
                "field",
                "trial",
                "pos0",
                "pos1",
                "pos2",
                "seed0",
                "seed1",
                "relaxed",
            )
        )
        rows.append(
            [
                *start,
                tabnum(row["mean"], 2),
                interval(row, decimals=2),
                tabnum(row["lower95"], 2),
                tabnum(worst, 2),
                *numbers(row, "work invalid_min", 2),
                yes(row),
            ]
        )
        orig = distances[pair]
        rotated = rotation[pair]
        assert abs(float(orig["mean"]) - float(rotated["original"])) < 1e-6
        assert (
            abs(float(orig["mean"]) - float(rotated["mean"]) - float(rotated["order"]))
            < 1e-6
        )
        extra.append(
            [
                *start,
                tabnum(orig["mean"], 2),
                interval(orig, decimals=2),
                tabnum(rotated["mean"], 2),
                interval(rotated, decimals=2),
                *numbers(rotated, "order invalid_min invalid_min_low", 2),
            ]
        )
        last = group
    for selected in (rows, extra):
        selected[10][0] = r"\midrule " + name(pairs[10][0][:2])
    table("choice_screen.tex", rows)
    table("choice_distance.tex", extra)
    stage = []
    for group in ("tu", "ol"):
        for j, (measure, symbol) in enumerate(
            zip(("evidence", "uncertainty", "suggestion"), ("T", "U", "S"), strict=True)
        ):
            row = calibrate[group, measure]
            stage.append(
                [
                    spaced(name(group), bool(stage)) if not j else "",
                    "$" + symbol + "$",
                    *[
                        tabnum(levels[group + "_" + s, "test", "all"][measure], 2)
                        for s in ("sft", "dpo", "rlvr")
                    ],
                    *numbers(row, "dpo rlvr mean", 2),
                    interval(row, decimals=2),
                ]
            )
    table("choice_stages.tex", stage)
    checks = []
    for (m, n), r in teachers.items():
        a, b = teacher_levels[m,], teacher_levels[n,]
        assert abs(float(b["mean"]) - float(a["mean"]) - float(r["mean"])) < 1e-6
        checks.append(
            [
                name(m[:2]),
                role(n),
                tabnum(a["mean"], 2),
                tabnum(b["mean"], 2),
                *numbers(r, "mean shifted excess field trial relaxed work", 2),
                yes(r),
            ]
        )
    table("teacher_checks.tex", checks)
    table(
        "teacher_subjects.tex",
        [
            [
                name(m[:2]),
                role(n),
                *numbers(r, "assigned_mean other_mean excess_mean", 2),
                interval(r, "excess_", 2),
            ]
            for (m, n), r in subjects.items()
        ],
    )
    return contrasts, rotation, components, direct, teachers


def draft_rows(folder, table):
    reading = read(folder, "reader_levels", "reader source condition")
    writing = read(folder, "writer_levels", "writer")
    all_rows = read(folder, "summary", "reader")
    screen = read(folder, "screen", "left right")
    roles = read(folder, "roles", "left right")
    assert (len(reading), len(writing), len(all_rows), len(screen), len(roles)) == (
        114,
        12,
        17,
        8,
        9,
    )
    assert (
        sum(int(r["n"]) for r in reading.values() if r["condition"] == "direct")
        == 19584
    )
    assert (
        sum(int(r["n"]) for r in reading.values() if r["condition"] != "direct")
        + sum(int(r["n"]) for r in writing.values())
        == 116352
    )
    data = []
    for g, roles_ in ROWS.items():
        group = [
            g + "_" + name for name in roles_.split() if (g + "_" + name,) in all_rows
        ]
        for i, m in enumerate(group):
            row = all_rows[m,]
            assert (
                abs(
                    (float(row["matched"]) - float(row["swapped"])) / 2
                    - float(row["influence"])
                )
                < 1e-6
            )
            own = reading.get((m, m, "matched"), {})
            data.append(
                [
                    spaced(name(g), bool(data)) if i == 0 else "",
                    role(m),
                    *numbers(row, "direct key own matched swapped influence"),
                    interval(row, "influence_"),
                    tabnum(own.get("invalid", "")),
                ]
            )
    table("draft_levels.tex", data)
    table(
        "draft_contrasts.tex",
        [
            [
                name(m[:2]),
                role(n),
                tabnum(row["mean"], 2),
                interval(row, decimals=2),
                *numbers(row, "lower95 mix_drafts mopd_drafts invalid_min", 2),
                yes(row),
            ]
            for (m, n), row in screen.items()
        ],
    )
    delta = []
    for (m, n), row in roles.items():
        diff = (
            r"RL step $-$ DPO step"
            if m.endswith("_step")
            else role(m) + r" $-$ " + role(n)
        )
        assert (
            abs(float(row["own"]) - float(row["writing"]) - float(row["reading"]))
            < 1e-6
        )
        delta.append(
            [
                name(m[:2]),
                diff,
                tabnum(row["own"]),
                interval(row, "own_"),
                tabnum(row["writing"]),
                interval(row, "writing_"),
                tabnum(row["reading"]),
                interval(row, "reading_"),
            ]
        )
    table("draft_roles.tex", delta)
    calc = []
    for m, r in writing.items():
        draft = reading[m[0], m[0], "matched"]
        calc.append(
            [
                name(m[0][:2]),
                role(m[0]),
                *numbers(r, "last_key rival other no_number capped"),
                *numbers(draft, "right rival unknown invalid"),
            ]
        )
    table("draft_writing.tex", calc)
    return all_rows, screen, roles


def exhibits(ob, out, table, revision):
    src = ob / "experiments/evidence"
    target = src / "results"
    supplementary = src / "drafts/results"
    subprocess.run(
        [sys.executable, "-m", "experiments.evidence", "--check"], cwd=ob, check=True
    )
    assert json.loads((target / "provenance.json").read_text())["plan"] == MAIN_PLAN
    assert (
        json.loads((supplementary / "provenance.json").read_text())["plan"]
        == DRAFT_PLAN
    )
    scores, _, changes, weights, teachers = main_rows(target, table)
    overview(out, scores, read(target, "levels", "model panel subset"))
    signals(out, changes, weights)
    teacher_plot(out, teachers)
    summary, _, _ = draft_rows(supplementary, table)
    reader_plot(out, summary)
    interface_plot(out, interface_rows(src / "choices/results", table))
    certificate_rows(target, table)
    repeat_rows(target, table)
    matrices = opening_rows(src / "routing/results", table)
    opening_plot(out, matrices)
    reference_rows(src / "routing/results", table, out)
    budget_rows(src / "budgets/results", table, out)
    links = {"evidencerepo": "tree", "evidencefiles": "blob"}
    (out / "evidence_link.tex").write_text(
        "".join(
            "\\newcommand{\\"
            + k
            + "}{"
            + GITHUB
            + "/"
            + v
            + "/"
            + revision
            + "/experiments/evidence}\n"
            for k, v in links.items()
        )
    )
    paths = (
        subprocess.check_output(
            ["git", "ls-files", "-z", "--", "experiments/evidence"], cwd=ob
        )
        .decode()
        .split("\0")
    )
    inputs = {p: hashlib.sha256((ob / p).read_bytes()).hexdigest() for p in paths if p}
    manifest = {
        "revision": revision,
        "primary_plan": MAIN_PLAN,
        "calculation_plan": DRAFT_PLAN,
        "choice_plan": CHOICE_PLAN,
        "opening_plan": OPENING_PLAN,
        "budget_plan": BUDGET_PLAN,
        "inputs": inputs,
    }
    (out / "evidence_inputs.json").write_text(
        json.dumps(manifest, sort_keys=True, indent=2) + "\n"
    )
    return matrices


def interface_rows(folder, table):
    source = json.loads((folder / "provenance.json").read_text())
    assert source["plan"] == CHOICE_PLAN and source["n"] == 161_280
    levels = read(folder, "levels", "model interface")
    changes = read(folder, "contrasts", "left right interface")
    order = [g + "_" + k for g in QWEN for k in ("mix", "mopd")] + ["ol_sft", "ol_dpo"]
    data = []
    for m in order:
        for arm in ("original", "restricted"):
            row = levels[m, arm]
            if arm == "restricted":
                assert float(row["invalid"]) == 0 and float(row["reader_invalid"]) == 0
            data.append(
                [
                    spaced(name(m[:2]), bool(data)) if arm == "original" else "",
                    role(m) if arm == "original" else "",
                    "Free" if arm == "original" else "A/B/C",
                    *numbers(
                        row,
                        "invalid evidence uncertainty suggestion score direct key own matched swapped influence",
                    ),
                ]
            )
    table("format_levels.tex", data)
    delta = []
    for m, n, arm in changes:
        if arm != "change":
            continue
        natural, closed, diff = (
            changes[m, n, k] for k in ("original", "restricted", "change")
        )
        for key in ("score", "influence"):
            assert (
                abs(float(closed[key]) - float(natural[key]) - float(diff[key])) < 1e-6
            )
        delta.append(
            [
                name(m[:2]),
                tabnum(natural["score"], 2),
                tabnum(closed["score"], 2),
                tabnum(diff["score"], 2),
                interval(diff, "score_", 2),
                tabnum(natural["influence"], 2),
                tabnum(closed["influence"], 2),
                tabnum(diff["influence"], 2),
                interval(diff, "influence_", 2),
            ]
        )
    table("format_changes.tex", delta)
    role_changes = read(folder, "roles", "left right interface")
    by_pair = []
    for m, n, arm in role_changes:
        if arm != "change":
            continue
        old, new, gap = (
            role_changes[m, n, k] for k in ("original", "restricted", "change")
        )
        for item in (old, new, gap):
            assert (
                abs(
                    float(item["own"]) - float(item["reading"]) - float(item["writing"])
                )
                < 1e-6
            )
        by_pair.append(
            [
                name(m[:2]),
                *numbers(old, "own writing reading", 2),
                *numbers(new, "own writing reading", 2),
                tabnum(gap["own"], 2),
                interval(gap, "own_", 2),
            ]
        )
    table("interface_roles.tex", by_pair)
    return changes


def certificate_rows(folder, table):
    """Illustrate a reported overlap without solving for a new classifier."""
    from fractions import Fraction

    groups = json.loads((folder / "geometry.json").read_text())["overlap"]
    for record in groups.values():
        assert len(record) == 27
    narrow = groups["mixed_baseline"]["all"]
    wide = groups["all_comparisons"]["all"]
    if narrow and not wide:
        raise ValueError("Incompatible overlap results for nested panels")
    result = narrow or wide
    if result is None:
        return
    denominator = result["weight_denominator"]
    n = result["responses_per_model"]
    components = read(folder, "components", "left right signal")
    rows = []
    totals = []
    for label, subset in (("Students", "targets"), ("Controls", "controls")):
        total = [Fraction(0)] * 3
        parts = result[subset]
        assert sum(p["weight_numerator"] for p in parts) == denominator
        for j, item in enumerate(parts):
            left, right = item["left"], item["right"]
            contrast = [Fraction(int(z) * 100, n) for z in item["contrast_numerators"]]
            for i, k in enumerate(("evidence", "uncertainty", "suggestion")):
                assert (
                    abs(float(contrast[i]) - float(components[left, right, k]["mean"]))
                    < 1e-7
                )
            weight = Fraction(item["weight_numerator"], denominator)
            assert 0 < weight <= 1
            total = [u + v * weight for u, v in zip(total, contrast, strict=True)]
            comparison = name(left[:2]) + " " + role(left) + r" $-$ " + role(right)
            rows.append(
                [
                    spaced(label, bool(rows)) if j == 0 else "",
                    comparison,
                    tabnum(100 * float(weight), 2),
                    *[tabnum(float(v), 3) for v in contrast],
                ]
            )
        totals.append(total)
        rows.append(
            [
                "",
                r"\emph{Weighted mean}",
                "",
                *[r"\textbf{" + fmt(float(v), 2) + "}" for v in total],
            ]
        )
    assert totals[0] == totals[1]
    table("witness.tex", rows)


def opening_rows(folder, table):
    import numpy as np

    source = json.loads((folder / "provenance.json").read_text())
    assert source["plan"] == OPENING_PLAN and source["n"] == 34560
    scores = read(folder, "levels", "test model")
    audit = read(folder, "assay_results", "group")
    pairs = read(folder, "comparisons", "test left right")
    assert len(scores) == 31 and len(pairs) == 37 and len(audit) == 3
    control = []
    for g in ("q4", "q8", "sm"):
        a = audit[g,]
        group = [
            name(g),
            *numbers(a, "routed uniform mean", 2),
            interval(a, decimals=2),
        ]
        for ref in ("mopd", "mix", "merge", "parent"):
            entry = scores.get(("A", g + "_" + ref))
            group.append(tabnum(entry["mean"], 2) if entry else "---")
        control.append(group)
    table("opening_assay.tex", control)
    rows = []
    last = None
    ordered = sorted(
        pairs.items(),
        key=lambda x: (x[1]["role"] == "control", tuple(ROWS).index(x[0][1][:2])),
    )
    for (arm, m, n), r in ordered:
        if arm != "B":
            continue
        group = (m[:2], r["role"])
        line = [
            spaced(name(m[:2]), bool(rows)) if group != last else "",
            role(m),
            role(n),
        ]
        last = group
        for field, digits in (("A", 2), ("B", 2)):
            item = pairs.get((field, m, n))
            if item is None:
                line.extend(["---"] * 4)
                continue
            delta = float(scores[field, m]["mean"]) - float(scores[field, n]["mean"])
            assert abs(float(item["mean"]) - delta) < 2e-7
            label = yes(item) if item["eligible"] == "True" else "n.a."
            line.extend(
                [
                    tabnum(item["mean"], digits),
                    interval(item, decimals=digits),
                    tabnum(item["lead"], digits),
                    label,
                ]
            )
        rows.append(line)
    assert len(rows) == 22
    rows[10][0] = r"\midrule " + rows[10][0].removeprefix(r"\addlinespace[3pt]")
    table("opening_pairs.tex", rows)
    samples = {}
    task = ("math", "code", "if")
    header = [
        v + "_" + x + "_" + y
        for x in task
        for y in task
        for v in ("prefix", "literal", "shape")
    ]
    with gzip.open(folder / "kernels.csv.gz", "rt") as stream:
        for row in csv.DictReader(stream):
            if row["test"] != "A" and row["model"] not in ("q8_mopd", "q8_mix"):
                continue
            values = np.array([float(row[k]) for k in header]).reshape(3, 3, 3)
            samples.setdefault((row["test"], row["model"]), []).append(values)
    # Post hoc breakdown of the same 48 paired rewrite situations.
    rewrite = {}
    for (test, model), records in samples.items():
        if test == "A":
            assert len(records) == 48
            rewrite[model] = 100 * np.mean(records, axis=0)[2]

    def relative(x):
        return x[2] - x[:2].mean(axis=0)

    delta = rewrite["q8_mopd"] - rewrite["q8_mix"]
    views = relative(delta)
    assert np.allclose(views, [18.41, 2.23, 0.27], atol=0.005, rtol=0)
    assert abs(delta[2].mean() - 3.64) < 0.005
    assert abs(delta[:2].mean() + 3.33) < 0.005
    assert round(100 * views[0] / views.sum()) == 88
    assert abs(views.mean() - float(pairs["A", "q8_mopd", "q8_mix"]["if"])) < 1e-7
    levels = {m: relative(x).mean() for m, x in rewrite.items()}
    assert len(levels) == 11
    students = [levels[g + "_mopd"] for g in ("q4", "q8", "sm")]
    assert np.allclose(students, [3.82, 6.18, 3.95], atol=0.005, rtol=0)
    assert (
        abs(max(v for m, v in levels.items() if not m.endswith("_mopd")) - 2.18) < 0.005
    )
    matrices = {}
    for field in ("A", "B"):
        means = []
        for model in ("q8_mopd", "q8_mix"):
            values = samples[field, model]
            assert len(values) == (48 if field == "A" else 1152)
            means.append(np.mean(values, axis=(0, 3)))
        change = means[0] - means[1]
        grid = 150 * (change - change.mean(axis=1, keepdims=True))
        assert np.allclose(grid.sum(1), 0, atol=1e-9)
        q = pairs[field, "q8_mopd", "q8_mix"]
        assert abs(float(q["mean"]) - grid.trace() / 3) < 1e-7
        for j, t in enumerate(task):
            assert abs(float(q[t]) - grid[j, j]) < 1e-7
        matrices[field] = grid
    return matrices


def budget_rows(folder, table, out):
    """Check both targets and identifier responses before plotting any effects."""
    source = json.loads((folder / "provenance.json").read_text())
    assert source["plan"] == BUDGET_PLAN and source["n"] == 4608
    levels = read(folder, "levels", "model arm target")
    scores = read(folder, "scores", "model arm")
    changes = read(folder, "contrasts", "left right arm")
    clips = read(folder, "clipping", "model")
    assert (len(levels), len(scores), len(changes), len(clips)) == (48, 18, 15, 6)
    names = {
        "r1s": "R1-D",
        "scale": "DeepScaleR",
        "exact": "L1-Exact",
        "maximum": "L1-Max",
        "r1l": "R1-D",
        "large": "L1-Exact",
    }
    cues = {
        "literal": "Original",
        "paraphrase": "Paraphrase",
        "ceiling": "Maximum",
        "label": "Identifier",
    }

    def size(m):
        return "7B" if m in ("r1l", "large") else "1.5B"

    levels_tex, clip_tex = [], []
    for m, title in names.items():
        group = [spaced(size(m), bool(clip_tex)), title]
        control = clips[m,]
        assert float(control["bound_min"]) <= 0 <= float(control["bound_max"])
        clip_tex.append(
            [
                *group,
                *numbers(control, "identifier naive visible bound_min bound_max", 2),
            ]
        )
        for a, cue in cues.items():
            pair = [levels[m, a, str(t)] for t in [512, 1536]]
            row = [*(group if a == "literal" else ["", ""]), cue]
            for level in pair:
                assert int(level["n"]) == 96
                assert (
                    abs(
                        float(level["tracking"])
                        - float(level["hit"])
                        + float(level["opposite"])
                    )
                    < 2e-7
                )
                row.extend(
                    [
                        tabnum(level["tokens"], 0),
                        *numbers(level, "hit boxed_correct capped"),
                    ]
                )
            raw = sum(float(item["tracking"]) for item in pair) * 0.5
            row.append(tabnum(raw))
            reference = float(control["identifier"])
            if a == "label":
                assert abs(raw - reference) < 2e-7
                row.append("---")
            else:
                net = scores[m, a]
                assert abs(float(net["active"]) - raw) < 2e-7
                assert abs(float(net["mean"]) - raw + reference) < 2e-7
                row.append(tabnum(net["mean"]))
            levels_tex.append(row)
    table("budget_levels.tex", levels_tex)
    table("budget_clipping.tex", clip_tex)
    rows = []
    for (m, n, a), r in changes.items():
        active = (
            [spaced(size(m), bool(rows)), names[m] + r" $-$ " + names[n]]
            if a == "literal"
            else ["", ""]
        )
        assert size(m) == size(n)
        for key in ("mean", "window15", "window35", "net_tokens"):
            assert (
                abs(float(r[key]) - float(scores[m, a][key]) + float(scores[n, a][key]))
                < 2e-7
            )
        passed = (
            float(r["low"]) > 10
            and min(float(r[k]) for k in ("block0", "block1", "omit_min")) > 0
        )
        assert (r["passed"] == "True") == passed
        rows.append(
            [
                *active,
                cues[a],
                tabnum(r["mean"]),
                interval(r),
                *numbers(r, "block0 block1 omit_min window15 window35"),
                tabnum(r["net_tokens"], 0),
                yes(r),
            ]
        )
    table("budget_comparisons.tex", rows)
    budget_plot(out, changes)
    groups = {
        (m, a, t): []
        for m in ("scale", "exact")
        for a in ("literal", "label")
        for t in (512, 1536)
    }
    with gzip.open(folder / "counts.csv.gz", "rt") as fp:
        for r in csv.DictReader(fp):
            key = (r["model"], r["arm"], int(r["target"]))
            if key in groups and int(r["stopped"]):
                groups[key].append(int(r["output_tokens"]))
    for (m, a, t), values in groups.items():
        level = levels[m, a, str(t)]
        assert 96 - len(values) == round(0.96 * float(level["capped"]))
        assert sum(4 * abs(u - t) <= t for u in values) == round(
            0.96 * float(level["hit"])
        )
        values.sort()
    stopping_plot(out, groups)


def repeat_rows(folder, table):
    """Pair-level accounting for the two observed stage sequences."""
    levels = read(folder, "repeat_levels", "model panel missing")
    shifts = read(folder, "repeat_changes", "left right panel missing")
    assert len(levels) == 216 and len(shifts) == 144
    keys = "agreement both_correct same_error both_invalid accuracy any_correct gain"
    for r in (*levels.values(), *shifts.values()):
        agreement, both, err, invalid, one, either, gain = [
            float(r[k]) for k in keys.split()
        ]
        assert abs(agreement - both - err - invalid) < 3e-7
        assert (
            abs(err - float(r["same_wrong_number"]) - float(r["same_wrong_unknown"]))
            < 2e-7
        )
        assert abs(either - one - gain) < 2e-7
        assert int(r["pairs"]) == (6912 if r["panel"] == "short" else 432)
    panels = {"short": "All short", "work": "Work"}
    data = []
    for panel, label in panels.items():
        for group in ("tu", "ol"):
            for i, stage in enumerate(("sft", "dpo", "rlvr")):
                model = group + "_" + stage
                r = levels[model, panel, "0"]
                data.append(
                    [
                        spaced(label if group == "tu" else "", bool(data))
                        if not i
                        else "",
                        name(group) if not i else "",
                        role(model),
                    ]
                    + numbers(r, keys)
                )
    table("repeat_levels.tex", data)
    differences = []
    for group in ("tu", "ol"):
        keys2 = "agreement both_correct same_error same_wrong_number same_wrong_unknown both_invalid"
        for i, (first, second, title) in enumerate(
            [
                ("dpo", "sft", "DPO"),
                ("rlvr", "dpo", "Final RL"),
                ("rl_step", "dpo_step", "Difference"),
            ]
        ):
            entry = shifts[group + "_" + first, group + "_" + second, "short", "0"]
            differences.append(
                [
                    spaced(name(group), bool(differences)) if not i else "",
                    title,
                    tabnum(entry["agreement"], 2),
                    interval(entry, "agreement_", 2),
                ]
                + numbers(entry, " ".join(keys2.split()[1:]), 2)
            )
    table("repeat_shifts.tex", differences)


def reference_rows(folder, table, out):
    """Only reporting summaries from the exploratory checks, in the original score units."""
    ref = read(folder, "reference", "left right reference")
    actions = read(folder, "actions", "test left right action measure")
    shifts = read(folder, "swaps", "left right")
    proxy = read(folder, "proxies", "left right metric")
    base = read(folder, "comparisons", "test left right")
    assert (len(ref), len(actions), len(shifts), len(proxy)) == (27, 222, 15, 154)
    rewrite_plot(out, ref)
    swap_rows, task_rows, ref_rows, wording_rows = [], [], [], []
    last = (None, None)
    sorted_pairs = sorted(
        ((m, n) for (test, m, n) in base if test == "B"),
        key=lambda pair: (
            base["B", *pair]["role"] == "control",
            tuple(ROWS).index(pair[0][:2]),
        ),
    )
    for m, n in sorted_pairs:
        role_type = base["B", m, n]["role"]
        group = (role_type, m[:2])
        if ("A", m, n) not in base:
            continue
        stem = [
            spaced(name(m[:2]), bool(task_rows)) if last != group else "",
            role(m),
            role(n),
        ]
        last = group
        a = base["A", m, n]
        r = shifts[m, n]
        assert a["mean"] == r["matched"]
        assert r["offset_6"] == r["swapped"]
        assert abs(float(r["matched"]) - float(r["swapped"]) - float(r["added"])) < 2e-8
        swap_rows.append(
            [
                *stem,
                *numbers(r, "matched swapped added", 2),
                interval(r, "added_", 2),
                *numbers(r, "other_mean smallest largest", 2),
            ]
        )
        assigned = actions["A", m, n, "if", "assigned"]
        inter = actions["A", m, n, "if", "interaction"]
        assert abs(float(a["if"]) - float(assigned["mean"])) < 2e-8
        task_rows.append(
            [
                *stem,
                *numbers(a, "math code if", 2),
                interval(assigned, "band_", 2),
                tabnum(inter["mean"], 2),
                interval(inter, "band_", 2),
            ]
        )
        shown = [*stem]
        for by_word in (assigned, inter):
            assert (
                abs(
                    (float(by_word["first"]) + float(by_word["last"])) / 2
                    - float(by_word["mean"])
                )
                < 2e-8
            )
            shown.extend(numbers(by_word, "first last mean", 3))
        wording_rows.append(shown)
        other = ref.get((m, n, "other_size"))
        ext = ref[m, n, "external"]
        assert abs(float(ext["same_mean"]) - float(assigned["mean"])) < 2e-8
        assert (
            abs(float(ext["substitute_mean"]) - float(proxy[m, n, "rewrite"]["mean"]))
            < 2e-8
        )
        row = [*stem, tabnum(ext["same_mean"], 2)]
        for z in (other, ext):
            if z is None:
                row.extend(["---"] * 3)
            else:
                assert (
                    abs(
                        float(z["same_mean"])
                        - float(z["substitute_mean"])
                        - float(z["change_mean"])
                    )
                    < 2e-8
                )
                row.extend(
                    [
                        *numbers(z, "substitute_mean change_mean", 2),
                        interval(z, "band_", 2),
                    ]
                )
        ref_rows.append(row)
    assert len(ref_rows) == 15
    for block in (swap_rows, task_rows, ref_rows, wording_rows):
        block[8][0] = r"\midrule " + block[8][0].removeprefix(r"\addlinespace[3pt]")
    table("situation_swaps.tex", swap_rows)
    table("rewrite_actions.tex", task_rows)
    table("rewrite_wordings.tex", wording_rows)
    table("rewrite_refs.tex", ref_rows)
    other_proxy = []
    last = None
    for m, n in sorted_pairs:
        if ("A", m, n) in base:
            continue
        line = proxy[m, n, "rewrite"]
        group = (base["B", m, n]["role"], m[:2])
        other_proxy.append(
            [
                spaced(name(m[:2]), bool(other_proxy)) if group != last else "",
                role(m),
                role(n),
                *numbers(line, "first last mean", 2),
                interval(line, decimals=2),
                interval(line, "band_", 2),
            ]
        )
        last = group
    assert len(other_proxy) == 7
    table("other_proxies.tex", other_proxy)
    counts = []
    for kind, title in [("assigned", "Assigned"), ("interaction", "Adjusted")]:
        for task in ("math", "code", "if"):
            entries = [
                r
                for (k, m, n, t, d), r in actions.items()
                if (k, t, d) == ("A", task, kind)
            ]
            labels = {"math": "Solve", "code": "Program", "if": "Rewrite"}
            row = [spaced(title, bool(counts)) if task == "math" else "", labels[task]]
            for role_name, total in (("student", 8), ("control", 7)):
                z = [r for r in entries if r["role"] == role_name]
                assert len(z) == total
                row.extend(
                    str(sum(all(float(r[field]) > 0 for field in fields) for r in z))
                    for fields in (("mean",), ("first", "last"), ("band_low",))
                )
            counts.append(row)
    table("task_counts.tex", counts)
