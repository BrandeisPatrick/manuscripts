"""Reproducible vector figures for the filtering study."""

import itertools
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


def ordering(path, data):
    c = chart(path, 143, "Abstention when the error penalty changes")

    def x(a):
        return 84 + float(a) * 3.92

    text(c, 1, 132, "Error cost", 10, INK, True)
    text(c, 201, 132, "Abstentions (% of attempts)", 10, INK, True, "center")
    for center, label, color, symbol in (
        (371, "Trained", BLUE, "dot"),
        (446, "Fixed", RED, "target"),
    ):
        text(c, center + 5, 132, label, 10, color, True, "center")
        point(
            c, center - 22 if label == "Fixed" else center - 25, 136, color, symbol, 2.9
        )
    line(c, 0, 125, W, 125, RULE)
    for t in range(0, 61, 15):
        line(c, x(t), 19, x(t), 125, GRID, 0.65)
        text(c, x(t), 4, t, 9.5, MUTED, False, "center")
    for i, (price, a, b) in enumerate(data):
        y = 114 - i * 21
        text(c, 30, y - 3.3, str(price), 10.6, INK, False, "right")
        line(c, x(0), y + 3.4, x(a), y + 3.4, BLUE, 1.25)
        point(c, x(a), y + 3.4, BLUE, "dot", 2.75)
        c.setDash(3, 1.7)
        line(c, x(0), y - 3.4, x(b), y - 3.4, RED, 1.1)
        c.setDash()
        point(c, x(b), y - 3.4, RED, "target", 2.6)
        for edge, v, digits, clr in [(394, a, 2, BLUE), (469, b, 1, RED)]:
            text(c, edge, y - 3.4, rounded(v, digits), 10.4, clr, True, "right")
    line(c, 0, 19, W, 19, RULE)
    finish(c)


def calibration(path, rows):
    c = chart(path, 159, "Which rejected answers contradict a calibrated cutoff?")

    def x(p):
        return 157 + float(p) * 240

    text(c, 1, 147, "Answers", 10, INK, True)
    text(c, 142, 147, "Share", 10, INK, True, "right")
    text(c, 457, 147, "Correct", 10, INK, True, "center")
    line(c, 152, 150, 170, 150, GRAY, 4)
    text(c, 176, 147, "Allowed score", 10, INK)
    point(c, 269, 150, BLUE, "dot", 3.1)
    text(c, 278, 147, "Implied accuracy", 10, INK)
    line(c, 0, 140, W, 140)
    for t in range(0, 101, 20):
        line(c, x(t / 100), 21, x(t / 100), 140, GRID)
        text(c, x(t / 100), 5, str(t) + "%", 9.3, MUTED, False, "center")
    for i, (name, share, lo, hi, p) in enumerate(rows):
        y = 128 - 23.6 * i
        miss = p < lo or p > hi
        color = RED if miss else BLUE
        text(c, 1, y - 3.4, name, 10, color if miss else INK, miss)
        text(c, 142, y - 3.4, rounded(share, 2) + "%", 10, INK, False, "right")
        line(c, x(lo), y, x(hi), y, GRAY, 4.1)
        for limit in [lo, hi]:
            line(c, x(limit), y - 4, x(limit), y + 4, GRAY, 1)
        if miss:
            c.setDash(2.7, 1.6)
            line(c, x(min(hi, max(lo, p))), y, x(p), y, color, 1.3)
            c.setDash()
        point(c, x(p), y, WHITE, "dot", 5.0)
        point(c, x(p), y, color, "target" if miss else "dot", 3.6)
        text(c, 478, y - 3.4, rounded(100 * p, 1) + "%", 10.25, color, True, "right")
    line(c, 0, 21, W, 21)
    finish(c)


def sweeps(path, rows):
    c = chart(path, 161, "Same reward on three Granite training procedures")
    text(c, 0, 150, "Abstentions (% of attempts)", 10, INK, True)
    text(c, 479, 150, "Granite 3.3 2B  /  MedMCQA", 9.6, MUTED, False, "right")
    for i, (header, points) in enumerate(rows):
        left = 27 + 155 * i
        width = 128

        def sx(r, left=left):
            return left + (r + 0.5) * 160

        def sy(v):
            return 35 + v * 0.82

        text(c, left + width / 2, 128, header, 10.4, INK, True, "center")
        for t in (0, 50, 100):
            line(c, left, sy(t), left + width, sy(t), RULE if t == 0 else GRID, 0.7)
            if i == 0:
                text(c, left - 6, sy(t) - 3, str(t), 9, MUTED, False, "right")
        for tick in (-0.5, 0, 0.3):
            if tick == 0:
                line(c, sx(tick), sy(0), sx(tick), sy(100), RULE, 0.85)
            line(c, sx(tick), sy(0) - 2, sx(tick), sy(0), GRAY, 0.75)
            text(
                c,
                sx(tick),
                20,
                rounded(tick, 1) if tick else "0",
                9,
                MUTED,
                False,
                "center",
            )
        for (a, b), (u, v) in itertools.pairwise(points):
            line(c, sx(a), sy(b), sx(u), sy(v), BLUE, 1.45)
        for a, b in points:
            point(
                c,
                sx(a),
                sy(b),
                RED if a == 0 else BLUE,
                "target" if a == 0 else "dot",
                3.3 if a == 0 else 2.8,
            )
            if a == 0:
                text(
                    c,
                    sx(a) + (7 if i == 2 else -7),
                    sy(b) + 8,
                    rounded(b, 0) + "%",
                    10.5,
                    RED,
                    True,
                    "left" if i == 2 else "right",
                    clear_grid=True,
                )
    text(c, 240, 2, "Reward for abstaining", 10, INK, True, "center")
    finish(c)


def releases(path, rows):
    c = chart(path, 192, "Opus 4.8 and 5 under two response instructions")
    L = 151

    def x(t):
        return L + float(t) * 3.22

    text(c, 0, 166, "Panel / token cap", 10, INK, True)
    text(c, 247, 181, "Opus 4.8 vs. 5", 10.4, INK, True, "center")
    text(
        c,
        247,
        166,
        "Total variation in marker position (pp)",
        9.55,
        INK,
        True,
        "center",
    )
    text(c, 477, 166, "Feasible range", 10, INK, True, "right")
    line(c, 0, 159, W, 159)
    for v in (0, 20, 40, 60):
        line(c, x(v), 20, x(v), 159, GRID, 0.7)
        text(c, x(v), 5, str(v), 9.5, MUTED, False, "center")
    for i, (name, a, b) in enumerate(rows):
        y = 148 - i * 21 - (11 if i >= 4 else 0)
        if i == 4:
            line(c, 0, y + 16, W, y + 16, RULE, 0.7)
        text(c, 0, y - 3.4, name, 10.2, INK, False)
        color = BLUE if i < 4 else RED
        if a == b:
            point(c, x(a), y, color, "target" if i >= 4 else "dot", 3.6)
        else:
            line(c, x(a), y, x(b), y, color, 4.5)
            for v in (a, b):
                line(c, x(v), y - 4.4, x(v), y + 4.4, color, 1.2)
        label = rounded(a, 1) if a == b else rounded(a, 1) + "–" + rounded(b, 1)
        text(c, 472, y - 3.5, label, 10.4, color, True, "right")
    line(c, 0, 20, W, 20)
    finish(c)
