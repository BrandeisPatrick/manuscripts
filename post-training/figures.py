"""Reproducible vector figures for the post-training study."""

from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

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
BLUE = "#0A567D"
RED = "#AA431E"
WHITE = "#FFFFFF"
W = 480

# Concise descriptions travel with the vector art. The text edition gives all values.
DESCRIPTIONS = {
    "ordering": (
        "Of twenty checkpoints, the lowest merge ranks sixth and the highest "
        "student ranks sixteenth. Four controls precede that merge and four "
        "follow that student."
    ),
    "span": (
        "At each token limit the code-first score of every Opus release lies "
        "below all four standard scores. The four spans share a common point."
    ),
    "pooling": (
        "In 4,096 simulations per rule, combining the draws within each question "
        "raises detection of Bonus from 9.6 to 73.3 percent and of Rescue from "
        "97.0 to 100 percent. Either direction is called for 4.2 to 5.0 percent "
        "of controls with the full table."
    ),
    "profiles": (
        "Among 1,024 trials per condition, the total test, per-question test and "
        "known-odds test uniquely identify Rescue 266, 618 and 909 times. For "
        "addition with three draws the counts are 57, 22 and 68."
    ),
    "contrast": (
        "Both failed and both passed pairs compare the effect of a judge. "
        "Adding a disagreement breaks the tie between program and AI rules."
    ),
}


def chart(path, height, title):
    c = canvas.Canvas(
        str(path), pagesize=(W, height), invariant=1, initialFontName="Vera"
    )
    c.setTitle(title)
    c.setAuthor("OpenBench")
    description = DESCRIPTIONS[Path(path).stem]
    c.setSubject(description)
    encoded = description.encode("utf-16-be").hex()
    c.addLiteral(f"/Figure << /Alt <FEFF{encoded}> >> BDC")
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


def finish(c):
    c.addLiteral("EMC")
    c.showPage()
    c.save()


def point(c, x, y, color, shape="dot", r=3.35):
    c.setStrokeColor(HexColor(color))
    c.setFillColor(HexColor(color))
    if shape == "target":
        p = c.beginPath()
        p.moveTo(x, y + r * 1.35)
        p.lineTo(x + r * 1.35, y)
        p.lineTo(x, y - r * 1.35)
        p.lineTo(x - r * 1.35, y)
        p.close()
        c.drawPath(p, stroke=0, fill=1)
    elif shape == "hollow":
        c.setFillColor(HexColor(WHITE))
        c.setLineWidth(1.3)
        c.circle(x, y, r, fill=1, stroke=1)
    else:
        c.circle(x, y, r, fill=1, stroke=0)


SOFT = "#EAF2F5"
LIGHT = "#E1E5E6"
GRAY = "#596570"


def box(c, x, y, w, h, color):
    c.setFillColor(HexColor(color))
    c.rect(x, y, w, h, stroke=0, fill=1)


def ordering(path, rows):
    c = chart(path, 127, "Ordering the held-out checkpoints")
    margin = 94
    step = 19.35

    def x(i):
        return margin + (i - 1) * step

    text(c, 0, 114, "Lower scores favor merging", 10.7, INK, True)
    text(c, W, 114, "Higher scores favor distillation", 10.7, INK, True, "right")
    levels = {"merge": 82, "student": 58, "outside": 34}
    style = {
        "merge": (RED, "target"),
        "student": (BLUE, "dot"),
        "outside": (GRAY, "hollow"),
    }
    for j in (1, 16):
        end = 6 if j == 1 else 20
        box(c, x(j) - step * 0.5, 23, (end - j + 1) * step, 71, SOFT)
        text(c, (x(j) + x(end)) / 2, 98, "4 controls", 9.6, INK, True, "center")
    for k, t in zip(levels, ("Merges", "Students", "Controls"), strict=True):
        text(c, 1, levels[k] - 3.3, t, 10.5, style[k][0], True)
        line(c, x(1) - step * 0.5, levels[k], x(20) + step * 0.5, levels[k], GRID, 0.6)
    c.setDash(2, 2)
    for j in (6.5, 15.5):
        line(c, x(j), 23, x(j), 94, MUTED, 0.85)
    c.setDash()
    for i, r in enumerate(rows, 1):
        color, symbol = style[r["class"]]
        point(
            c, x(i), levels[r["class"]], color, symbol, 4 if symbol == "hollow" else 5
        )
        text(c, x(i), 6, i, 9.5, INK, i in (6, 16), "center")
    text(c, 1, 6, "Rank", 9.6, MUTED)
    finish(c)


def span(path, data):
    c = chart(path, 199, "Two instructions for each Opus release")
    point(c, 56, 189, RED, "target", 3.2)
    text(c, 64, 186, "Code first", 10, RED, True)
    point(c, 160, 189, BLUE, "dot", 3.6)
    text(c, 168, 186, "Standard", 10, BLUE, True)
    box(c, 261, 183, 13, 11, LIGHT)
    text(c, 281, 186, "Overlap across four releases", 10, INK)
    for side, cap in enumerate((512, 1536)):
        rows = [r for r in data if int(r["cap"]) == cap]
        left = 44 + 225 * side

        def f(s, origin=left):
            return origin + 425 * (s + 0.35)

        a = max(min(float(r["first"]), float(r["standard"])) for r in rows)
        b = min(max(float(r["first"]), float(r["standard"])) for r in rows)
        assert a < b
        box(c, f(a), 38, f(b) - f(a), 97, LIGHT)
        text(c, left + 95, 162, f"{cap:,}-token limit", 10.6, INK, True, "center")
        text(
            c,
            left + 95,
            146,
            "Shared span  [" + rounded(a, 3) + ", " + rounded(b, 3) + "]",
            9.6,
            MUTED,
            False,
            "center",
        )
        for t in (-0.3, -0.2, -0.1, 0, 0.1):
            line(
                c,
                f(t),
                38,
                f(t),
                135,
                INK if t == 0 else GRID,
                0.85 if t == 0 else 0.55,
            )
            text(c, f(t), 24, rounded(t, 1) if t else 0, 9.3, MUTED, False, "center")
        for j, (r, lab) in enumerate(
            zip(rows, ["4.7", "4.8", "5", "5.5"], strict=True)
        ):
            y = 122 - 24 * j
            if side == 0:
                text(c, 25, y - 3.5, lab, 10.7, INK, True, "right")
            x1, x2 = f(float(r["first"])), f(float(r["standard"]))
            line(c, x1, y, x2, y, GRAY, 1.3)
            point(c, x1, y, RED, "target", 3.9)
            point(c, x2, y, BLUE, "dot", 4.0)
    text(c, 246, 4, "Coding distillation score", 10.3, INK, False, "center")
    finish(c)


def contrast(path, rows):
    c = chart(path, 146, "Predicted reward differences for each grading rule")
    text(c, 0, 132, "Program result", 10.4, INK, True)
    text(c, 161, 132, "Pairs", 10.4, INK, True, "right")
    widths = (222, 286, 359, 439)
    for k, t in zip(widths, ("Program", "AI", "Rescue", "Bonus"), strict=True):
        text(c, k, 132, t, 10.2, INK, True, "center")
    line(c, 0, 124, 480, 124, INK, 0.7)
    for i, r in enumerate(rows):
        y = 107 - 25 * i
        text(c, 0, y - 3.5, r[0], 10.1, INK, True)
        text(c, 161, y - 3.5, r[1], 10, INK, False, "right")
        for k, v in zip(widths, r[2:], strict=True):
            val = int(v.replace("−", "-"))
            if val != 0:
                box(c, k - 23, y - 9, 46, 18, SOFT if val > 0 else LIGHT)
            text(
                c,
                k,
                y - 3.6,
                v,
                10.3,
                INK if not val else BLUE if val > 0 else RED,
                bool(val),
                "center",
            )
    line(c, 0, 19, 480, 19, RULE, 0.7)
    text(c, 0, 4, "Positive values favor the AI choice. Zero is a tie.", 9.7, MUTED)
    finish(c)


def pooling(path, rows):
    c = chart(path, 172, "Detection and false alarms under answer selection")
    left, right = 130, 330
    scale = (right - left) / 100
    muted = "#8B979F"
    text(c, 0, 154, "Selector", 10.2, INK, True)
    text(c, (left + right) / 2, 154, "Share of simulations", 10.2, INK, True, "center")
    for val in (0, 25, 50, 75, 100):
        x = left + scale * val
        line(c, x, 5, x, 126, RULE if val == 0 else GRID, 0.75 if val == 0 else 0.55)
        text(c, x, 132, str(val) + "%", 9.1, MUTED, False, "center")
    for x, label, color in ((382, "Blocks", muted), (450, "Full table", BLUE)):
        box(c, x - 6, 151, 12, 5.5, color)
        text(c, x, 132, label, 9.8, BLUE if color == BLUE else MUTED, True, "center")
    text(c, 0, 132, "Expected direction", 9.3, MUTED, True)
    text(c, 0, 73, "Either direction", 9.3, MUTED, True)
    line(c, 0, 88, W, 88, RULE, 0.6)
    for y, row in zip((116, 97, 57, 35, 13), rows, strict=True):
        text(c, 0, y - 3.4, row[0], 10.2, INK, True)
        for x, offset, value, color in (
            (398, 3.5, row[4], muted),
            (470, -3.5, row[6], BLUE),
        ):
            box(c, left, y + offset - 2.8, float(value[:-1]) * scale, 5.6, color)
            text(
                c,
                x,
                y - 3.4,
                value,
                10.1,
                BLUE if color == BLUE else MUTED,
                color == BLUE,
                "right",
            )
    finish(c)


def profiles(path, rows):
    c = chart(
        path, 174, "Unique correct group decisions per 1,024 simulated experiments"
    )
    text(c, 0, 159, "True selector", 10.6, INK, True)
    cols = (107, 235, 363)
    extent = 80
    for x, label in zip(cols, ("Total", "By question", "Known odds"), strict=True):
        text(c, x + 54, 159, label, 10.4, INK, True, "center")
    line(c, 0, 151, W, 151, INK, 0.8)
    for i, row in enumerate(rows):
        y = 139 - 18 * i - (7 if i >= 4 else 0)
        text(c, 0, y - 3.5, row[0], 10.2, INK, i < 4)
        for j, x in enumerate(cols):
            value = int(str(row[1 + j]).replace(",", ""))
            box(c, x, y - 4, extent, 8, SOFT)
            box(c, x, y - 4, extent * value / 1024, 8, BLUE if i < 4 else GRAY)
            line(c, x + extent, y - 5, x + extent, y + 5, RULE, 0.65)
            text(c, x + 115, y - 3.3, f"{value:,}", 9.8, INK, False, "right")
    line(c, 0, 72, W, 72, RULE, 0.6)
    line(c, 0, 13, W, 13, GRID, 0.6)
    text(
        c,
        0,
        1.9,
        "Each bar spans 0 to 1,024 trials. The last three selectors share one group.",
        9.6,
        MUTED,
    )
    finish(c)
