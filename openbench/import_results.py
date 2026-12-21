"""Refresh the preprint exhibits from OpenBench's checked, public aggregate files."""

import csv
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

FONTS = Path(reportlab.__file__).parent / "fonts"
pdfmetrics.registerFont(TTFont("Vera", str(FONTS / "Vera.ttf")))
pdfmetrics.registerFont(TTFont("VeraBold", str(FONTS / "VeraBd.ttf")))

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "generated"
OUT.mkdir(exist_ok=True)
MODEL_ORDER = ("4B", "8B", "30B-A3B")
RECIPES = ("parent", "Mix", "MOPD", "Merge")
NAMES = {
    "parent": "Parent",
    "Mix": "Mixed RL",
    "MOPD": "MOPD",
    "Merge": "Task arithmetic",
}
INK = "#15293A"
MUTED = "#394F62"
PALE = "#D7E0E4"
TEAL = "#006661"
RUST = "#9D4128"


def label(c, x, y, msg, size=9, col=INK, bold=False, align="left"):
    c.setFont("VeraBold" if bold else "Vera", size)
    c.setFillColor(HexColor(col))
    getattr(
        c,
        {
            "left": "drawString",
            "center": "drawCentredString",
            "right": "drawRightString",
        }[align],
    )(x, y, str(msg))


def segment(c, x, y, u, v, color=PALE, w=0.6):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(w)
    c.line(x, y, u, v)


def display(value, digits=2):
    return (
        f"{float(value):+.{digits}f}"
        if round(float(value), digits)
        else f"{0:.{digits}f}"
    )


def profile_plot(rows):
    c = canvas.Canvas(str(OUT / "profiles.pdf"), pagesize=(480, 138), invariant=1)
    c.setTitle("Benchmark reweighting and the direction of the contrast")
    c.setAuthor("OpenBench")
    for idx, (base, title) in enumerate(
        [
            ("Mix", "A    Distillation vs. mixed RL"),
            ("TA", "B    Distillation vs. task arithmetic"),
        ]
    ):
        left = 59 + idx * 216
        w = 166
        label(c, left - 5, 124, title, 9.3, bold=True)

        def x(v, left=left, w=w):
            return left + (float(v) + 5) * w / 20

        for t in [-5, 0, 5, 10, 15]:
            segment(
                c,
                x(t),
                34,
                x(t),
                112,
                MUTED if t == 0 else PALE,
                0.9 if t == 0 else 0.5,
            )
            label(c, x(t), 22, t, 8.5, MUTED, align="center")
        for j, model in enumerate(MODEL_ORDER):
            y = 100 - 27 * j
            if idx == 0:
                label(c, 0, y - 3, model, 8.9, INK, bold=True)
            r = next(
                r
                for r in rows
                if r["model"] == model and r["right"] == base and r["left"] == "MOPD"
            )
            color = TEAL if base == "Mix" else RUST
            l, h, mid = [x(r[k]) for k in ("min_gap", "max_gap", "gap")]
            segment(c, l, y, h, y, color, 2)
            for a in (l, h):
                segment(c, a, y - 4, a, y + 4, color, 1.1)
            c.setFillColor(HexColor(color))
            c.circle(mid, y, 3.5, fill=1, stroke=0)
            label(
                c,
                left + w + 39,
                y - 3.2,
                display(r["gap"]),
                9.4,
                INK,
                bold=True,
                align="right",
            )
        segment(c, left, 34, left + w, 34, MUTED, 0.65)
    label(
        c,
        240,
        3,
        "Change in instruction following minus change in mathematics (percentage points)",
        9,
        MUTED,
        align="center",
    )
    c.showPage()
    c.save()


def table(name, rows):
    (OUT / name).write_text("".join(" & ".join(line) + r" \\" + "\n" for line in rows))


def profiles(rows):
    profile_plot(rows)
    pairs = []
    for model in MODEL_ORDER:
        r = next(
            r
            for r in rows
            if r["model"] == model and r["left"] == "MOPD" and r["right"] == "TA"
        )
        pairs.append(
            [
                model,
                *[
                    "$" + display(r[k]) + "$"
                    for k in ("aime25", "aime26", "ifeval", "ifbench")
                ],
                "$[" + display(r["min_gap"]) + ", " + display(r["max_gap"]) + "]$",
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


def wording_plot(read):
    """Plot the primary cost and the separate post hoc wording check."""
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
    amounts = {r["model"]: float(r["cost"]) for r in read("results/4b/costs_pp.csv")}
    c = canvas.Canvas(str(OUT / "pilot.pdf"), pagesize=(480, 154), invariant=1)
    c.setTitle("Report costs and one-line compliance on the same 24 problems")
    c.setAuthor("OpenBench")
    label(c, 95, 142, "A   Accuracy cost of the report", 9.6, bold=True)
    label(c, 292, 142, "B   One-line compliance", 9.6, bold=True)
    label(c, 95, 126, "Plain minus Footer, in points", 8.5, MUTED)
    c.setFillColor(HexColor(TEAL))
    c.circle(296, 128.5, 3.3, fill=1, stroke=0)
    label(c, 305, 125.3, "Direct", 8.5, MUTED)
    c.setFillColor(HexColor(RUST))
    c.rect(360, 125.2, 6.6, 6.6, fill=1, stroke=0)
    label(c, 374, 125.3, "Explicit", 8.5, MUTED)
    for j in range(6):
        x = 96 + j * 30
        segment(c, x, 19, x, 115, PALE, 0.58)
        label(c, x, 6, j * 5, 8.3, MUTED, align="center")
    for j in range(5):
        x = 298 + j * 42
        segment(c, x, 19, x, 115, PALE, 0.58)
        label(c, x, 6, str(j * 25) + "%", 8.3, MUTED, align="center")
    for i, m in enumerate(RECIPES):
        y = 103 - i * 24
        label(c, 1, y - 3.3, NAMES[m], 9, INK, m == "MOPD")
        c.setFillColor(HexColor(TEAL if m == "MOPD" else "#527080"))
        c.rect(96, y - 4.5, amounts[m] * 6, 9, fill=1, stroke=0)
        label(c, 96 + amounts[m] * 6 + 5, y - 3.1, f"{amounts[m]:.1f}", 8.5, INK, True)
        v = check[m, "compliance"]
        x1 = 298 + 168 * int(v["direct"]) / 144
        x2 = 298 + 168 * int(v["explicit"]) / 144
        segment(c, x1, y, x2, y, "#839498", 1.45)
        c.setFillColor(HexColor(TEAL))
        c.circle(x1, y, 3.7, fill=1, stroke=0)
        c.setFillColor(HexColor(RUST))
        c.rect(x2 - 3.4, y - 3.4, 6.8, 6.8, fill=1, stroke=0)
    for left, right in [(96, 246), (298, 466)]:
        segment(c, left, 19, right, 19, MUTED, 0.7)
    c.showPage()
    c.save()


def main():
    ob = (
        Path(sys.argv[1]).resolve()
        if len(sys.argv) > 1
        else ROOT.parents[1] / "openbench"
    )
    path = ob / "experiments/fusion"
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
    wording_plot(read)
    (OUT / "inputs.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )


if __name__ == "__main__":
    main()
