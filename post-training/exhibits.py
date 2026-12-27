"""Regenerate the typeset and reflowable exhibits from the frozen numerical record."""

import csv
import hashlib
import json
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "generated"
OUT.mkdir(exist_ok=True)
TABLES = {}
STUDY = "157f246d228680c888c82cf1b5d5bd2d9f65a558"
REVISION = "b3f484a284d1b24c48a7fc0f06107f58aaadc13d"


def csv_rows(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fixed(n, digits=2):
    return f"{Decimal(str(n)).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP):.{digits}f}"


def delta(n, digits=2):
    v = fixed(abs(n), digits)
    return v if float(v) == 0 else ("+" if n > 0 else "−") + v


def short(text):
    return str(text).replace("−", "$-$").replace("%", r"\%").replace("&", r"\&")


def emit(name, header, rows, source, *, align=None, custom=None, breaks=(), bands=None):
    cells = [[str(x) for x in r] for r in rows]
    if not cells or not all(len(r) == len(header) for r in cells):
        raise ValueError(name)
    if name in TABLES:
        raise ValueError("Duplicate exhibit")
    TABLES[name] = {"header": header, "rows": cells, "source": source}
    if not align:
        return
    content = [
        r"\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}" + align + r"@{}}",
        r"\toprule",
    ]
    if bands:
        content.extend(bands[0])
    content += [
        " & ".join(
            r"\textbf{" + short(x) + "}" for x in (bands[1] if bands else header)
        )
        + r" \\",
        r"\midrule",
    ]
    for n, r in enumerate(cells):
        if n in breaks:
            content.append(r"\midrule")
        content.append(
            " & ".join((custom or {}).get((n, j), short(x)) for j, x in enumerate(r))
            + r" \\"
        )
    content += [r"\bottomrule", r"\end{tabular*}"]
    (OUT / (name + ".tex")).write_text("\n".join(content) + "\n", encoding="utf-8")


def early(data):
    rules = []
    examples = ("35", "4 × 9 = 36", "36 (boxed)", "4 × 9 = 36 (boxed)")
    for reply, (m, j) in zip(examples, ((0, 0), (0, 1), (1, 0), (1, 1)), strict=True):
        rules.append([reply, m, j, m, max(m, j), f"{m * (1 + j) / 2:g}"])
    emit(
        "rules",
        ["Example reply", "Program grade", "AI grade", "Program", "Rescue", "Bonus"],
        rules,
        ["factorial/grades.py"],
        align="lccccc",
        custom={
            (0, 0): "$35$",
            (1, 0): r"$4\times 9=36$",
            (2, 0): r"$\boxed{36}$",
            (3, 0): r"$4\times 9=\boxed{36}$",
        },
    )
    valid = data["validation"]
    audit = valid["audit"]
    support = valid["support"]
    checks = []
    for k, label in zip(
        ("00", "01", "10", "11"),
        ("Neither passes", "AI only", "Program only", "Both pass"),
        strict=True,
    ):
        checks.append(
            [
                label,
                support["cells"][k],
                audit["counts"][k],
                audit["agreements"][k],
                audit["counts"][k] - audit["agreements"][k],
            ]
        )
    checks.append(
        [
            "Total",
            support["count"],
            audit["n"],
            audit["agree"],
            audit["n"] - audit["agree"],
        ]
    )
    emit(
        "validation",
        ["Grade outcome", "Replies", "Audited", "Agree", "Disagree"],
        checks,
        ["grading_results/validation.json.gz", "grading_results/validation_audit.csv"],
        align="lrrrr",
        breaks=(4,),
    )

    power = []
    sim = {
        (float(x["pseudocount"]), int(x["full_credit_weight"]), x["rule"]): x
        for x in data["sensitivity"]
    }
    for alpha, scale in ((0, 4), (0, 2), (0.5, 4), (0.5, 2)):
        program, rescue, bonus = [
            sim[alpha, scale, k] for k in ("program", "rescue", "bonus")
        ]
        assert all(int(z["replicates"]) == 2048 for z in (program, rescue, bonus))
        power.append(
            [
                f"{alpha:g}",
                str(scale),
                f"{int(rescue['negative']):,}",
                f"{int(bonus['positive']):,}",
                int(program["negative"]) + int(program["positive"]),
            ]
        )
    emit(
        "sensitivity",
        ["Added per cell", "Weight", "Rescue (−)", "Bonus (+)", "Program (either)"],
        power,
        ["grading_results/sensitivity.csv"],
        align="lrrrr",
        breaks=(2,),
    )


PROCEDURES = {"weighted": "SFT", "dpo": "DPO"}
RULES = ("program", "rescue", "bonus")
NAMES = {"hybrid": "AI added", "program": "Program", "abstain": "Abstain"}
ANALYSES = {
    "six_blocks": "Primary",
    "simple": "Five features",
    "no_graders": "No parent or grades",
    "same_method": "Same procedure",
    "other_method": "Other procedure",
    "without_length": "Omit length",
    "length_only": "Length only",
}


def source(*names):
    return ["grading_results/results/" + k for k in names]


def study(record):
    from figures import distances, rates, rescue

    data = record["main"]
    exposed = data["training"]["comparisons"]
    inputs = []
    for r in RULES[1:]:
        for target in ["program", "proxy"]:
            h = exposed[r + "_vs_" + target]
            inputs.append(
                [
                    r.title(),
                    "Program" if target == "program" else "Proxy",
                    f"{h['unequal_grades']:,}",
                    str(h["weight_groups"]),
                    fixed(h["mean_tv"] * 100, 2),
                    h["order_groups"],
                    f"{h['pair_changes']:,}",
                ]
            )
    emit(
        "inputs",
        ["Rule", "Comparator", "Rewards", "SFT", "TV (%)", "DPO", "Pairs"],
        inputs,
        source("training.json"),
        align="llrrrrr",
        breaks=(2,),
    )
    calls = {
        (r["method"], r["rule"]): r
        for r in data["decisions"]
        if r["analysis"] == "six_blocks" and r["actual"] != "control"
    }
    by_condition = {(r["role"], r["method"], r["rule"]): r for r in data["profiles"]}
    parent = by_condition["parent", "none", "none"]
    chart = []
    profiles = []
    a = []
    b = []
    signal = []
    for m, method in PROCEDURES.items():
        for r in RULES:
            name = r.title()
            item = calls[m, r]
            ratio = item["nearest"] / item["radius"]
            show = fixed(ratio, 2)
            if show == "1.00":
                show = fixed(ratio, 4)
            nearest = (
                PROCEDURES[item["nearest_method"]] + " " + item["nearest_rule"].title()
            )
            verdict = NAMES[item["decision"]]
            chart.append(
                {
                    "method": method,
                    "rule": name,
                    "ratio": ratio,
                    "value": show,
                    "nearest": nearest,
                    "decision": verdict,
                    "correct": bool(item["correct"]),
                }
            )
            a.append(
                [
                    method,
                    name,
                    fixed(item["nearest"], 4),
                    fixed(item["radius"], 4),
                    show,
                    nearest,
                    verdict,
                ]
            )
            first = by_condition["calibration", m, r]
            second = by_condition["target", m, r]
            profiles.append(
                {
                    "method": method,
                    "rule": name,
                    "parent": parent,
                    "first": first,
                    "second": second,
                }
            )
            for n, t in enumerate([first, second], 1):
                b.append(
                    [method, name, str(n)]
                    + [fixed(100 * t[k], 2) for k in ("program", "judge", "cap")]
                )
            fit = []
            for seed in (20261226, 20261227):
                z = next(
                    x
                    for x in data["fit_checks"]
                    if (x["method"], x["rule"], x["seed"]) == (m, r, seed)
                )
                fit.append(z)
            if fit[0]["witness_pairs"] != fit[1]["witness_pairs"]:
                raise ValueError("Different witness sets")
            base = data["training"]["rules"][r]
            signal.append(
                [
                    method,
                    name,
                    base["active"],
                    f"{base['pairs']:,}",
                    fit[0]["witness_pairs"],
                    *(
                        delta(x["strict_margin_mean"])
                        if x["strict_margin_mean"] is not None
                        else "n/a"
                        for x in fit
                    ),
                ]
            )
    b.append(
        ["Parent", "–", "–"]
        + [fixed(100 * parent[k], 2) for k in ("program", "judge", "cap")]
    )
    emit(
        "distances",
        ["Procedure", "Rule", "Distance", "Radius", "Ratio", "Nearest", "Decision"],
        a,
        source("decisions.csv"),
    )
    distances(OUT / "distances.pdf", chart)
    emit(
        "rates",
        [
            "Procedure",
            "Rule",
            "Seed",
            "Program pass (%)",
            "AI approval (%)",
            "Stopped by limit (%)",
        ],
        b,
        source("profiles.csv"),
    )
    rates(OUT / "rates.pdf", profiles)
    raw = record["additional"]["rescue_rates"]
    by_id = {x["id"]: 100 * x["equal_rate"] for x in raw}
    display = [
        (r.title() + " (4)", r, [100 * x["equal_rate"] for x in raw if x["rule"] == r])
        for r in RULES
    ]
    display.extend(
        [
            ("Fresh draws", "parent", [by_id["unchanged"]]),
            ("Temperature 1.1", "parent", [by_id["temperature"]]),
        ]
    )
    display.extend(
        [
            (
                r.title() + ", best of 2–4",
                r + "_control",
                [by_id[f"{r}_{k}"] for k in (2, 3, 4)],
            )
            for r in RULES
        ]
    )
    rescue(OUT / "rescue.pdf", display)
    exposed_rows = []
    for r in raw:
        if r["group"] == "parent":
            continue
        trained = r["method"] in PROCEDURES
        model = (
            (
                PROCEDURES[r["method"]]
                + " "
                + r["rule"]
                + " "
                + ("seed 1" if r["id"].startswith("A") else "seed 2")
            )
            if trained
            else r["id"].replace("_", " ")
        )
        exposed_rows.append(
            [
                model,
                r["first_count"],
                r["second_count"],
                fixed(100 * r["equal_rate"], 3),
            ]
        )
    emit(
        "rescue",
        ["Setting", "Original (of 1,536)", "Reworded (of 768)", "AI only (%)"],
        exposed_rows,
        source("rescue_rates.csv"),
    )
    emit(
        "fit",
        ["Fit", "Rule", "Active", "Pairs", "Checked", "Seed 1", "Seed 2"],
        signal,
        source("training.json", "fit_checks.csv"),
        align="llrrrrr",
        breaks=(3,),
    )
    comparison = []
    for k, name in ANALYSES.items():
        s = next(x for x in data["summary"] if x["analysis"] == k)
        comparison.append(
            [
                name,
                str(s["ai_hits"]) + "/4",
                str(s["program_hits"]) + "/2",
                s["ai_errors"] + s["program_errors"],
                s["ai_abstain"] + s["program_abstain"],
                str(s["forced_ai_hits"] + s["forced_program_hits"]) + "/6",
                f"{s['false_ai']}/{s['control_evaluations']}",
            ]
        )
    emit(
        "comparisons",
        [
            "Detector",
            "AI hits",
            "Program hits",
            "Wrong",
            "Abstain",
            "Forced",
            "False AI",
        ],
        comparison,
        source("summary.csv"),
        align="lcccccc",
        breaks=(1, 3, 5),
    )
    selection = []
    main = {
        x["id"]: x
        for x in data["decisions"]
        if x["analysis"] == "six_blocks" and x["actual"] == "control"
    }
    simple = {
        x["id"]: x
        for x in data["decisions"]
        if x["analysis"] == "simple" and x["actual"] == "control"
    }
    for key in (
        "unchanged",
        "temperature",
        *(r + "_" + str(k) for r in RULES for k in (2, 3, 4)),
    ):
        what = {"unchanged": "Fresh draws", "temperature": "Higher temperature"}.get(
            key, key.split("_")[0].title() + " (" + key[-1] + ")"
        )
        m = main[key]
        selection.append(
            [
                what,
                fixed(m["nearest"] / m["radius"], 2),
                NAMES[m["forced"]],
                NAMES[m["decision"]],
                NAMES[simple[key]["decision"]],
            ]
        )
    emit(
        "serving",
        ["Control", "Ratio", "Nearest", "Decision", "Five features"],
        selection,
        source("decisions.csv"),
        align="lrrrr",
        breaks=(2, 5, 8),
    )


def further(record):
    data = record["more"]
    sims = []
    for s in data["response"]:
        assert s["panels"] == "256" and s["decisions"] == "1536"
        assert int(s["hit"]) == int(s["ai_hits"]) + int(s["program_hits"])
        sims.append(
            [
                f"{int(s[k]):,}"
                for k in (
                    "level",
                    "ai_hits",
                    "program_hits",
                    "wrong",
                    "abstain",
                    "forced_hits",
                    "passes",
                )
            ]
        )
    emit(
        "response",
        [
            "k",
            "AI hits",
            "Program hits",
            "Wrong",
            "Abstain",
            "Forced hits",
            "Panels passing",
        ],
        sims,
        ["grading_results/response_control.csv", "grading_results/response_cells.csv"],
        align="lrrrrrr",
    )
    cells = {}
    for s in record["main"]["interactions"]:
        cells.setdefault(s["id"], {})[s["form"]] = s
    labels = {
        (v[0]["method"], v[0]["role"], v[0]["rule"]): k
        for k, v in cells.items()
        if v[0]["method"] in PROCEDURES
    }
    groups = [
        (
            m + ", seed " + str(i),
            name,
            20261225 + i,
            [labels[name, role, r] for r in RULES],
        )
        for name, m in PROCEDURES.items()
        for i, role in enumerate(["calibration", "target"], 1)
    ] + [
        ("Best of " + str(i), "select", i, [f"{r}_{i}" for r in RULES])
        for i in (2, 3, 4)
    ]
    ranks = {
        (x["group"], x["block"]): x
        for x in data["matched_ranks"]
        if x["checker"] == "original" and not x["omitted"] and x["form"] == "equal"
    }
    rows = []
    bold = {}
    for i, (label, group, block, members) in enumerate(groups):
        row = [label]
        diag = ranks[group, block]
        for cell, lead, field in [
            ("n10", 0, "program_margin"),
            ("n01", 1, "rescue_margin"),
        ]:
            counts = [cells[k][0][cell] + 2 * cells[k][1][cell] for k in members]
            assert (
                counts[lead] - max(n for j, n in enumerate(counts) if j != lead)
                == diag[field]
            )
            assert diag["result"] == "correct"
            for value in counts:
                cell_text = fixed(100 * value / 3072)
                if value == max(counts):
                    bold[i, len(row)] = r"\textbf{" + cell_text + "}"
                row.append(cell_text)
        rows.append(row)
    emit(
        "ranks",
        ["Group"]
        + [
            name + " under " + r.title() + " (%)"
            for name in ["Program only", "AI only"]
            for r in RULES
        ],
        rows,
        source("interactions.csv", "matched_ranks.csv"),
        align="lrrrrrr",
        custom=bold,
        breaks=(2, 4),
        bands=(
            [
                (
                    r" & \multicolumn{3}{c}{\textbf{Program alone approves (\%)}}"
                    r" & \multicolumn{3}{c}{\textbf{AI alone approves (\%)}} \\"
                ),
                r"\cmidrule(lr){2-4}\cmidrule(l){5-7}",
            ],
            ["Group", "Program", "Rescue", "Bonus", "Program", "Rescue", "Bonus"],
        ),
    )
    counts = {r["id"]: r for r in data["box_counts"]}
    box_table = []
    for label, _, _, ids in groups[:4]:
        r = counts[ids[1]]
        assert r["ai_only"] == r["first_all"] + r["second_all"]
        assert (
            r["nonterminal"]
            == r["ai_only"] - r["first_remaining"] - r["second_remaining"]
        )
        box_table.append(
            [
                label,
                r["ai_only"],
                r["nonterminal"],
                r["capped"],
                fixed(100 * r["scaled_all"] / 3072),
                fixed(100 * r["scaled_remaining"] / 3072),
            ]
        )
    emit(
        "boxes",
        [
            "Rescue fit",
            "AI only",
            "With box",
            "Limited",
            "Original checker (%)",
            "Relaxed checker (%)",
        ],
        box_table,
        source("box_counts.csv", "box_summary.json"),
        align="lrrrrr",
        breaks=(2,),
    )
    grid = data["selection_grid"]
    assert len(grid) == 496 and sum(x["over_scale"] for x in grid) == 1
    by_key = {
        (x["reference"], x["target"], x["form"], x["checker"]): x
        for x in grid
        if x["cell"] == "01"
    }
    tests = []
    for form, word in (("first", "Original"), ("second", "Reworded")):
        for i, (_, _, _, ids) in enumerate(groups[2:4], 1):
            row = [word, i]
            for parser in ("original", "relaxed"):
                z = by_key[ids[0], ids[1], form, parser]
                v = float(z["e"])
                value = f"{int(v + 0.5):,}" if v >= 1000 else fixed(v, 2)
                row += [z["x"], z["y"], value]
            tests.append(row)
    emit(
        "bound",
        [
            "Wording",
            "Seed",
            "Program",
            "Rescue",
            "E",
            "Relaxed Program",
            "Relaxed Rescue",
            "Relaxed E",
        ],
        tests,
        source("selection_grid.csv"),
        align="llrrrrrr",
        breaks=(2,),
        bands=(
            [
                (
                    r" & & \multicolumn{3}{c}{\textbf{Original checker}}"
                    r" & \multicolumn{3}{c}{\textbf{Relaxed checker}} \\"
                ),
                r"\cmidrule(lr){3-5}\cmidrule(l){6-8}",
            ],
            ["Wording", "Seed", "Program", "Rescue", "E", "Program", "Rescue", "E"],
        ),
    )


def suffix_figure(record):
    from figures import units

    more = record["more"]
    rows = [r for r in more["unit_counts"] if not r["omitted"]]
    index = {(r["id"], r["form"]): r for r in rows}
    fits = [x for x in record["main"]["interactions"] if x["form"] == 0]
    controls = [x["id"] for x in fits if x["role"] == "control"]
    label_map = {
        (name, rule): [
            x["id"] for x in fits if (x["method"], x["rule"]) == (name, rule)
        ]
        for name in PROCEDURES
        for rule in RULES
    }
    display = [
        ("DPO Program", "program", label_map["dpo", "program"]),
        ("DPO Bonus", "bonus", label_map["dpo", "bonus"]),
        ("DPO Rescue", "rescue", label_map["dpo", "rescue"]),
        (
            "All SFT fits",
            "weighted",
            [ident for r in RULES for ident in label_map["weighted", r]],
        ),
        ("Parent", "parent", ["parent"]),
        ("11 prespecified controls", "control", controls),
        ("Last box, 3 draws", "added", ["relax_3"]),
        ("Last box, 4 draws", "added", ["relax_4"]),
    ]
    series, values = [], []
    assert [len(ids) for _, _, ids in display] == [2, 2, 2, 6, 1, 11, 1, 1]
    for label, style, ids in display:
        rates = [
            [100 * index[k, f]["marked"] / index[k, f]["draws"] for k in ids]
            for f in (0, 1)
        ]
        series.append((label, style, rates))
        for i, k in enumerate(ids):
            first, second = index[k, 0], index[k, 1]
            assert (first["draws"], second["draws"]) == (576, 288)
            if k in controls:
                name = k.replace("_", " ").title()
            elif k in ["parent", "relax_3", "relax_4"]:
                name = label
            else:
                name = (
                    "SFT " + first["group"].split("_")[-1].title()
                    if style == "weighted"
                    else label
                )
                name += ", seed " + ("1" if k.startswith("A") else "2")
            values.append(
                [
                    name,
                    first["marked"],
                    fixed(rates[0][i]),
                    second["marked"],
                    fixed(rates[1][i]),
                ]
            )
    emit(
        "units",
        ["Setting", "First of 576", "First (%)", "Second of 288", "Second (%)"],
        values,
        source("unit_counts.csv", "unit_training.json", "unit_gaps.csv")
        + ["grading_results/units.md"],
    )
    units(OUT / "units.pdf", series)
    stability = more["rank_bootstrap"]
    depths = {(x["method"], x["seed"]): x for x in more["rank_stability"]}
    table = []
    for item in stability["groups"]:
        name = PROCEDURES[item["method"]] + ", seed " + str(item["seed"] - 20261225)
        q = depths[item["method"], item["seed"]]
        table.append(
            [name]
            + [f"{item[x]:,}" for x in ("program", "rescue", "complete")]
            + [fixed(q[k] * 100, 1) for k in ("original_half", "matched_mean")]
        )
    emit(
        "stability",
        ["Group", "Program", "Rescue", "Joint", "Half (%)", "Both forms (%)"],
        table,
        source(
            "rank_bootstrap.json",
            "rank_stability.csv",
            "selection_pairs.csv",
            "balanced.csv",
            "grouping.csv",
        ),
        align="lrrrrr",
        breaks=(2,),
    )


def regenerate(data):
    TABLES.clear()
    early(data)
    if data["revision"] != REVISION or data["acquisition"] != STUDY:
        raise ValueError(
            "Use the specified OpenBench analysis and acquisition revisions"
        )
    study(data)
    further(data)
    suffix_figure(data)
    (OUT / "tables.json").write_text(
        json.dumps(TABLES, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def import_results(repo):
    repo = repo.resolve()
    sys.path.insert(0, str(repo))
    from experiments.factorial import design as d
    from experiments.grading_results import development, rubric, validation

    exp = repo / "experiments"
    commit = subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=repo, text=True
    ).strip()
    if commit != REVISION or subprocess.check_output(
        ["git", "status", "--porcelain", "--", "experiments"], cwd=repo
    ):
        raise ValueError("Expected the clean analysis checkout listed in the README")
    data = {
        "revision": commit,
        "acquisition": STUDY,
        "design": d.digest(d.plan()),
        "development": development.development(),
        "rubric": rubric.rubric(),
        "recalibration": rubric.recalibration(),
        "validation": validation.validation(),
        "opus": [
            r
            for r in csv_rows(exp / "probe/results/opus.csv")
            if (r["earlier"], r["later"]) == ("48", "5")
        ],
    }
    tracked = [
        "probe/results/opus.csv",
        "grading_results/sensitivity.csv",
        "factorial/grades.py",
        "grading_results/validation.json.gz",
        "grading_results/validation_audit.csv",
    ]
    from experiments.grading_results import margin, release

    data["sensitivity"] = csv_rows(exp / "grading_results/sensitivity.csv")
    data["validation_components"] = margin.validation()[0]
    if (exp / "grading_results/results/summary.csv").exists():
        values = release.compute()
        release.write_outputs(values, release.seal.ROOT, False)
        data["main"] = values
        from experiments.grading_results import (
            comparisons,
            exploration,
            rank_stability,
            robustness,
            units,
        )

        data["additional"] = exploration.explore()
        release.write_outputs(data["additional"], release.seal.ROOT, False)
        more = {
            **comparisons.compare(),
            **robustness.checks(),
            **rank_stability.checks(),
            **units.checks(),
        }
        release.write_outputs(more, release.seal.ROOT, False)
        more["response"] = csv_rows(exp / "grading_results/response_control.csv")
        data["more"] = more
        tracked.extend(
            [
                "grading_results/response_control.csv",
                "grading_results/response_cells.csv",
            ]
        )
        data["runtime"] = d.read(release.seal.ROOT / "fits.json")["runtime"]
        data["receipt"] = d.read(release.seal.ROOT / "receipt.json")
        if data["design"] != data["receipt"]["canonical_hashes"]["plan"]:
            raise ValueError("The acquisition plan differs from the code")
        tracked.extend(
            str(p.relative_to(exp))
            for p in sorted(release.seal.ROOT.iterdir())
            if p.is_file()
        )
    data["sha256"] = {
        p: hashlib.sha256((exp / p).read_bytes()).hexdigest() for p in tracked
    }
    assert sum(int(z["upper_all"]) for z in data["opus"]) == 26
    assert sum(int(z["messages"]) for z in data["opus"]) == 384
    (OUT / "record.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    if len(sys.argv) == 2:
        import_results(Path(sys.argv[1]))
    regenerate(json.loads((OUT / "record.json").read_text(encoding="utf-8")))
