"""Reproducible vector figures for the post-training study."""

from decimal import ROUND_HALF_UP, Decimal
from itertools import pairwise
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
    "boxes": (
        "Among replies passing the same external program, one-sided use of a LaTeX "
        "box favors Opus 4.8 over 4.7 by 44 to 1 and 55 to 0. It favors 4.8 over 5 "
        "by 30 to 3 and 26 to 5. Only one and three API batches give untied votes."
    ),
    "referrals": (
        "The Opus 5 minus 4.8 gap in eligibility for AI review rises by 19.5 and "
        "15.9 percentage points when a box surrounds the reference key. Both "
        "intervals for plain keys include zero."
    ),
    "recognition": (
        "Four-way accuracy is 70.9% for Opus release, 29.3% for training recipe "
        "at a known Qwen size and 26.0% at a new size. Chance is 25%."
    ),
    "matrix": (
        "The highest score predicts a single recipe for all four checkpoints at each size. "
        "Using each label once gives zero correct at 2B and four each at 4B and 9B."
    ),
    "queries": (
        "With size held out, separate decisions stay near three correct out of twelve "
        "from one to 96 problems. Centering reaches seven and balanced matching reaches eight."
    ),
    "timing": (
        "The late change is larger on all three merge paths. Among six student paths, "
        "2B Unit alone changes sign between question panels. Its interval includes zero."
    ),
    "prompt": (
        "Under standard wording, the score rises from Opus 4.8 to 5. Asking for code first "
        "leaves both scores near minus 0.3 at both token limits."
    ),
    "limits": (
        "Allowing three shared sources, the accuracy bound is zero. Under independent sampling "
        "the sign tests give lower bounds from 11.0% to 12.7% on exceptions. "
        "All bounds are zero when only batches count as independent."
    ),
    "changes": (
        "Opening distance peaks at the 4.7 to 4.8 transition on both panels. "
        "The 4.8 to 5 values are 42.9 and 42.7 compared with 74.3 and 78.7 one step earlier."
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


def recognition(path, rows):
    """Show the pooled percentage and the same rate separately by task."""
    c = chart(path, 122, "Recognition on the same questions")
    x = lambda p: 158 + 1.375 * p
    text(c, 0, 108, "Prediction target", 10.1, INK, True)
    text(c, 158, 108, "All replies", 10.1, INK, True)
    text(c, 295.5, 108, "Accuracy", 9.6, MUTED, False, "right")
    for h, pos in zip(("Solve", "Code", "Rewrite"), (354, 406, 479), strict=True):
        text(c, pos, 108, h, 10, INK, True, "right")
    line(c, 0, 100, 480, 100, INK, 0.8)
    for p in (0, 25, 50, 75, 100):
        mid = p == 25
        line(c, x(p), 23, x(p), 98, INK if mid else GRID, 1 if mid else 0.55)
        text(
            c,
            x(p),
            8,
            "25%" if mid else str(p),
            9.4,
            INK if mid else MUTED,
            mid,
            "center",
        )
    text(c, 0, 8, "Chance = 25%", 9.4, MUTED)
    for j, (title, overall, per) in enumerate(rows):
        col = BLUE if j == 0 else INK
        y = 86 - 25 * j
        text(c, 0, y - 3.5, title, 10.1, col, j == 0)
        line(c, x(0), y, x(overall), y, col, 2.4)
        point(c, x(overall), y, col, "dot" if j == 0 else "target", 3.45)
        text(
            c,
            x(overall) + 8,
            y - 3.4,
            rounded(overall) + "%",
            10.1,
            col,
            True,
            clear_grid=True,
        )
        for pos, p in zip((354, 406, 479), per, strict=True):
            text(c, pos, y - 3.5, rounded(p) + "%", 10.0, INK, False, "right")
    finish(c)


def matrix(path, groups):
    c = chart(path, 193, "Recipe predictions by size held out")
    text(c, 0, 151, "True", 9.7, INK, True)
    text(c, 0, 139, "recipe", 9.7, INK, True)
    text(c, 0, 181, "Candidate recipe and target size", 10, INK, True)
    text(c, 480, 181, "Correct labels, separate / balanced", 9.5, MUTED, False, "right")
    line(c, 0, 175, 480, 175, RULE, 0.6)
    cw = 33
    for f, (size, arr, match) in enumerate(groups):
        x0 = 52 + f * 146
        separate = sum(int(v.argmax() == i) for i, v in enumerate(arr))
        joint = sum(int(j == i) for i, j in enumerate(match))
        text(c, x0, 158, size, 10.65, INK, True)
        text(
            c,
            x0 + 4 * cw,
            158,
            f"{separate} of 4 / {joint} of 4",
            9.55,
            INK,
            False,
            "right",
        )
        for j, col in enumerate(("Mean", "Sum", "Unit", "Adapt.")):
            text(c, x0 + cw * (j + 0.5), 139, col, 9.15, MUTED, True, "center")
        line(c, x0, 134, x0 + 4 * cw, 134, INK, 0.85)
        for i, vals in enumerate(arr):
            y = 107 - 24 * i
            best = max(range(4), key=vals.__getitem__)
            if f == 0:
                text(c, 0, y + 7, ("Mean", "Sum", "Unit", "Adapt.")[i], 10, INK, True)
            for j, m in enumerate(vals):
                left = x0 + j * cw
                hot = j == best
                box(c, left + 1, y + 0.8, cw - 2, 22, BLUE if hot else SOFT)
                text(
                    c,
                    left + cw / 2,
                    y + 8,
                    rounded(m * 100, 2),
                    9.0,
                    WHITE if hot else INK,
                    False,
                    "center",
                )
                if match[i] == j:
                    c.setStrokeColor(HexColor(INK))
                    c.setLineWidth(1.55)
                    c.rect(left + 1.3, y + 1, cw - 2.6, 21.4, stroke=1, fill=0)
                    if hot:
                        c.setStrokeColor(HexColor(WHITE))
                        c.setLineWidth(0.8)
                        c.rect(left + 2.6, y + 2.4, cw - 5.2, 18.6, stroke=1, fill=0)
    box(c, 52, 4, 12, 10, BLUE)
    text(c, 70, 5, "Largest score in each row", 10, INK)
    c.setStrokeColor(HexColor(INK))
    c.setLineWidth(1.6)
    c.rect(245, 4.5, 11, 9, stroke=1, fill=0)
    text(c, 263, 5, "Best match using each label once", 10, INK)
    finish(c)


def whisker(c, fun, y, estimate, color, shape="dot", r=3):
    z, a, b = estimate
    line(c, fun(a), y, fun(b), y, color, 1.12)
    for q in (a, b):
        line(c, fun(q), y - 2.9, fun(q), y + 2.9, color, 1)
    point(c, fun(z), y, color, shape, r)


def timing(path, rows):
    c = chart(path, 250, "Which part of the path changes more?")
    axis = lambda v: 105 + 6.4 * (v + 25)
    text(c, 0, 235, "Path", 10.4, INK, True)
    text(c, 69, 235, "Size", 10.0, INK, True)
    text(c, 113, 235, "F = early distance − late distance", 9.85, INK)

    text(c, 401, 235, "Initial 96", 10.2, BLUE, True, "right")
    text(c, 479, 235, "Prior 48", 10.2, RED, True, "right")
    line(c, 0, 228, 480, 228, INK, 0.8)
    for tick in (-25, -20, -15, -10, -5, 0, 5, 10):
        line(
            c,
            axis(tick),
            24,
            axis(tick),
            228,
            GRID if tick else INK,
            0.6 if tick else 0.9,
        )
        text(
            c,
            axis(tick),
            10,
            rounded(tick, 0),
            9.4,
            INK if not tick else MUTED,
            not tick,
            "center",
        )
    for i, (kind, size, a, b) in enumerate(rows):
        y = 214 - i * 20 - (i // 3) * 9
        if i % 3 == 0:
            if i:
                line(c, 0, y + 14, 480, y + 14, RULE, 0.55)
            text(c, 0, y - 3.6, kind, 10.25, INK, True)
        text(c, 69, y - 3.6, size, 10.05, INK, i == 3)
        whisker(c, axis, y + 2.7, a, BLUE, "dot", 3.1)
        point(c, axis(b), y - 3.7, RED, "target", 2.8)
        text(c, 401, y - 3.7, rounded(a[0], 2, True), 10, BLUE, i == 3, "right")
        text(c, 479, y - 3.7, rounded(b, 2, True), 10, RED, i == 3, "right")
    point(c, 360, 13, BLUE, "dot", 3)
    text(c, 368, 9.5, "Initial", 9.6, INK)
    point(c, 427, 13, RED, "target", 2.75)
    text(c, 435, 9.5, "Prior", 9.6, INK)
    finish(c)


def changes(path, rows):
    c = chart(path, 153, "How far did adjacent Opus releases move?")
    axis = lambda v: 92 + 2.27 * v
    for pos, s in [
        (0, "Opus update"),
        (92, "D = 100 × squared feature distance"),
        (397, "Initial"),
        (479, "Matched"),
    ]:
        text(c, pos, 140, s, 10.2, INK, True, "right" if pos > 325 else "left")
    line(c, 0, 133, 480, 133, INK, 0.78)
    for val in (0, 20, 40, 60, 80, 100):
        line(c, axis(val), 20, axis(val), 132, GRID, 0.7)
        text(c, axis(val), 6, rounded(val, 0), 9.6, MUTED, False, "center")
    for i, (edge, x, y) in enumerate(rows):
        row = 120 - i * 22
        text(c, 0, row - 3.3, edge, 10.15, INK, i == 2)
        line(c, axis(0), row, axis(x), row, GRID, 2)
        point(c, axis(x), row + 3.2, BLUE, "dot", 3.45)
        if y is not None:
            point(c, axis(y), row - 3.4, RED, "target", 3.15)
        text(c, 397, row - 3.2, rounded(x, 1), 10.15, BLUE, i == 2, "right")
        text(
            c,
            479,
            row - 3.2,
            "—" if y is None else rounded(y, 1),
            10.15,
            RED,
            i == 2,
            "right",
        )
    point(c, 344, 9, BLUE)
    text(c, 352, 5.8, "Initial", 9.7, INK)
    point(c, 414, 9, RED, "target", 3.0)
    text(c, 422, 5.8, "Matched", 9.7, INK)
    finish(c)


def limits(path, rows):
    c = chart(
        path, 213, "Lower bounds on exceptions to a fixed set of reply distributions"
    )
    text(
        c,
        0,
        201,
        "Lower bound on requests outside the shared-source rule (%)",
        10.45,
        INK,
        True,
    )
    for o, s in [(0, "Two sources allowed"), (249, "Three sources allowed")]:
        text(c, o, 178, s, 11, INK, True)
        line(c, o, 171, o + 230, 171, INK, 0.8)
        axis = lambda p, base=o: base + 87 + p * 5
        for j in range(0, 26, 5):
            line(c, axis(j), 47, axis(j), 165, GRID if j else MUTED, 0.55)
            text(c, axis(j), 33, str(j) + "%", 8.9, MUTED, False, "center")
        for i, (title, a, b) in enumerate(rows[:3] if not o else rows[3:]):
            y = 150 - 41 * i
            text(c, o, y - 3, title, 9.9, INK)
            for p, col, off, shape in [(a, BLUE, 7, "dot"), (b, RED, -7, "target")]:
                line(c, axis(0), y + off, axis(p), y + off, col, 1.6)
                point(c, axis(p), y + off, col, shape, 2.55)
                text(
                    c,
                    axis(p) + 5,
                    y + off - 3,
                    rounded(p, 1),
                    9.4,
                    col,
                    True,
                    clear_grid=True,
                )
    point(c, 5, 11, BLUE, "dot", 3)
    text(c, 14, 7.4, "Initial panel", 10)
    point(c, 105, 11, RED, "target", 2.9)
    text(c, 114, 7.4, "Matched panel", 10)
    text(
        c,
        480,
        7.4,
        "Batch-level analysis gives 0% in all cases",
        9.8,
        MUTED,
        True,
        "right",
    )
    finish(c)


def queries(path, data):
    c = chart(path, 164, "Question count and correct Qwen labels")
    kinds = (
        ("Separate", GRAY, "dot", 5),
        ("Centered", RED, "hollow", 110),
        ("Balanced", BLUE, "target", 215),
    )
    for label, color, mark, x in kinds:
        point(c, x, 155, color, mark, 3)
        text(c, x + 9, 151.5, label, 9.65, INK)
    text(
        c, 480, 151.5, "Mean correct out of 12 (chance = 3)", 9.4, MUTED, False, "right"
    )
    for left, title, block in ((0, "Seen size", data[0]), (249, "New size", data[1])):
        text(c, left, 132, title, 10.3, INK, True)
        x = lambda j, a=left: a + 28 + 47.5 * j
        y = lambda v: 27 + 7.7 * v
        for tick in (0, 3, 6, 9, 12):
            line(
                c,
                left + 18,
                y(tick),
                left + 229,
                y(tick),
                MUTED if tick == 3 else GRID,
                0.8 if tick == 3 else 0.55,
            )
            text(
                c,
                left + 14,
                y(tick) - 3,
                str(tick),
                9.2,
                INK if tick == 3 else MUTED,
                False,
                "right",
            )
        for j, values in enumerate(block):
            text(c, x(j), 12.8, str(values[0]), 9.6, INK, False, "center")
        for j, (_, color, mark, _) in enumerate(kinds):
            pts = [(x(i) + (j - 1) * 7.7, y(q[j + 1])) for i, q in enumerate(block)]
            c.saveState()
            if j == 1:
                c.setDash(3, 2)
            for u, v in pairwise(pts):
                line(c, *u, *v, color, 1.1)
            c.restoreState()
        for j, (_, color, mark, _) in enumerate(kinds):
            for i, q in enumerate(block):
                point(c, x(i) + (j - 1) * 7.7, y(q[j + 1]), color, mark, 2.55)
        text(c, left + 123, 1.8, "Problems per checkpoint", 9.2, MUTED, False, "center")
    finish(c)


def prompt(path, panels):
    c = chart(path, 196, "Apparent method score under two coding requests")
    base = lambda v: 33 + (v + 0.4) * 232
    text(c, 0, 184, "Student minus merge score", 10.5, INK, True)
    point(c, 295, 187, BLUE, "dot", 3.2)
    text(c, 303, 183.5, "Standard", 9.9, BLUE, True)
    point(c, 400, 187, RED, "target", 3.0)
    text(c, 409, 183.5, "Code first", 9.9, RED, True)
    for j, (cap, series) in enumerate(panels):
        left = 39 + 230 * j
        x = lambda k, z=left: z + 20 + k * 51
        text(c, left + 99, 164, f"{cap:,}-token limit", 10.15, INK, True, "center")
        for tick in (-0.4, -0.3, -0.2, -0.1, 0, 0.1):
            y = base(tick)
            line(
                c,
                left,
                y,
                left + 195,
                y,
                INK if tick == 0 else GRID,
                0.9 if tick == 0 else 0.55,
            )
            if j == 0:
                text(
                    c,
                    left - 8,
                    y - 3.2,
                    rounded(tick, 1, tick != 0),
                    9.35,
                    INK if tick == 0 else MUTED,
                    tick == 0,
                    "right",
                )
        for k, version in enumerate(("4.7", "4.8", "5", "5.5")):
            text(c, x(k), 17, version, 9.9, INK, False, "center")
        text(c, left + 99, 2.75, "Opus release", 9.7, MUTED, False, "center")
        for request, offset, color, shape in (
            ("standard", -2.8, BLUE, "dot"),
            ("first", 2.8, RED, "target"),
        ):
            pts = series[request]
            c.saveState()
            if request == "first":
                c.setDash(3.5, 2)
            for k, (a, b) in enumerate(pairwise(pts)):
                line(
                    c,
                    x(k) + offset,
                    base(a[0]),
                    x(k + 1) + offset,
                    base(b[0]),
                    color,
                    1.35,
                )
            c.restoreState()
            for k, (z, a, b) in enumerate(pts):
                mid = x(k) + offset
                line(c, mid, base(a), mid, base(b), color, 1)
                for tick in (a, b):
                    line(c, mid - 2.35, base(tick), mid + 2.35, base(tick), color, 1)
                point(c, mid, base(z), color, shape, 2.75 if shape == "target" else 3.3)
    finish(c)


def boxes(path, rows):
    """Aligned panels. Position, direction and a count identify the two outcomes."""
    c = chart(path, 194, "Box use when both Opus replies pass")
    text(
        c,
        240,
        3,
        "4.8 to 5  ·  Only 1 Initial and 3 Matched batches have an untied vote.",
        9.7,
        INK,
        True,
        "center",
    )
    c.translate(0, 20)
    text(c, 0, 144, "Opus step", 10.1, INK, True)
    centers = (155, 363)
    ncols = (265, 477)
    for x, x_n, label in zip(centers, ncols, ("Initial", "Matched"), strict=True):
        text(c, x, 161, label, 10.5, INK, True, "center")
        text(c, x - 6, 144, "Earlier only", 9.7, BLUE, True, "right")
        text(c, x + 6, 144, "Later only", 9.7, RED, True)
        text(c, x_n, 144, "Pairs", 9.35, MUTED, False, "right")
        line(c, x, 20, x, 136, MUTED, 0.7)
        for t in (-50, 0, 50):
            z = x + t * 1.26
            text(c, z, 6, str(abs(t)), 9.5, MUTED, False, "center")
            if t:
                line(c, z, 20, z, 136, GRID, 0.5)
    line(c, 0, 137, W, 137, INK, 0.85)
    line(c, 0, 19, W, 19, RULE, 0.6)
    line(c, 277, 19, 277, 154, RULE, 0.55)
    for k, (edge, init, match) in enumerate(rows):
        y = 125 - k * 23.5
        text(c, 0, y - 3.35, edge.replace("→", "to"), 10.2, INK, k in (2, 3))
        for x, x_n, counts in zip(centers, ncols, (init, match), strict=True):
            if counts is None:
                text(c, x + 10, y - 3.2, "No data", 9.3, MUTED)
                continue
            a, b, n = counts
            box(c, x - 1 - a * 1.26, y - 4.3, a * 1.26, 8.6, BLUE)
            box(c, x + 1, y - 4.3, b * 1.26, 8.6, RED)
            text(
                c, x - a * 1.26 - 5, y - 3.3, a, 10, INK, True, "right", clear_grid=True
            )
            text(c, x + b * 1.26 + 5, y - 3.3, b, 10, INK, True, clear_grid=True)
            text(c, x_n, y - 3.25, n, 9.9, MUTED, False, "right")
    finish(c)


def referrals(path, rows):
    """Paired differences and change in differences in percentage points."""
    c = chart(path, 188, "Opus 5 minus 4.8 in eligibility for a second grade")
    for x, name, align in [
        (0, "Key format", "left"),
        (92, "Panel", "left"),
        (250, "Gap in percentage points", "center"),
        (478, "Estimate [interval]", "right"),
    ]:
        text(c, x, 174, name, 10, INK, True, align)
    line(c, 0, 166, W, 166, INK, 0.85)

    def scale(t):
        return 197 + 4.8 * t

    for v in (-10, 0, 10, 20, 30):
        line(
            c,
            scale(v),
            22,
            scale(v),
            166,
            INK if v == 0 else GRID,
            0.88 if v == 0 else 0.6,
        )
        text(
            c,
            scale(v),
            7,
            rounded(v, 0, True) if v else "0",
            9.5,
            MUTED,
            False,
            "center",
        )
    for k, (name, panel, v) in enumerate(rows):
        color, shape = (BLUE, "dot") if k % 2 == 0 else (RED, "target")
        y = 153 - 21 * k - 8 * (k // 2)
        if k % 2 == 0:
            text(c, 0, y - 13.5, name, 10, INK, True)
            if k:
                line(c, 0, y + 14.5, W, y + 14.5, RULE, 0.56)
        text(c, 92, y - 3.2, panel, 9.55, INK)
        whisker(c, scale, y, v, color, shape)
        val, lo, hi = v
        text(c, 396, y - 3.25, rounded(val, 1, True), 10, INK, True, "right")
        span = "[" + rounded(lo, 1) + ", " + rounded(hi, 1) + "]"
        text(c, 478, y - 3.25, span, 9.8, INK, False, "right")
    finish(c)
