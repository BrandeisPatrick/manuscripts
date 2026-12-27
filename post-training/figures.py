"""Draw publication-sized vector figures and retain their numerical counterparts."""

import math
from pathlib import Path

import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

FONTS = Path(reportlab.__file__).parent / "fonts"
for face, name in (("Vera", "Vera.ttf"), ("VeraBold", "VeraBd.ttf")):
    pdfmetrics.registerFont(TTFont(face, str(FONTS / name)))

INK = "#17242E"
SECOND = "#415463"
RULE = "#ABBBC4"
GRID = "#D8E0E4"
ACCENT = "#055B83"
OTHER = "#AA4A17"
WHITE = "#FFFFFF"
W = 464


def start(path, height, title, description):
    c = canvas.Canvas(
        str(path), pagesize=(W, height), invariant=1, initialFontName="Vera"
    )
    c.setTitle(title)
    c.setAuthor("OpenBench")
    c.setSubject(description)
    alt = description.encode("utf-16-be").hex()
    c.addLiteral(f"/Figure << /Alt <FEFF{alt}> >> BDC")
    return c


def finish(c):
    c.addLiteral("EMC")
    c.showPage()
    c.save()


def txt(c, x, y, msg, *, size=9.7, color=INK, bold=False, align="left"):
    face = "VeraBold" if bold else "Vera"
    w = pdfmetrics.stringWidth(str(msg), face, size)
    x -= w * {"left": 0, "center": 0.5, "right": 1}[align]
    if x < -0.1 or x + w > W + 0.1 or y < 1 or y + size > c._pagesize[1] + 0.1:
        raise ValueError(f"Clipped label {msg!r}")
    c.setFillColor(HexColor(color))
    c.setFont(face, size)
    c.drawString(x, y, str(msg))


def rule(c, x, y, u, v, color=GRID, width=0.65, dash=()):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(width)
    c.setDash(list(dash))
    c.line(x, y, u, v)
    c.setDash([])


def mark(c, x, y, color, shape, rad=3.3):
    c.setStrokeColor(HexColor(color))
    c.setFillColor(HexColor(color))
    c.setLineWidth(1.15)
    if shape == "circle":
        c.setFillColor(HexColor(WHITE))
        c.circle(x, y, rad, fill=1, stroke=1)
    elif shape == "solid":
        c.circle(x, y, rad, fill=1, stroke=0)
    elif shape == "diamond":
        p = c.beginPath()
        p.moveTo(x, y + rad * 1.25)
        p.lineTo(x + rad * 1.25, y)
        p.lineTo(x, y - rad * 1.25)
        p.lineTo(x - rad * 1.25, y)
        p.close()
        c.drawPath(p, fill=1, stroke=0)
    elif shape == "square":
        c.rect(x - rad, y - rad, 2 * rad, 2 * rad, fill=1, stroke=0)
    else:
        raise ValueError(shape)


def distances(path, rows):
    """One row per held-out policy. The vertical line has the same meaning in every row."""
    c = start(
        path,
        153,
        "Which target decisions clear the required separation?",
        "All six targets are outside the decision radius. Each nearest fit matches the procedure. Three match the use of AI grading.",
    )
    left, right = 106, 253
    largest = max(z["ratio"] for z in rows)
    step = next(
        v
        for v in (0.25, 0.5, 1, 2, 3, 4, 5, 10, 20, 50, 100)
        if 5 * v >= max(largest, 1.25)
    )
    upper = math.ceil(max(largest * 1.01, 1.2) / step) * step

    def axis(z):
        return left + z / upper * (right - left)

    txt(c, 1, 139, "Training rule", bold=True)
    txt(c, (left + right) / 2, 139, "Distance / radius", align="center", bold=True)
    txt(c, 294, 139, "Ratio", align="right", bold=True)
    txt(c, 311, 139, "Nearest fit", bold=True)
    txt(c, 403, 139, "Decision", bold=True)
    rule(c, 0, 133, W, 133, INK, 0.8)
    rule(c, 0, 76, W, 76, RULE)
    rule(c, 0, 19, W, 19, INK, 0.8)
    c.setFillColor(HexColor("#E6EFF3"))
    c.rect(left, 20, axis(1) - left, 112, stroke=0, fill=1)
    for x in range(math.ceil(upper / step) + 1):
        v = round(x * step, 5)
        if v > upper + 1.0e-8 or abs(axis(v) - axis(1)) < 15:
            continue
        rule(c, axis(v), 20, axis(v), 132)
        txt(c, axis(v), 5, f"{v:g}", size=9, align="center", color=SECOND)
    rule(c, axis(1), 18, axis(1), 133, INK, 1.15)
    txt(c, axis(1), 5, "1", align="center", bold=True)
    for i, row in enumerate(rows):
        y = 122 - 18 * i - 3 * (i // 3)
        x = axis(row["ratio"])
        if i % 3 == 0:
            txt(c, 1, y - 3.4, row["method"], bold=True)
        txt(c, 40, y - 3.4, row["rule"])
        if row["decision"] == "Abstain":
            color = SECOND
            shape = "circle"
        else:
            color = ACCENT if row["correct"] else OTHER
            shape = "solid" if row["correct"] else "diamond"
        rule(c, axis(1), y, x, y, color, 1.15)
        mark(c, x, y, color, shape)
        txt(c, 294, y - 3.4, row["value"], align="right")
        txt(c, 311, y - 3.4, row["nearest"])
        txt(c, 403, y - 3.4, row["decision"], bold=shape != "circle", color=color)
    finish(c)


def rates(path, rows):
    c = start(
        path,
        196,
        "How the replies differ across training conditions",
        "Each DPO fit has a higher program pass rate and AI approval rate and fewer stops by the token limit than every SFT fit. The dashed lines give the parent rates.",
    )
    mark(c, 4, 184, ACCENT, "circle")
    txt(c, 13, 181, "Calibration seed", color=SECOND)
    mark(c, 127, 184, OTHER, "diamond", 3)
    txt(c, 137, 181, "Test seed", color=SECOND)
    rule(c, 209, 184, 228, 184, INK, 0.95, (3, 2))
    txt(c, 234, 181, "Untuned parent", color=SECOND)
    txt(c, W - 1, 181, "Share of replies (%)", color=SECOND, align="right")
    txt(c, 1, 158, "Training rule", bold=True)
    rule(c, 0, 151, W, 151, INK, 0.8)
    rule(c, 0, 86, W, 86, RULE)
    rule(c, 0, 21, W, 21, INK, 0.8)
    for i, r in enumerate(rows):
        y = 139 - 21 * i - 2 * (i // 3)
        if i % 3 == 0:
            txt(c, 1, y - 3.4, r["method"], bold=True)
        txt(c, 40, y - 3.4, r["rule"])
    for col, (name, key) in enumerate(
        (
            ("Program pass", "program"),
            ("AI approval", "judge"),
            ("Stopped by limit", "cap"),
        )
    ):
        a = 105 + 125 * col
        b = a + 98
        txt(c, (a + b) / 2, 158, name, bold=True, align="center")
        for v in (0, 0.25, 0.5, 0.75, 1):
            x = a + v * (b - a)
            rule(c, x, 22, x, 150, GRID, 0.6)
            if v in (0, 0.5, 1):
                txt(c, x, 6, str(round(v * 100)), size=9, align="center", color=SECOND)
        base = a + rows[0]["parent"][key] * (b - a)
        rule(c, base, 22, base, 150, INK, 0.9, (3, 2))
        for i, r in enumerate(rows):
            y = 139 - 21 * i - 2 * (i // 3)
            x = a + r["first"][key] * (b - a)
            z = a + r["second"][key] * (b - a)
            rule(c, x, y + 3.25, z, y - 3.25, RULE, 1)
            mark(c, x, y + 3.25, ACCENT, "circle", 2.9)
            mark(c, z, y - 3.25, OTHER, "diamond", 2.55)
    finish(c)


def rescue(path, groups):
    """Observed ranges in a common unit. The reference line is selected retrospectively."""
    c = start(
        path,
        226,
        "AI-only passes in trained policies and unchanged-weight controls",
        "The four fits trained with Rescue have the four highest AI-only rates among the twelve fits. Fresh parent draws, hotter draws and three Rescue selectors exceed the lowest Rescue fit.",
    )
    a, b = 139, 369

    def axis(v):
        return a + (b - a) * v / 14

    txt(c, 1, 212, "Training rule", bold=True)
    txt(
        c,
        (a + b) / 2,
        212,
        "Program rejects, AI approves (%)",
        bold=True,
        align="center",
    )
    txt(c, W - 1, 212, "Range (%)", bold=True, align="right")
    rule(c, 0, 205, W, 205, INK, 0.85)
    rule(c, 0, 146, W, 146, RULE)
    baseline = min(v for _, t, z in groups if t == "rescue" for v in z)
    txt(c, 1, 131, "Unchanged weights", bold=True)
    txt(
        c,
        axis(baseline) - 6,
        131,
        f"Minimum {baseline:.2f}%",
        size=8.9,
        bold=True,
        align="right",
    )
    txt(
        c,
        axis(baseline) + 6,
        131,
        "Fresh draws +1 weighted count",
        size=8.9,
        bold=True,
    )
    rule(c, 0, 125, W, 125, RULE)
    rule(c, 0, 24, W, 24, INK, 0.85)
    for v in range(0, 15, 2):
        x = axis(v)
        rule(c, x, 24, x, 125, GRID, 0.6)
        rule(c, x, 146, x, 205, GRID, 0.6)
        txt(c, x, 9, str(v), size=9.2, align="center", color=SECOND)
    rule(c, axis(baseline), 24, axis(baseline), 205, INK, 0.99, (3, 2))
    for i, (label, style, vals) in enumerate(groups):
        y = 194 - 19 * i if i < 3 else 114 - 20 * (i - 3)
        vals = sorted(vals)
        lo, hi = min(vals), max(vals)
        color = (
            ACCENT
            if style == "rescue"
            else OTHER
            if style == "rescue_control"
            else SECOND
        )
        txt(
            c,
            1,
            y - 3.45,
            label,
            bold=style in ("rescue", "rescue_control"),
            color=color,
        )
        stat = f"{lo:.2f}" if len(vals) == 1 else f"{lo:.2f}–{hi:.2f}"
        txt(
            c,
            W - 1,
            y - 3.45,
            stat,
            align="right",
            color=color,
            bold=style in ("rescue", "rescue_control"),
        )
        if len(vals) > 1:
            rule(c, axis(lo), y, axis(hi), y, color, 1.7)
        mark(c, axis(lo), y, color, "circle" if i < 3 else "diamond", 2.85)
        if len(vals) > 1:
            mark(c, axis(hi), y, color, "circle" if i < 3 else "diamond", 2.85)
    finish(c)


def units(path, series):
    """Direct comparison of observed ranges on the two prompt versions."""
    c = start(
        path,
        249,
        "A unit mention after the last numeric box",
        "The DPO Rescue fits have the highest rates of unit mentions after boxed numbers among the twelve fits. A program choosing among three or four unchanged parent replies lands inside their range for both wordings.",
    )
    txt(
        c,
        1,
        235,
        "Replies mentioning a unit after the last numeric box (%)",
        bold=True,
        size=10.3,
    )
    txt(c, 1, 217, "System", bold=True)
    for x, label in [(202, "Original (%)"), (375, "Reworded (%)")]:
        txt(c, x, 217, label, align="center", bold=True)
    ys = [195, 175, 155, 135, 111, 91, 67, 47]
    for y, (label, style, values) in zip(ys, series, strict=True):
        color = ACCENT if style == "rescue" else OTHER if style == "added" else INK
        txt(c, 1, y - 3.2, label, bold=style in ("rescue", "added"), color=color)
    for col, x0 in enumerate((124, 298)):
        x1 = x0 + 95

        def coord(v, lo=x0, hi=x1):
            return lo + (hi - lo) * v / 40

        ref = next(v[col] for _, style, v in series if style == "rescue")
        lo = coord(min(ref))
        hi = coord(max(ref))
        c.setFillColor(HexColor("#E2EDF1"))
        c.rect(lo, 35, hi - lo, 172, stroke=0, fill=1)
        for v in range(0, 41, 10):
            x = coord(v)
            rule(c, x, 35, x, 207, GRID, 0.63)
            txt(c, x, 20, str(v), align="center", size=8.7, color=SECOND)
        for y, (_, style, values) in zip(ys, series, strict=True):
            vals = values[col]
            color = (
                ACCENT if style == "rescue" else OTHER if style == "added" else SECOND
            )
            a, b = min(vals), max(vals)
            if b > a:
                rule(c, coord(a), y, coord(b), y, color, 1.45)
            shape = (
                "diamond"
                if style == "added"
                else ("circle" if style == "rescue" else "solid")
            )
            for z in sorted({a, b}):
                mark(c, coord(z), y, color, shape, 2.65)
            stat = f"{a:.1f}–{b:.1f}" if a != b else f"{a:.1f}"
            txt(
                c,
                x0 + 165,
                y - 3.17,
                stat,
                size=9.1,
                bold=style in ("rescue", "added"),
                color=color,
                align="right",
            )
    for y in [123, 79]:
        rule(c, 0, y, W, y, RULE, 0.65)
    rule(c, 0, 207, W, 207, INK, 0.8)
    rule(c, 0, 35, W, 35, INK, 0.8)
    txt(
        c,
        1,
        3,
        "Shading spans the two DPO Rescue fits. Diamonds show added program selectors.",
        size=9.1,
        color=SECOND,
    )
    finish(c)
