"""Refresh the preprint exhibits from OpenBench's checked, public aggregate files."""

import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from calibration_tables import exhibits as calibration_exhibits
from figure_guide import guide
from figures import MODEL_ORDER, NAMES, RECIPES, loss_plot, profile_plot, wording_plot
from replication_tables import exhibits as replication_exhibits
from seed_tables import exhibits as seed_exhibits
from transfer_figures import exhibits

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "generated"
OUT.mkdir(exist_ok=True)


def table(name, rows):
    (OUT / name).write_text("".join(" & ".join(line) + r" \\" + "\n" for line in rows))


def display(x, digits):
    return f"{float(x):.{digits}f}"


def tex_num(x, digits=2):
    return f"{float(x):+.{digits}f}"


def profiles(rows):
    profile_plot(OUT, rows)
    pairs = []
    for m in MODEL_ORDER:
        for key, name in [("Mix", "Mixed RL"), ("TA", "Task arithmetic")]:
            r = next(
                r
                for r in rows
                if r["model"] == m and r["left"] == "MOPD" and r["right"] == key
            )
            pairs.append(
                [
                    (r"\addlinespace[2.5pt]" if pairs else "") + m
                    if key == "Mix"
                    else "",
                    name,
                    *["$" + tex_num(r[k], 3) + "$" for k in ("math", "instruction")],
                    "$" + tex_num(r["gap"]) + "$",
                    "$[" + tex_num(r["min_gap"]) + ", " + tex_num(r["max_gap"]) + "]$",
                ]
            )
    table("reversal.tex", pairs)


def pilot_tables(read):
    totals = read("results/4b/form_counts.csv")
    outcomes = read("results/4b/outcomes.csv")
    group = {(row["model"], row["form"]): row for row in totals}
    cells = {(row["model"], row["form"]): row for row in outcomes}
    assert len(cells) == 16 and sum(int(r["n"]) for r in outcomes) == 2304
    assert all(int(r["n"]) == 144 for r in outcomes)
    costs = {r["model"]: r for r in read("results/4b/costs_pp.csv")}
    comparisons = read("results/4b/comparisons.csv")
    follow = read("results/4b/followup.csv")
    read("results/4b/unresolved_bounds.csv")
    read("results/4b/scoring_sensitivity.csv")
    direct = {r["model"]: r for r in read("results/4b/direct.csv")}

    def pct(x):
        return f"{100 * int(x) / 144:.1f}"

    perf, margins = [], []
    for method in RECIPES:
        a, f, k, d = [
            cells[method, form] for form in ("plain", "footer", "compact", "direct")
        ]
        row = group[method, "footer"]
        assert row["correct"] == f["primary"]
        assert (
            abs(
                float(costs[method]["cost"])
                - 100 * (int(a["primary"]) - int(f["primary"])) / 144
            )
            < 0.0001
        )
        perf.append(
            [
                NAMES[method],
                pct(a["primary"]),
                pct(f["primary"]),
                pct(k["primary"]),
                pct(row["grammar"]),
                pct(row["joint"]),
                "$" + display(costs[method]["cost"], 1) + "$",
                "$" + display(costs[method]["work_limit"], 1) + "$",
            ]
        )
        effects = {r["contrast"]: r for r in follow if r["model"] == method}

        assert (
            abs(
                float(effects["no_report_work_cost"]["mean_pp"])
                - 100 * (int(a["primary"]) - int(d["primary"])) / 144
            )
            < 0.0001
        )
        assert abs(float(direct[method]["correct"]) - int(d["primary"]) / 144) < 0.00001
        margins.append(
            [
                NAMES[method],
                f"{float(row['pass3']) * 100:.1f}",
                f"{float(row['agreement']) * 100:.1f}",
                row["agreement_items"],
                f"{float(row['wrong_agreement']) * 100:.1f}"
                if row["wrong_agreement"]
                else r"\textemdash",
                row["wrong_agreement_items"],
            ]
        )
    table("accuracy.tex", perf)
    table("sampling.tex", margins)
    items = read("results/4b/item_counts.csv")
    counts = {(r["model"], r["form"], r["id"]): int(r["primary"]) for r in items}
    labels = sorted({r["id"] for r in items})
    assert len(labels) == 24 and len(counts) == 384
    for method in RECIPES:
        for form in ("plain", "footer", "compact", "direct"):
            assert sum(counts[method, form, i] for i in labels) == int(
                cells[method, form]["primary"]
            )
    for r in comparisons:
        if r["metric"] != "cost":
            continue
        lft, rgt = r["left"], r["right"]
        val = (
            sum(
                (counts[lft, "plain", i] - counts[lft, "footer", i])
                - (counts[rgt, "plain", i] - counts[rgt, "footer", i])
                for i in labels
            )
            * 100
            / 144
        )
        assert abs(val - float(r["mean_pp"])) < 0.0001

    loss_plot(OUT, cells, counts, comparisons)


def wording_tables(read):
    """Check the separate wordings against the paired counts."""
    rows = read("results/4b/wording_effects.csv")
    margins = read("results/4b/wording_gaps.csv")
    observations = read("results/4b/wording_counts.csv")
    assert sum(int(r["n"]) for r in observations if r["variant"] == "explicit") == 576
    check = {(r["model"], r["metric"]): r for r in rows}
    ordered = ("compliance", "correct", "joint")
    table(
        "wording.tex",
        [
            [
                NAMES[m],
                *[check[m, k][v] for v in ("direct", "explicit") for k in ordered],
            ]
            for m in RECIPES
        ],
    )
    for margin in margins:
        if margin["variant"] == "change":
            continue
        left, right, k, v = (
            margin["left"],
            margin["right"],
            margin["metric"],
            margin["variant"],
        )
        gap = (int(check[left, k][v]) - int(check[right, k][v])) * 100 / 144
        assert abs(gap - float(margin["mean_pp"])) < 0.0001
    wording_plot(OUT, check, margins)


def main():
    ob = (
        Path(sys.argv[1]).resolve()
        if len(sys.argv) > 1
        else ROOT.parents[1] / "openbench"
    )
    path = ob / "experiments/fusion"
    changes = subprocess.check_output(
        [
            "git",
            "status",
            "--porcelain",
            "--",
            "experiments/fusion",
            "experiments/transfer",
            "experiments/evidence",
            "experiments/replication",
            "experiments/weighting",
        ],
        cwd=ob,
        text=True,
    )
    if changes:
        raise ValueError(
            "Use a clean revision of the OpenBench experiment code and data"
        )
    subprocess.run(
        [sys.executable, "-m", "experiments.fusion.profiles", "--check"],
        cwd=ob,
        check=True,
    )
    subprocess.run(
        [sys.executable, "-m", "experiments.fusion.reproduce"], cwd=ob, check=True
    )
    manifest = {
        "openbench_revision": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ob, text=True
        ).strip()
    }

    def read(rel):
        file = path / rel
        manifest[rel] = hashlib.sha256(file.read_bytes()).hexdigest()
        with file.open(newline="") as f:
            return list(csv.DictReader(f))

    profiles(read("published/contrasts.csv"))
    read("published/scores.csv")
    read("published/mathif.csv")
    read("published/joint_bounds.csv")
    pilot_tables(read)
    wording_tables(read)
    exhibits(ob, OUT, table, read)
    matrices = calibration_exhibits(ob, OUT, table, manifest["openbench_revision"])
    replication_exhibits(ob, OUT, table, manifest["openbench_revision"])
    seed_exhibits(ob, OUT, table, manifest["openbench_revision"])
    guide(ob, OUT, manifest["openbench_revision"], matrices)
    (OUT / "inputs.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )


if __name__ == "__main__":
    main()
