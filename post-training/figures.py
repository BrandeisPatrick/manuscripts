"""Vector plots for the held-out training comparisons."""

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


def finish(c):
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


def header(c, x, y, s):
    text(c, x, y, s, 10.6, INK, True)


def rates(path, rows):
    """Counts by status, with the four changes of the second seed grouped."""
    c = chart(path, 209, "Correct decisions with different references")
    header(c, 1, 195, "Comparison")
    header(c, 163, 195, "No switch (18)")
    header(c, 290, 195, "Correct direction (18)")
    text(c, 479, 195, "Total", 10.6, INK, True, "right")
    line(c, 1, 188, 479, 188)
    for i, (label, a, b) in enumerate(rows):
        y = 176 - i * 18.3 - (18 if i >= 5 else 0)
        if i == 4:
            box(c, 0, y - 8.9, 480, 18, SOFT)
        if i == 5:
            text(c, 1, y + 15, "Reference rule at another seed", 9.7, MUTED, True)
            line(c, 181, y + 18, 480, y + 18)
        emph = i in (0, 4)
        text(c, 1, y - 3.5, label, 10, INK, emph)
        for x, v in ((163, a), (300, b)):
            box(c, x, y - 3.1, 87, 6.2, LIGHT)
            box(c, x, y - 3.1, 87 * v / 18, 6.2, BLUE)
            text(c, x + 106, y - 3.5, v, 10.1, BLUE, True, "right")
        text(c, 479, y - 3.5, f"{a + b}/36", 10.2, INK, emph, "right")
    finish(c)


def triangle(c, x, y, shade, sign):
    p = c.beginPath()
    p.moveTo(x + sign * 3.55, y)
    p.lineTo(x - 2.3 * sign, y + 2.8)
    p.lineTo(x - 2.3 * sign, y - 2.8)
    p.close()
    c.setFillColor(HexColor(shade))
    c.drawPath(p, stroke=0, fill=1)


def projections(path, rows):
    c = chart(path, 212, "How subtraction moves the score in each of 36 comparisons")
    text(c, 1, 195, "Pair", 10.5, INK, True)
    text(c, 75, 195, "A   Raw score S", 10.4, INK, True)
    text(c, 290, 195, "B   Corrected S (expanded)", 10.4, INK, True)
    for j, (left, right, lo, hi, ticks) in enumerate(
        [
            (65, 251, -1, 8.6, [-1, 0, 2, 4, 6, 8]),
            (282, 476, -1.75, 1.75, [-1.5, -0.5, 0, 0.5, 1.5]),
        ]
    ):

        def at(t, left=left, right=right, lo=lo, hi=hi):
            return left + (t - lo) / (hi - lo) * (right - left)

        box(c, at(-0.5), 47, at(0.5) - at(-0.5), 136, SOFT)
        for t in ticks:
            text(c, at(t), 33, rounded(t, j), 9.35, MUTED, False, "center")
        for t in (-0.5, 0.5):
            line(c, at(t), 47, at(t), 183, MUTED, 0.8)
        for y in [47, 92, 137, 183]:
            line(c, left, y, right, y, RULE, 0.55)
        for i, (a, b) in enumerate([(2, 4), (2, 9), (4, 9)]):
            y = 160 - 45 * i
            if j == 0:
                text(c, 0, y + 2, f"{a}B to {b}B", 10.1, INK, True)
                off = next(p[-2] - p[-1] for p in rows if (p[0], p[1]) == (a, b))
                text(c, 0, y - 11.3, "−" + rounded(off, 3), 9.7, MUTED)
            for record in rows:
                if (record[0], record[1]) != (a, b):
                    continue
                _, _, seed, u, v, pre, post = record
                val = post if j else pre
                assert lo <= val <= hi
                yy = y + (seed - 43) * 5.25
                if u == v:
                    yy += 7.875 if u == 1 else -7.875
                    point(c, at(val), yy, INK, "hollow", 2.18)
                else:
                    triangle(c, at(val), yy, BLUE if v > u else RED, 1 if v > u else -1)
                if j == 1 and i == 1 and u == 1 and v == 1 and seed == 44:
                    line(c, at(val) - 3.2, yy, at(val) - 22, yy, MUTED, 0.8)
                    text(
                        c,
                        at(val) - 24,
                        yy - 3,
                        rounded(val, 3),
                        9.25,
                        INK,
                        True,
                        "right",
                    )
                if j == 1 and i == 2 and u == 0 and v == 1 and seed == 44:
                    line(c, at(val) + 4.8, yy + 1, at(val) + 19, yy + 10, MUTED, 0.8)
                    text(
                        c, at(val) + 21, yy + 7, rounded(val, 3, True), 9.25, INK, True
                    )
    for x, v, label in [
        (3, -1, "Adaptive to unit"),
        (154, 0, "No switch"),
        (298, 1, "Unit to adaptive"),
    ]:
        if v:
            triangle(c, x + 2, 11, BLUE if v > 0 else RED, v)
        else:
            point(c, x + 2, 11, INK, "hollow", 2.4)
        text(c, x + 12, 7.6, label, 9.7, INK)
    finish(c)


def references(path, rows):
    c = chart(path, 376, "Sensitivity to the reference recipe at both output limits")
    text(c, 1, 358, "Reference recipe", 10.4, INK, True)
    text(c, 202, 358, "Correct out of 36", 10.4, INK, True)
    for x, name, shade, shape in [
        (393, "16K", BLUE, "dot"),
        (448, "8K", RED, "target"),
    ]:
        point(c, x, 362, shade, shape, 3)
        text(c, x + 8, 358, name, 10, shade, True)
    line(c, 0, 350, 480, 350)

    def at(n):
        return 169 + n * 5.44

    for t in (0, 9, 18, 27, 36):
        line(c, at(t), 22, at(t), 348, GRID if t != 18 else RULE, 0.68)
        text(c, at(t), 7, t, 9.6, MUTED, False, "center")
    for i, (label, a, b) in enumerate(rows):
        y = 339 - i * 18
        if i in (3, 8, 15):
            line(c, 0, y + 9, 480, y + 9, RULE, 0.46)
        text(c, 1, y - 3.4, label, 9.7, INK, i in (0, 3))
        line(c, at(a), y + 2.45, at(b), y - 2.45, GRAY, 0.8)
        point(c, at(a), y + 2.45, BLUE, "dot", 2.9)
        point(c, at(b), y - 2.45, RED, "target", 2.64)
        text(c, 418, y - 3.4, a, 10, BLUE, True, "right")
        text(c, 472, y - 3.4, b, 10, RED, True, "right")
    finish(c)


def scatter(path, rows):
    c = chart(
        path,
        228,
        "Changes in answer accuracy and mean length on fixed-size comparisons",
    )

    def xx(v):
        return 42 + (v + 4) * 241 / 12

    def yy(v):
        return 44 + (v + 0.45) * 181 / 0.9

    for v in (-4, -2, 0, 2, 4, 6, 8):
        line(c, xx(v), 44, xx(v), 225, GRID if v else MUTED, 0.62 if v else 0.9)
        text(c, xx(v), 30, rounded(v, 0), 9.5, MUTED, False, "center")
    for u in (-0.4, -0.2, 0, 0.2, 0.4):
        line(c, 42, yy(u), 283, yy(u), GRID if u else MUTED, 0.62 if u else 0.9)
        text(c, 35, yy(u) - 3, rounded(u, 1), 9.5, MUTED, False, "right")
    for kind, x, y in rows:
        assert -4 <= x <= 8 and -0.45 <= y <= 0.45
        marker(c, xx(x), yy(y), kind)
    text(c, 163, 8, "Mean accuracy change (pp)", 10.15, INK, True, "center")
    text(c, 302, 209, "54 same-size pairs", 10.25, INK, True)
    for i, (label, kind, n) in enumerate(
        [
            ("Weighting only", "reweight", 18),
            ("Higher cap only", "limit", 18),
            ("Both, higher cap", "both_up", 9),
            ("Both, lower cap", "opposed", 9),
        ]
    ):
        y = 186 - 20 * i
        marker(c, 309, y, kind)
        text(c, 321, y - 3.4, label, 9.8)
        text(c, 478, y - 3.4, n, 9.85, INK, True, "right")
    line(c, 302, 108, 479, 108)
    text(c, 302, 92, "Vertical axis", 10, INK, True)
    for i, t in enumerate(
        [
            "Mean log length ratio",
            "across six test suites.",
            "Positive values indicate",
            "longer answers.",
        ]
    ):
        text(c, 302, 74 - i * 13.5, t, 9.6, MUTED)
    finish(c)


def marker(c, x, y, k):
    if k == "reweight":
        point(c, x, y, BLUE, "dot", 2.7)
    elif k == "limit":
        point(c, x, y, RED, "target", 2.4)
    elif k == "both_up":
        point(c, x, y, INK, "hollow", 2.8)
    elif k == "opposed":
        for s in [-1, 1]:
            line(c, x - 2.8, y - s * 2.8, x + 2.8, y + s * 2.8, INK, 1.35)
    else:
        raise ValueError(k)


def range_plot(path, rows):
    """Acceptable calibration contrasts in the two observed scalar measurements."""
    c = chart(path, 145, "Calibration effects that can separate all four assignments")
    header(c, 0, 132, "Test pair")
    for j, (task, title) in enumerate(
        (("aime", "A   Test on AIME"), ("math500", "B   Test on MATH-500"))
    ):
        start = 75 + j * 216
        text(c, start, 132, title, 10.45, INK, True)

        def x(v, start=start):
            return start + v * 22.75

        for tick in (0, 2, 4, 6, 8):
            line(c, x(tick), 43, x(tick), 124, RULE if not tick else GRID, 0.75)
            text(c, x(tick), 30, tick, 9.7, MUTED, False, "center")
        cases = [r[1:] for r in rows if r[0] == task]
        for i, (a, b, _k, lo, hi, fit1, fit2) in enumerate(cases):
            y = 110 - 27 * i
            if not j:
                text(c, 1, y - 3.5, a + " to " + b, 10.1, INK, True)
            assert 0 <= lo < hi < 8 and (lo < fit1 < hi) == (j == 0)
            assert (lo < fit2 < hi) == (j == 0)
            line(c, x(lo), y, x(hi), y, MUTED, 2.0)
            for end in [lo, hi]:
                point(c, x(end), y, MUTED, "hollow", 2.7)
            for value, side, color, shape in [
                (fit1, 1, BLUE, "dot"),
                (fit2, -1, RED, "target"),
            ]:
                line(c, x(value), y, x(value), y + side * 5, color, 0.95)
                point(c, x(value), y + side * 5.3, color, shape, 3.1)
    line(c, 0, 20, 480, 20)
    line(c, 1, 8, 20, 8, MUTED, 2)
    for x0 in [3, 20]:
        point(c, x0, 8, MUTED, "hollow", 2.5)
    text(c, 28, 4.5, "Valid range (pp)", 9.85)
    point(c, 159, 8, BLUE, "dot", 3.1)
    text(c, 168, 4.5, "Fit on AIME", 9.85)
    point(c, 305, 8, RED, "target", 3.1)
    text(c, 315, 4.5, "Fit on MATH-500", 9.85)
    finish(c)


def transfer(path, rows, cutoff, low, high):
    """Paired math changes. Separate the two mixtures vertically within each row."""
    c = chart(path, 184, "A single math score reproduces the transferred decisions")

    def x(v):
        return 103 + float(v) * 113

    left = x(0)
    right = x(3.2)
    text(c, 0, 169, "Change", 10.3, INK, True)
    text(c, 103, 169, "Absolute change in math accuracy (points)", 10.3, INK, True)
    box(c, x(low), 37, x(high) - x(low), 106, "#DCE8EA")
    for tick in range(4):
        line(c, x(tick), 37, x(tick), 143, GRID, 0.75)
        text(c, x(tick), 24, tick, 9.6, MUTED, False, "center")
    line(c, x(cutoff), 37, x(cutoff), 143, INK, 1)
    text(c, x(cutoff) + 5, 149, "Qwen cutoff " + rounded(cutoff, 2), 9.6, INK, True)
    text(c, x(low) - 2, 149, rounded(low, 2), 9.35, MUTED, False, "right")
    text(c, x(high) + 2, 149, rounded(high, 2), 9.35, MUTED)
    for h in (low, high):
        line(c, x(h), 37, x(h), 144, MUTED, 0.6)
    for y in (37, 72, 107, 143):
        line(c, left, y, right, y, RULE, 0.45)
    for i, (kind, label) in enumerate(
        (("both", "Both"), ("model", "Model only"), ("prompts", "Source only"))
    ):
        y = 125 - 35 * i
        text(c, 0, y - 3, label, 9.95, INK, True)
        panel = [row for row in rows if row["change"] == kind]
        assert len(panel) == 8
        for row in panel:
            shift = 5 if row["mixture"] == "single" else -5
            truth = int(row["truth"])
            v = abs(float(row["math_change"]))
            yy = y + shift
            if truth:
                triangle(c, x(v), yy, BLUE if truth > 0 else RED, truth)
            else:
                point(c, x(v), yy, INK, "hollow", 2.65)
            if int(row["math_call"]) != truth:
                line(c, x(v) + 5, yy, x(v) + 14, yy - 5, INK, 0.75)
                text(c, x(v) + 15, yy - 9, "miss", 9, INK, True)
    point(c, 4, 8, INK, "hollow", 2.7)
    text(c, 14, 4.4, "No switch", 9.7)
    triangle(c, 110, 8, BLUE, 1)
    text(c, 119, 4.4, "To TrustMOPD", 9.7)
    triangle(c, 236, 8, RED, -1)
    text(c, 245, 4.4, "To Uniform", 9.7)
    box(c, 346, 3, 15, 10, "#DCE8EA")
    line(c, 346, 3, 346, 13, MUTED, 0.55)
    line(c, 361, 3, 361, 13, MUTED, 0.55)
    text(c, 368, 4.4, "Post hoc fit", 9.7)
    finish(c)
