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
        163,
        "Task-specific change, coding-only opening distance and extraction loss",
    )
    # Each column has its own scale. Changes align vertically by update.
    jscale = scale(c, 73, 164, 17, 132, [0, 4, 8, 12])
    mscale = scale(c, 214, 304, 17, 132, [0, 15, 30, 45])
    fscale = scale(c, 353, 443, 17, 132, [0, 5, 10, 15, 20], (-1, 21))
    for x, label in [
        (1, "Update"),
        (69, "A   All tasks (J)"),
        (207, "B   Code MMD² (×50)"),
        (347, "C   Extraction loss (pp)"),
    ]:
        text(c, x, 147, label, 10.15, INK, True)
    line(c, 1, 140, 479, 140)
    for x in (202, 342):
        line(c, x, 17, x, 134, GRID, 0.6)
    for i, (name, j, mmd, loss) in enumerate(rows):
        y = 122 - i * 23.5
        active = i == 3
        color = RED if active else BLUE
        mark = "target" if active else "dot"
        text(c, 1, y - 3.4, name.replace("→", "to"), 10, RED if active else INK, active)
        for x, place, stats, digits in [
            (197, jscale, j, 2),
            (336, mscale, mmd, 1),
            (479, fscale, loss, 1),
        ]:
            whisker(c, y, place, stats, color, mark, 2.85)
            text(c, x, y - 3.4, rounded(stats[0], digits), 10, color, True, "right")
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
    text(c, 349, 174, "Function extracted", 9.4, INK, True, "center")
    line(c, 306, 169, 389, 169)
    for x, label, k in [
        (344, "Normal", 0),
        (389, "Capped", 1),
        (479, "None extracted", 2),
    ]:
        text(c, x, 157, label, 9.5, INK, True, "right")
        bar(c, x - 35, 150, 34, 3.1, palette[k], k == 1)
    line(c, 0, 150, 294, 150)
    xx = scale(c, 47, 290, 17, 144, [0, 25, 50, 75, 100])
    for i, (v, counts) in enumerate(levels):
        y = 133 - 21 * i
        text(c, 1, y - 3.4, v, 10.4, INK, True)
        cum = 0
        for j, (k, x) in enumerate(zip(counts, (344, 389, 479), strict=True)):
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
    line(c, 346, 12, 346, 134, GRID)
    text(c, 478, 130, "Change by task", 9.7, MUTED, True, "right")
    line(c, 357, 31, 479, 31, RULE)
    text(c, 358, 14, "Change in C", 9.5, INK, True)
    text(
        c,
        478,
        14,
        rounded(rows[4][1][0] - rows[3][1][0], 2, True),
        9.8,
        RED,
        True,
        "right",
    )
    for i, task in enumerate(("Solve", "Code", "Rewrite")):
        y = 105 - i * 29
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


def heldout(out, differences, counts):
    c = chart(
        out / "heldout.pdf",
        251,
        "Gaps between Opus releases and counts within Opus 5 under four requests",
    )
    text(
        c,
        1,
        238,
        "A   Opus 4.8 minus 5 at 512 tokens, standard request (percentage points)",
        10.4,
        INK,
        True,
    )
    point(c, 224, 220, BLUE, "dot", 3)
    text(c, 337, 216.8, "Initial, 96 problems", 9.3, BLUE, True, "right")
    point(c, 351, 220, RED, "hollow", 3)
    text(c, 479, 216.8, "Held out, 48 problems", 9.3, RED, True, "right")
    text(c, 1, 216.8, "Measure", 9.6, INK, True)
    line(c, 1, 211, 479, 211)
    place = scale(c, 102, 275, 138, 207, [0, 15, 30, 45, 60], (-4, 61))
    for i, (name, first, second) in enumerate(differences):
        y = 196 - i * 23.5
        text(c, 1, y - 3.3, name, 9.9, INK)
        whisker(c, y + 4, place, first, BLUE, "dot", 2.8)
        whisker(c, y - 4, place, second, RED, "hollow", 2.8)
        text(c, 337, y - 3.3, rounded(first[0], 2), 10, BLUE, True, "right")
        text(
            c,
            479,
            y - 3.3,
            rounded(second[0], 3 if i == 1 else 2),
            10,
            RED,
            True,
            "right",
        )
    text(
        c,
        1,
        104,
        "B   Opus 5 on the 48 held-out problems (counts per 96 replies)",
        10.4,
        INK,
        True,
    )
    xs = (143, 261, 379)
    for x, label in [
        (1, "Tokens"),
        (51, "Request"),
        *zip(xs, ("Early definition", "Function", "Strict extraction"), strict=True),
    ]:
        text(c, x, 84, label, 9.6, INK, True)
    line(c, 1, 78, 479, 78)
    for i, (cap, arm, values) in enumerate(counts):
        y = 67 - i * 19
        text(c, 1, y - 3.4, cap, 10, INK)
        text(c, 51, y - 3.4, arm, 10, INK)
        for x, number in zip(xs, values, strict=True):
            if not 0 <= number <= 96:
                raise ValueError("Unexpected intervention count")
            bar(c, x, y - 3.8, 75, 7.6, "#E6ECF0")
            bar(c, x, y - 3.8, 75 * number / 96, 7.6, "#23516B")
            text(c, x + 100, y - 3.3, str(number), 10, INK, True, "right")
        if i == 1:
            line(c, 1, y - 9.5, 479, y - 9.5, GRID, 0.85)
    finish(c)


def matched_steps(out, rows):
    """Raw matched estimates, with a common scale for the two extraction rules."""
    c = chart(
        out / "matched_steps.pdf", 127, "What changed on the matched coding prompts?"
    )
    axes = [
        scale(c, l, r, 17, 94, [0, 20, 40, 60])
        for l, r in [(72, 154), (212, 294), (354, 436)]
    ]
    for x, label in [
        (1, "Opus"),
        (67, "A   Code MMD² (×50)"),
        (206, "B   Function loss (pp)"),
        (348, "C   Strict loss (pp)"),
    ]:
        text(c, x, 109, label, 10.35, INK, True)
    line(c, 1, 101, 479, 101)
    for x in (203, 345):
        line(c, x, 17, x, 96, GRID)
    for i, (name, *metrics) in enumerate(rows):
        y = 81 - 25 * i
        color = (BLUE, RED, MUTED)[i]
        mark = ("dot", "target", "hollow")[i]
        text(c, 1, y - 3.4, name, 10.1, color, i != 2)
        for right, place, values in zip((197, 339, 479), axes, metrics, strict=True):
            whisker(c, y, place, values, color, mark, 3.2)
            text(c, right, y - 3.4, rounded(values[0], 2), 10.15, color, True, "right")
    finish(c)


def positions(out, rows):
    """Both columns use the middle step minus its predecessor."""
    c = chart(out / "positions.pdf", 285, "Effects of moving each coding instruction")
    text(c, 1, 270, "Position", 10.3, INK, True)
    text(c, 126, 270, "A   Opening difference (−D)", 10.1, INK, True)
    text(c, 309, 270, "B   Loss difference (L, pp)", 10.1, INK, True)
    text(c, 1, 255, "Code 1 / Code 2", 9.55, MUTED)
    line(c, 1, 247, 479, 247)
    line(c, 302, 18, 302, 244, GRID)
    for number, left, right, values, pad in (
        (1, 128, 255, 296, 40),
        (2, 311, 438, 479, 30),
    ):
        text(c, left, 255, "Earlier larger", 9.0, MUTED)
        text(c, right, 255, "Later larger", 9.0, MUTED, align="right")
        place = scale(c, left, right, 18, 244, [-pad, -pad / 2, 0, pad / 2, pad])
        for i, row in enumerate(rows):
            y = (232, 204, 182, 160, 138, 101, 79, 57, 35)[i]
            lead = i == 0
            single = i > 4
            tint = RED if lead else BLUE
            if number == 1:
                text(c, 1, y - 3.35, row[0], 10.15, tint if lead else INK, lead)
            triple = row[number]
            whisker(
                c,
                y,
                place,
                triple,
                tint,
                "target" if lead else "hollow" if single else "dot",
                3.2,
            )
            text(
                c,
                values,
                y - 3.35,
                rounded(triple[0], 1, True),
                10.25,
                tint,
                True,
                "right",
            )
    line(c, 1, 218, 479, 218, RULE, 0.65)
    line(c, 1, 125, 479, 125, RULE, 0.65)
    text(c, 1, 114, "Single instruction", 9.45, MUTED, True)
    finish(c)


def block_choice(out, rows):
    """One pair of response sets read twice, with gaps beside their raw denominators."""
    c = chart(
        out / "block_choice.pdf",
        144,
        "First or last eligible block on the same replies",
    )
    text(c, 1, 128, "Block", 10.6, INK, True)
    text(c, 96, 128, "Accepted replies out of 384", 10.6, INK, True)
    text(c, 344, 128, "4.8 minus 5 (pp)", 10.6, INK, True)
    line(c, 1, 120, 479, 120)
    place = scale(c, 71, 277, 47, 115, [0, 96, 192, 288, 384])
    for (tag, na, nb, t), y in zip(rows[:2], (98, 66), strict=True):
        text(c, 1, y - 3.5, tag, 10.6, INK, True)
        line(c, place(na), y, place(nb), y, MUTED, 1.3)
        for n, x, marker, tint in ((na, nb, "dot", BLUE), (nb, na, "target", RED)):
            point(c, place(n), y, tint, marker, 3.8)
            text(
                c,
                place(n) + (-8 if n < x else 8),
                y - 3.5,
                str(n),
                10.45,
                tint,
                True,
                "right" if n < x else "left",
                clear_grid=True,
            )
        text(c, 371, y - 3.5, rounded(t[0], 2, True), 10.7, INK, True, "right")
        text(
            c,
            478,
            y - 3.5,
            "[" + rounded(t[1], 2) + ", " + rounded(t[2], 2) + "]",
            10.3,
            INK,
            False,
            "right",
        )
    line(c, 1, 25, 479, 25)
    point(c, 6, 11, BLUE, "dot", 3.5)
    text(c, 15, 7.4, "Opus 4.8", 10.2, BLUE, True)
    point(c, 89, 11, RED, "target", 3.5)
    text(c, 98, 7.4, "Opus 5", 10.2, RED, True)
    text(c, 205, 7.4, "First minus last", 10.4, INK, True)
    t = rows[2][-1]
    text(c, 371, 7.4, rounded(t[0], 2, True), 10.7, INK, True, "right")
    text(
        c,
        478,
        7.4,
        "[" + rounded(t[1], 2) + ", " + rounded(t[2], 2) + "]",
        10.3,
        INK,
        False,
        "right",
    )
    finish(c)


def reader_replay(out, rows):
    """A shared axis for all panels makes the last-block sign visible."""
    c = chart(out / "reader_replay.pdf", 207, "Opus 4.8 minus 5 by extraction rule")
    text(c, 1, 190, "Selection rule", 10.25, INK, True)
    text(c, 1, 174, "Gap in pp", 9.9, MUTED)
    axes = []
    for x, title in zip(
        (111, 239, 367), ("Initial", "Transfer", "Matched, assigned"), strict=True
    ):
        text(c, x + 45, 190, title, 9.95, INK, True, "center")
        text(
            c,
            x + 45,
            174,
            "96 problems" if title != "Transfer" else "48 problems",
            9.5,
            MUTED,
            align="center",
        )
        axes.append(scale(c, x, x + 72, 18, 159, [-30, 0, 30, 60]))
    line(c, 1, 165, 479, 165)
    for n, (name, *stats) in enumerate(rows):
        y = (145, 123, 101, 79, 49, 27)[n]
        text(c, 1, y - 3.4, name, 9.95, INK, n >= 4)
        for pos, place, t in zip((223, 351, 479), axes, stats, strict=True):
            color = BLUE if t[0] > 0 else RED
            whisker(c, y, place, t, color, "dot" if t[0] > 0 else "target", 3.1)
            text(c, pos, y - 3.4, rounded(t[0], 1, True), 10.0, color, True, "right")
    for x in (97, 229, 357):
        line(c, x, 18, x, 160, GRID, 0.45)
    line(c, 1, 64, 479, 64, RULE, 0.65)
    finish(c)


def instruction_effect(out, rows, differences):
    """Pair both version counts with the same whole-problem contrast."""
    c = chart(
        out / "instruction_effect.pdf",
        235,
        "Does requesting code first reduce sensitivity to block selection?",
    )
    c.saveState()
    c.translate(0, 68)
    text(c, 1, 151, "Token cap", 10.1, INK, True)
    text(c, 68, 151, "Request", 10.1, INK, True)
    text(c, 199, 151, "Multiple blocks", 10.1, INK, True, "center")
    text(c, 199, 136, "4.8          5", 9.8, MUTED, True, "center")
    text(c, 370, 151, "First gap minus last gap (pp)", 10.1, INK, True, "center")
    text(c, 370, 136, "Pointwise 95% intervals", 9.5, MUTED, False, "center")
    line(c, 1, 128, 479, 128)
    axis = scale(c, 276, 427, 19, 122, [-10, 0, 10, 20, 30, 40, 50])
    for j, (n, mode, ca, cb, t) in enumerate(rows):
        y = (110, 87, 55, 32)[j]
        changed = mode == "Code first"
        color = RED if changed else BLUE
        text(c, 1, y - 3.5, n, 10.25, INK)
        text(c, 68, y - 3.5, mode, 10.15, color, True)
        text(c, 185, y - 3.5, str(ca), 10.25, INK, True, "right")
        text(c, 227, y - 3.5, str(cb), 10.25, INK, True, "right")
        whisker(c, y, axis, t, color, "target" if changed else "dot")
        text(c, 479, y - 3.5, rounded(t[0], 2), 10.3, color, True, "right")
    line(c, 1, 71, 479, 71)
    c.restoreState()
    line(c, 1, 66, 479, 66, RULE)
    text(c, 1, 51, "Paired change in H from requesting code first", 10.1, INK, True)
    text(c, 478, 51, "95% interval", 10.1, INK, True, "right")
    axis2 = scale(c, 141, 302, 14, 47, [-40, -30, -20, -10, 0, 10])
    for n, t, y in zip(
        ("512 tokens", "1,536 tokens"), differences, (39, 21), strict=True
    ):
        text(c, 1, y - 3.6, n, 10.1, INK)
        whisker(c, y, axis2, t, RED, "target")
        text(c, 353, y - 3.6, rounded(t[0], 2, True), 10.05, INK, True, "right")
        text(
            c,
            478,
            y - 3.6,
            "[" + rounded(t[1], 2) + ", " + rounded(t[2], 2) + "]",
            10.05,
            INK,
            False,
            "right",
        )
    finish(c)


def scope_effect(out, rows):
    """Equal point scales for both signed gaps and their difference."""
    c = chart(
        out / "scope_effect.pdf", 226, "How wording and explicit tags affect the gaps"
    )
    text(c, 1, 210, "Instruction", 10.2, INK, True)
    axes = []
    for left, label in [
        (105, "First gap (pp)"),
        (234, "Last gap (pp)"),
        (363, "First minus last (pp)"),
    ]:
        text(c, left + 47, 210, label, 10.2, INK, True, "center")
        axes.append((left, left + 116))
    line(c, 1, 202, 479, 202)
    for offset, y0, title in [
        (0, 186, "Python or unlabeled"),
        (3, 92, "Python tag required"),
    ]:
        text(c, 1, y0, title, 9.45, INK, True)
        places = []
        for x, right in axes:
            if offset == 0:
                for t in (-40, 0, 40, 80):
                    xp = x + (t + 40) * 76 / 120
                    line(c, xp, 108, xp, 178, GRID if t else MUTED, 0.6 if t else 0.95)
                line(c, x, 108, x + 76, 108, RULE)
                places.append(lambda v, l=x: l + (v + 40) * 76 / 120)
            else:
                places.append(scale(c, x, x + 76, 17, 84, [-40, 0, 40, 80]))
        for i, (label, *metrics) in enumerate(rows[offset : offset + 3]):
            y = y0 - 19 - 22 * i
            text(c, 1 if not i else 10, y - 3.4, label, 10.1, INK, i == 0)
            for t, place, (_, right) in zip(metrics, places, axes, strict=True):
                shade = BLUE if t[0] > 0 else RED
                shape = "target" if t[0] < 0 else "dot"
                whisker(c, y, place, t, shade, shape, 2.9)
                text(
                    c,
                    right,
                    y - 3.4,
                    rounded(t[0], 1, True),
                    10.05,
                    shade,
                    True,
                    "right",
                )
    finish(c)
