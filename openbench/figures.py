"""Draw the paper's vector figures from matched OpenBench measurements."""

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
BLUE = "#135D8B"
RED = "#A84412"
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


def whisker(c, y, place, triple, color, symbol="dot", radius=3.25):
    p, lo, hi = map(place, triple)
    line(c, lo, y, hi, y, color, 1.85)
    for end in (lo, hi):
        line(c, end, y - 3, end, y + 3, color, 1.05)
    point(c, p, y, color, symbol, radius)


def scale(c, left, right, bottom, top, ticks, limits=None, digits=0):
    lo, hi = limits or (ticks[0], ticks[-1])

    def place(x):
        if not lo - 1e-6 <= x <= hi + 1e-6:
            raise ValueError(f"{x} outside scale {lo}, {hi}")
        return left + (x - lo) / (hi - lo) * (right - left)

    for t in ticks:
        x = place(t)
        line(c, x, bottom, x, top, GRID if t else MUTED, 0.6 if t else 0.95)
        text(c, x, bottom - 13, rounded(t, digits), 9.25, MUTED, align="center")
    line(c, left, bottom, right, bottom, RULE, 0.6)
    return place


def transitions(out, rows):
    c = chart(
        out / "transitions.pdf",
        170,
        "Task-specific opening change and loss of extractable functions",
    )
    left = scale(c, 81, 224, 17, 135, [0, 3, 6, 9, 12])
    right = scale(c, 289, 436, 17, 135, [0, 5, 10, 15, 20], (-1, 21))
    text(c, 1, 148, "Update", 10, INK, True)
    text(c, 81, 148, "A   Task-specific change (J)", 10.7, INK, True)
    text(c, 274, 148, "B   Extraction loss (pp)", 10.7, INK, True)
    line(c, 1, 141, 479, 141)
    line(c, 267, 17, 267, 135, GRID, 0.6)
    for i, (name, j, gap) in enumerate(rows):
        y = 124 - i * 24
        active = i == 3
        color = RED if active else BLUE
        mark = "target" if active else "dot"
        text(
            c, 1, y - 3.4, name.replace("→", "to"), 10.4, RED if active else INK, active
        )
        for x, place, stats in [(258, left, j), (479, right, gap)]:
            whisker(c, y, place, stats, color, mark)
            text(
                c,
                x,
                y - 3.4,
                rounded(stats[0], 2 if x == 258 else 1),
                10.45,
                color,
                True,
                "right",
            )
    finish(c)


def controls(out, rows):
    c = chart(
        out / "controls.pdf", 179, "Middle-step excess in open checkpoint controls"
    )
    place = scale(c, 169, 372, 17, 147, [-1, -0.5, 0, 0.5, 1, 1.5], digits=1)
    text(c, 1, 162, "Pair of checkpoints", 10.3, INK, True)
    text(c, 169, 162, "Middle-step excess (E)", 10.3, INK, True)
    text(c, 479, 162, "Estimate [95% CI]", 10.3, INK, True, "right")
    line(c, 0, 155, 479, 155)
    for i, (name, q, is_null) in enumerate(rows):
        y = 136 - 21.4 * i
        color = MUTED if is_null else BLUE
        text(c, 1, y - 3.4, name, 10, INK)
        whisker(c, y, place, q, color, "hollow" if is_null else "dot")
        s, lo, hi = (rounded(x, 2) for x in q)
        text(
            c, 479, y - 3.4, s + " [" + lo + ", " + hi + "]", 9.5, color, False, "right"
        )
        if i == 3:
            line(c, 1, y - 10.4, 479, y - 10.4, GRID)
    finish(c)


def bar(c, x, y, w, h, color, hatch=False):
    c.setFillColor(HexColor(color))
    c.rect(x, y, w, h, fill=1, stroke=0)
    if hatch:
        c.saveState()
        p = c.beginPath()
        p.rect(x, y, w, h)
        c.clipPath(p, stroke=0)
        start = x - h
        while start < x + w:
            line(c, start, y, start + h, y + h, WHITE, 1.1)
            start += 4
        c.restoreState()


def delivery(out, levels):
    c = chart(
        out / "delivery.pdf",
        210,
        "Three outcomes of a coding request under a 512-token cap",
    )
    palette = ["#0C4264", "#51899A", "#CA692F"]
    for x, label, k in [
        (1, "Function, normal stop", 0),
        (170, "Function, capped", 1),
        (313, "No function extracted", 2),
    ]:
        bar(c, x, 196, 14, 9, palette[k], k == 1)
        text(c, x + 19, 196, label, 10, INK)
    text(c, 1, 157, "Opus", 10.2, INK, True)
    text(c, 47, 157, "Share of replies (%)", 10.2, INK, True)
    text(c, 361, 174, "Function extracted", 9.4, INK, True, "center")
    line(c, 316, 169, 406, 169)
    for x, label, k in [
        (358, "Normal", 0),
        (406, "Capped", 1),
        (479, "No function", 2),
    ]:
        text(c, x, 157, label, 9.5, INK, True, "right")
        bar(c, x - 35, 150, 34, 3.1, palette[k], k == 1)
    line(c, 0, 150, 303, 150)
    xx = scale(c, 47, 299, 17, 144, [0, 25, 50, 75, 100])
    for i, (v, counts) in enumerate(levels):
        y = 133 - 21 * i
        text(c, 1, y - 3.4, v, 10.4, INK, True)
        cum = 0
        for j, (k, x) in enumerate(zip(counts, (358, 406, 479), strict=True)):
            width = xx(100 * (cum + k) / sum(counts)) - xx(100 * cum / sum(counts))
            if width > 0:
                bar(
                    c, xx(100 * cum / sum(counts)), y - 6, width, 12, palette[j], j == 1
                )
            cum += k
            text(
                c,
                x,
                y - 3.4,
                str(k),
                10.3,
                RED if j == 2 and k else INK,
                j == 2,
                "right",
            )
    finish(c)


def repeatability(out, rows):
    c = chart(
        out / "repetition.pdf",
        159,
        "Repeat similarity for rewriting versus the other tasks",
    )
    left, right = 29, 329

    def X(i):
        return left + (right - left) * i / 5

    def Y(y):
        return 19 + (y + 5) * 4.4

    for val in [-5, 0, 5, 10, 15, 20]:
        y = Y(val)
        line(
            c, left, y, right, y, MUTED if val == 0 else GRID, 0.8 if val == 0 else 0.55
        )
        text(c, left - 8, y - 3.2, rounded(val, 0), 9.5, MUTED, align="right")
    text(
        c,
        left,
        147,
        "Repeatability C (rewrite minus mean of solve and code)",
        9.65,
        INK,
        True,
    )
    text(c, 479, 147, "Opus 5 minus 4.8", 10.1, INK, True, "right")
    for i in range(1, len(rows)):
        line(c, X(i - 1), Y(rows[i - 1][1][0]), X(i), Y(rows[i][1][0]), MUTED, 1)
    for i, (name, score, _) in enumerate(rows):
        x = X(i)
        text(c, x, 3, name, 10.2, INK, i == 4, "center")
        tint = RED if i == 4 else BLUE
        if not -5 <= score[1] < score[2] <= 20:
            raise ValueError("Repetition interval clipped")
        line(c, x, Y(score[1]), x, Y(score[2]), tint, 1.65)
        for value in score[1:]:
            line(c, x - 3, Y(value), x + 3, Y(value), tint, 1.15)
        point(c, x, Y(score[0]), tint, "target" if i == 4 else "dot")
        text(
            c,
            x + 8 if i in (0, 1, 3, 4) else x - 8,
            Y(score[0]) + (5.8 if i in (0, 1, 2, 5) else -2.5 if i == 4 else 1.8),
            rounded(score[0], 1),
            9.3,
            tint,
            True,
            "left" if i in (0, 1, 3, 4) else "right",
            clear_grid=True,
        )
    line(c, 346, 17, 346, 115, GRID)
    for i, task in enumerate(("Solve", "Code", "Rewrite")):
        y = 99 - i * 32
        diff = rows[4][2][i] - rows[3][2][i]
        text(c, 358, y, task, 10, INK)
        text(
            c,
            478,
            y,
            rounded(diff, 2, True),
            10,
            RED if i == 2 else BLUE,
            True,
            "right",
        )
    finish(c)


def heldout(out, rows):
    c = chart(
        out / "heldout.pdf",
        176,
        "Held-out responses missing an extractable function, out of 96",
    )
    text(c, 1, 162, "Missing per 96 coding replies", 10.3, INK, True)
    point(c, 294, 165, BLUE, "hollow")
    text(c, 303, 162, "Opus 4.8", 10, INK)
    point(c, 391, 165, RED, "target")
    text(c, 400, 162, "Opus 5", 10, INK)
    text(c, 1, 130, "Tokens", 9.8, INK, True)
    text(c, 48, 130, "Request", 9.8, INK, True)
    text(c, 120, 130, "A  Extraction", 10.0, INK, True)
    text(c, 300, 130, "B  Closed block", 10.0, INK, True)
    for endpoint in (282, 472):
        text(c, endpoint - 26, 130, "4.8", 10, BLUE, True, "center")
        text(c, endpoint, 130, "5", 10, RED, True, "center")
    line(c, 1, 123, 479, 123)
    scales = [
        scale(c, 124, 229, 17, 114, [0, 6, 12, 18, 24]),
        scale(c, 305, 413, 17, 114, [0, 6, 12, 18, 24]),
    ]
    for i, (cap, order, a, b) in enumerate(rows):
        y = 102 - 24 * i
        text(c, 2, y - 3.3, cap, 10, INK)
        text(c, 48, y - 3.3, order, 10, INK)
        for k, pair in enumerate((a, b)):
            one, two = pair
            p = scales[k]
            # Stagger the points vertically for identical counts.
            line(c, p(one), y + 4.0, p(two), y - 4.0, RULE, 1.1)
            point(c, p(one), y + 4, BLUE, "hollow", 2.9)
            point(c, p(two), y - 4, RED, "target", 2.9)
            endpoint = 282 if not k else 472
            text(c, endpoint - 26, y - 3.4, str(one), 10, BLUE, True, "center")
            text(c, endpoint, y - 3.4, str(two), 10, RED, True, "center")
        if i == 1:
            line(c, 0, y - 12, 479, y - 12, GRID, 0.9)
    finish(c)
