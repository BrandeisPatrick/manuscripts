"""Draw the benchmark and pilot figures and supply shared vector plotting helpers."""

import random
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from statistics import fmean

import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

FONTS = Path(reportlab.__file__).parent / "fonts"
for font, filename in (("Vera", "Vera.ttf"), ("VeraBold", "VeraBd.ttf")):
    pdfmetrics.registerFont(TTFont(font, str(FONTS / filename)))

INK = "#16242E"
MUTED = "#435363"
RULE = "#A6B3BC"
GRID = "#D8DEE2"
BLUE = "#135D8B"
RED = "#A84412"
WHITE = "#FFFFFF"
W = 480
NAMES = {
    "parent": "Parent",
    "Mix": "Mixed RL",
    "MOPD": "MOPD",
    "Merge": "Task arithmetic",
}
RECIPES = tuple(NAMES)
MODEL_ORDER = ("4B", "8B", "30B-A3B")


def chart(path, height, title):
    c = canvas.Canvas(
        str(path), pagesize=(W, height), invariant=1, initialFontName="Vera"
    )
    c.setTitle(title)
    c.setAuthor("OpenBench")
    return c


def text(
    c, x, y, msg, size=10, color=INK, bold=False, align="left", *, clear_grid=False
):
    font = "VeraBold" if bold else "Vera"
    width = pdfmetrics.stringWidth(str(msg), font, size)
    x -= width * {"left": 0, "right": 1, "center": 0.5}[align]
    if x < -0.1 or x + width > W + 0.1:
        raise ValueError(f"Label outside figure: {msg!r}")
    if clear_grid:
        c.setFillColor(HexColor(WHITE))
        c.rect(x - 0.55, y - 1.5, width + 1.1, size + 1.0, stroke=0, fill=1)
    c.setFont(font, size)
    c.setFillColor(HexColor(color))
    c.drawString(x, y, str(msg))


def line(c, x, y, u, v, color=RULE, width=0.6):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(width)
    c.line(x, y, u, v)


def rounded(value, digits=1, plus=False):
    val = Decimal(str(value)).quantize(
        Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP
    )
    if not val:
        val = abs(val)
    result = f"{val:+.{digits}f}" if plus else f"{val:.{digits}f}"
    return result.replace("-", "\N{MINUS SIGN}")


def percent(n, total=144):
    return rounded(Decimal(int(n)) * 100 / total)


def paired(values):
    """Match OpenBench's question resampling order, seed and percentile ranks."""
    rng = random.Random(9102)
    b = sorted(fmean(rng.choices(values, k=len(values))) for _ in range(5000))
    return tuple(round(100 * x, 4) for x in (fmean(values), b[124], b[4874]))


def loss_plot(out, cells, items, comparisons):
    """Plot the original estimand per checkpoint and the primary paired difference."""
    ids = sorted({i for m, f, i in items})
    effects = {
        m: [(items[m, "plain", i] - items[m, "footer", i]) / 6 for i in ids]
        for m in RECIPES
    }
    diff = [d - m for d, m in zip(effects["MOPD"], effects["Mix"], strict=True)]
    ref = next(
        row
        for row in comparisons
        if row["left"] == "MOPD" and row["right"] == "Mix" and row["metric"] == "cost"
    )
    assert all(
        abs(x - float(ref[k])) < 0.0001
        for x, k in zip(paired(diff), ("mean_pp", "low_pp", "high_pp"), strict=True)
    )
    c = chart(
        out / "pilot.pdf",
        159,
        "Report requirement and numerical accuracy on 24 science problems",
    )

    def x(v):
        return 200 + 3.35 * (v + 10)

    for pos, t, align in [
        (1, "Checkpoint", "left"),
        (112, "Plain", "center"),
        (162, "Report", "center"),
        (284, "Accuracy loss (pp)", "center"),
        (428, "Estimate [95% CI]", "center"),
    ]:
        text(c, pos, 145, t, 10, INK, True, align)
    line(c, 0, 138, W, 138, INK, 0.8)
    for v in (-10, 0, 10, 20, 30, 40):
        line(c, x(v), 20, x(v), 137, MUTED if not v else GRID, 0.9 if not v else 0.55)
        text(c, x(v), 5, rounded(v, 0), 9.2, MUTED, align="center")
    line(c, 0, 51, W, 51, RULE, 0.7)
    line(c, x(-10), 20, x(40), 20, RULE, 0.55)
    for j, m in enumerate([*RECIPES, "paired"]):
        special = m == "paired"
        y = 34 if special else 124 - 21 * j
        mid, lo, hi = paired(diff if special else effects[m])
        color = INK if special else BLUE
        if special:
            text(c, 1, y - 3.4, "MOPD minus mixed RL", 10.2, INK, True)
        else:
            text(c, 1, y - 3.4, NAMES[m], 10.4)
            for f, pos in (("plain", 131), ("footer", 181)):
                row = cells[m, f]
                text(
                    c,
                    pos,
                    y - 3.4,
                    percent(row["primary"], int(row["n"])) + "%",
                    10,
                    align="right",
                )
        line(c, x(lo), y, x(hi), y, color, 1.6)
        for limit in (lo, hi):
            line(c, x(limit), y - 3.4, x(limit), y + 3.4, color, 1.05)
        c.setFillColor(HexColor(color))
        if special:
            a = x(mid)
            path = c.beginPath()
            path.moveTo(a - 5.2, y)
            for u, v in [(a, y + 5.2), (a + 5.2, y), (a, y - 5.2)]:
                path.lineTo(u, v)
            path.close()
            c.drawPath(path, fill=1, stroke=0)
        else:
            c.circle(x(mid), y, 3.75, fill=1, stroke=0)
        text(c, 405, y - 3.3, rounded(mid), 10.1, color, True, "right")
        text(
            c,
            478,
            y - 3.3,
            "[" + rounded(lo) + ", " + rounded(hi) + "]",
            9.6,
            INK,
            False,
            "right",
        )
    c.showPage()
    c.save()


def profile_plot(out, rows):
    """Show signed per-benchmark differences with a common zero in every panel."""
    cols = {r["model"]: r for r in rows if r["left"] == "MOPD" and r["right"] == "TA"}
    c = chart(
        out / "profiles.pdf",
        193,
        "Benchmark differences between distillation and task arithmetic",
    )
    centers = [178, 296, 421]
    text(c, 239, 181, "Wu et al. (2026)", 10, INK, True, "center")
    text(c, 421, 181, "Ma et al. (2026)", 10, INK, True, "center")
    line(c, 119, 175, 358, 175, MUTED, 0.7)
    line(c, 369, 175, 478, 175, MUTED, 0.7)
    line(c, 363.5, 28, 363.5, 190, RULE, 0.6)
    for y, t in [(157, "Mathematics"), (93, "Instruction following")]:
        text(c, 1, y, t, 10.2, INK, True)
    line(c, 1, 106, 478, 106, GRID, 0.65)
    levels = [
        ("aime25", "AIME 2025", 141),
        ("aime26", "AIME 2026", 120),
        ("ifeval", "IFEval", 77),
        ("ifbench", "IFBench", 56),
    ]
    for _, name, y in levels:
        text(c, 10, y - 3.4, name, 10.1)
    for m, cx in zip(MODEL_ORDER, centers, strict=True):
        text(c, cx, 158, "Qwen3 " + m, 10.2, INK, True, "center")
        for t in (-6, 0, 6):
            pos = cx + t * 4.55
            line(
                c, pos, 43, pos, 151, MUTED if not t else GRID, 0.85 if not t else 0.55
            )
            text(c, pos, 28, rounded(t, 0, plus=bool(t)), 9.2, MUTED, align="center")
        for k, _, y in levels:
            v = float(cols[m][k])
            end = cx + 4.55 * v
            col = BLUE if v > 0 else RED
            c.setFillColor(HexColor(col))
            c.rect(min(cx, end), y - 4.3, abs(cx - end), 8.6, fill=1, stroke=0)
            text(
                c,
                end + (3 if v > 0 else -3),
                y - 3.2,
                rounded(v, 2, True),
                9.45,
                col,
                True,
                "left" if v > 0 else "right",
                clear_grid=True,
            )
    text(
        c,
        W / 2,
        5,
        "MOPD score minus task arithmetic score (percentage points)",
        9.7,
        INK,
        align="center",
    )
    c.showPage()
    c.save()


def marker(c, x, y, kind):
    if kind == "direct":
        c.setStrokeColor(HexColor(BLUE))
        c.setLineWidth(1.8)
        c.setFillColor(HexColor(WHITE))
        c.circle(x, y, 3.8, stroke=1, fill=1)
    else:
        c.setFillColor(HexColor(RED))
        c.rect(x - 3.7, y - 3.7, 7.4, 7.4, stroke=0, fill=1)


def wording_plot(out, check, changes):
    c = chart(
        out / "wording.pdf", 192, "Compliance and numerical accuracy under two wordings"
    )
    for k, x, prose in [
        ("direct", 132, "Direct wording"),
        ("explicit", 254, "Explicit wording"),
    ]:
        marker(c, x, 183, k)
        text(c, x + 10, 179.5, prose, 10.5, bold=True)
    for i, m in enumerate(RECIPES):
        text(c, 1, 128 - 22 * i - 3.5, NAMES[m], 10.35)
    for panel, (measure, heading) in enumerate(
        [("compliance", "One-line compliance"), ("correct", "Numerical accuracy")]
    ):
        x0 = 119 + 196 * panel
        x1 = x0 + 126
        center = (x0 + x1) / 2
        text(c, center, 155, heading, 11, INK, True, "center")
        for t in (0, 25, 50, 75, 100):
            x = x0 + t * 1.26
            line(c, x, 49, x, 141, GRID, 0.65)
            text(c, x, 35, str(t) + "%", 9.2, MUTED, align="center")
        line(c, x0, 49, x1, 49, RULE, 0.75)
        for i, m in enumerate(RECIPES):
            y = 128 - i * 22
            row = check[m, measure]
            n = int(row["n"])
            ends = [
                (x0 + 126 * int(row[k]) / n, k, percent(row[k], n))
                for k in ("direct", "explicit")
            ]
            ends.sort()
            line(c, ends[0][0], y, ends[1][0], y, "#81929B", 1.35)
            for j, (x, k, lbl) in enumerate(ends):
                marker(c, x, y, k)
                text(
                    c,
                    x + (6 if j else -6),
                    y - 3.1,
                    lbl,
                    9.5,
                    INK,
                    False,
                    "left" if j else "right",
                    clear_grid=True,
                )
        gaps = {
            r["variant"]: float(r["mean_pp"])
            for r in changes
            if r["left"] == "MOPD" and r["right"] == "Mix" and r["metric"] == measure
        }
        for k, x in (("direct", center - 64), ("explicit", center + 16)):
            marker(c, x, 12, k)
            text(c, x + 8, 8.6, rounded(gaps[k], 1, True) + " pp", 9.75, INK, True)
    line(c, 0, 27, W, 27, RULE, 0.65)
    text(c, 1, 8.7, "MOPD − mixed RL", 9.4, INK, True)
    c.showPage()
    c.save()
