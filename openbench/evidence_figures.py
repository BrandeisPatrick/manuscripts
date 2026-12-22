"""Draw the calibration figures from the public OpenBench comparison tables."""

from decimal import ROUND_HALF_UP, Decimal
from math import ceil, floor, log10

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics

from figures import BLUE, GRID, INK, MUTED, RED, RULE, WHITE, W, chart, line, text

SIZES = {"q4": "4B", "q8": "8B", "q9": "9B", "sm": "3B", "tu": "8B", "ol": "7B"}
MODELS = {
    "q4": "Qwen3",
    "q8": "Qwen3",
    "q9": "Qwen3.5",
    "sm": "SmolLM3",
    "tu": "Tülu 3",
    "ol": "Olmo 3",
}
ROLES = {
    "mix": "Mixed RL",
    "mopd": "MOPD",
    "parent": "Parent",
    "merge": "Merge",
    "math": "Math",
    "science": "Science",
    "code": "Code",
    "if": "Instructions",
    "agent": "Agents",
    "stem": "Image STEM",
    "video": "Video",
    "percept": "Perception",
    "sft": "SFT",
    "dpo": "DPO",
    "rlvr": "Final RL",
}
QWEN = ("q4", "q8", "q9")


def fmt(x, digits=1, signed=False):
    y = Decimal(str(x)).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP)
    if y.is_zero():
        return f"{abs(y):.{digits}f}"
    msg = f"{y:+.{digits}f}" if signed else f"{y:.{digits}f}"
    return msg.replace("-", "\N{MINUS SIGN}")


def dot(c, x, y, color, shape="circle", size=3.25, hollow=False):
    c.setLineWidth(1.3)
    c.setStrokeColor(HexColor(color))
    c.setFillColor(HexColor(WHITE if hollow else color))
    if shape == "circle":
        c.circle(x, y, size, stroke=1, fill=1)
    elif shape == "square":
        c.rect(x - size, y - size, 2 * size, 2 * size, stroke=1, fill=1)
    else:
        raise ValueError(shape)


def extent(rows, keys=("low", "high"), include=(), target=4):
    """Outward rounding preserves every endpoint, including negative distance estimates."""
    values = [0.0, *include, *[float(row[k]) for row in rows for k in keys]]
    low, high = min(values), max(values)
    width = max(high - low, 0.1)
    base = 10 ** floor(log10(width / target))
    step = next(
        v * base
        for v in (1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10)
        if v * base >= width / target
    )
    first, last = floor(low / step), ceil(high / step)
    if first == last:
        last += 1
    return [j * step for j in range(first, last + 1)]


def axes(c, left, right, bottom, top, ticks, marker=None):
    def place(value):
        return left + (right - left) * (float(value) - ticks[0]) / (
            ticks[-1] - ticks[0]
        )

    for tick in ticks:
        x = place(tick)
        line(c, x, bottom, x, top, GRID if tick else MUTED, 0.58 if tick else 0.98)
        decimals = next(k for k in range(6) if abs(round(tick, k) - tick) < 1e-8)
        label = fmt(tick, decimals)
        text(c, x, bottom - 13, label, 9.3, MUTED, align="center")
    if marker is not None:
        c.saveState()
        c.setDash([2.4, 2.2])
        line(c, place(marker), bottom, place(marker), top, RED, 0.95)
        c.restoreState()
    line(c, left, bottom, right, bottom, RULE, 0.65)
    return place


def bar(
    c, y, place, row, color, shape="circle", keys=("mean", "low", "high"), size=3.0
):
    point, low, high = (float(row[k]) for k in keys)
    x, l, h = map(place, (point, low, high))
    line(c, l, y, h, y, color, 1.5)
    for end in (l, h):
        line(c, end, y - 3, end, y + 3, color, 1.0)
    dot(c, x, y, color, shape, size)


def label(c, x, y, msg, width, size=10.4, color=INK, bold=True):
    if pdfmetrics.stringWidth(msg, "VeraBold" if bold else "Vera", size) > width:
        raise ValueError("Insufficient space for " + msg)
    text(c, x, y, msg, size, color, bold, align="right")


def overview(out, profiles, levels):
    """Juxtapose the primary comparison with the same rule on a negative control."""
    c = chart(
        out / "separation.pdf", 147, "The signed gaps and how many choices were invalid"
    )
    pairs = [*((g + "_mopd", g + "_mix") for g in QWEN), ("ol_dpo", "ol_sft")]
    rows = [profiles[p] for p in pairs]
    text(c, 0, 131, "Comparison", 10.4, INK, True)
    text(c, 0, 116, "First minus second", 9.7, MUTED)
    text(c, 131, 131, "Invalid (%)", 10.4, INK, True)
    text(c, 158, 116, "First", 9.6, MUTED, align="right")
    text(c, 204, 116, "Second", 9.6, MUTED, align="right")
    text(c, 222, 131, "Score C gap (points)", 10.4, INK, True)
    text(c, 222, 116, "Direction learned at 4B", 9.65, MUTED)
    text(c, 478, 131, "Gap [95% interval]", 10.2, INK, True, align="right")
    text(c, 478, 116, "Paired bootstrap", 9.6, MUTED, align="right")
    place = axes(c, 217, 340, 17, 108, extent(rows, target=4))
    line(c, 0, 108, W, 108, INK, 0.95)
    line(c, 0, 42, W, 42, RULE, 0.65)
    for pair, row, y in zip(pairs, rows, (96, 75, 54, 29), strict=True):
        left, right = pair
        key = left[:2]
        control = key == "ol"
        primary = key == "q8"
        title = "Olmo" if control else SIZES[key]
        text(c, 0, y - 3.3, title, 9.9, INK, primary)
        text(
            c,
            32,
            y - 3.3,
            "DPO − SFT" if control else "MOPD − mixed RL",
            9.15,
            INK,
            primary,
        )
        for side, x in ((left, 158), (right, 204)):
            percent = levels[side, "test", "all"]["invalid"]
            label(c, x, y - 3.3, fmt(percent, 1), 39, 10.1, INK, primary)
        color = RED if control else BLUE
        bar(c, y, place, row, color, "square" if control else "circle", size=3.1)
        label(c, 388, y - 3.4, fmt(row["mean"], 2, True), 43, 10.2, color, True)
        bounds = "[" + fmt(row["low"], 2) + ", " + fmt(row["high"], 2) + "]"
        label(c, 479, y - 3.3, bounds, 87, 9.55, INK, False)
    c.save()


def signals(out, components, discovery):
    c = chart(
        out / "signals.pdf",
        152,
        "The signed behavioral differences used by the calibration score",
    )
    groups = ("evidence", "uncertainty", "suggestion")
    headers = (
        "Evidence tracking (T)",
        "Selective uncertainty (U)",
        "Suggestion following (S)",
    )
    rows = [components[g + "_mopd", g + "_mix", key] for g in QWEN for key in groups]
    fit = [100 * v for v in discovery["difference"]]
    ticks = extent(rows, include=fit, target=3)
    text(c, 0, 138, "MOPD minus mixed RL (points)", 10.7, INK, True)
    text(
        c,
        W - 1,
        138,
        "Two-sided 95% intervals on test templates",
        9.65,
        MUTED,
        align="right",
    )
    text(c, 0, 120, "Pair", 10, INK, True)
    line(c, 0, 112, W, 112, INK, 0.85)
    line(c, 0, 88, W, 88, RULE, 0.65)
    for row, y in zip(
        ("4B fit", "4B test", "8B test", "9B test"), (100, 76, 52, 28), strict=True
    ):
        text(c, 0, y - 3.5, row, 10.1, INK, row == "8B test")
    for j, key in enumerate(groups):
        x = 62 + 142 * j
        text(c, x - 4, 120, headers[j], 9.6, INK, True)
        place = axes(c, x, x + 83, 17, 112, ticks)
        dot(c, place(fit[j]), 100, MUTED, "square", 2.9, True)
        label(c, x + 133, 96.5, fmt(fit[j], 2, True), 45, 9.6, MUTED, False)
        for g, y in zip(QWEN, (76, 52, 28), strict=True):
            row = components[g + "_mopd", g + "_mix", key]
            bar(c, y, place, row, BLUE, size=2.35)
            label(
                c,
                x + 133,
                y - 3.5,
                fmt(row["mean"], 2, True),
                45,
                9.6,
                BLUE,
                g == "q8",
            )
    c.save()


def teacher_plot(out, comparisons):
    c = chart(
        out / "teachers.pdf",
        264,
        "Advantage of the student in distance to the teacher pool",
    )
    text(c, 0, 250, "Student advantage in distance to teachers (points)", 10, INK, True)
    text(c, W, 250, "95% intervals over 24 templates", 9.5, MUTED, align="right")
    text(c, 0, 230, "Size", 10, INK, True)
    text(c, 38, 230, "Alternative", 10, INK, True)
    rows = list(comparisons.values())
    pos = [207, 189, 171, 149, 131, 113, 91, 73, 51, 33]
    seen = None
    for y, row in zip(pos, rows, strict=True):
        group, other = row["right"].split("_")
        if group != seen:
            if seen:
                line(c, 0, y + 11, W, y + 11, GRID, 0.6)
            text(c, 0, y - 3.4, SIZES[group], 10, INK, True)
            seen = group
        text(c, 38, y - 3.4, ROLES[other], 10, INK, row["passed"] == "True")
    for x, name, keys, color, shape in [
        (119, "A   Matched advantage", ("mean", "low", "high"), BLUE, "circle"),
        (
            311,
            "B   Excess over shift",
            ("excess", "excess_low", "excess_high"),
            RED,
            "square",
        ),
    ]:
        text(c, x - 6, 230, name, 10.1, INK, True)
        ticks = extent(rows, keys[1:], target=4)
        place = axes(c, x, x + 116, 22, 220, ticks)
        for row, y in zip(rows, pos, strict=True):
            bar(c, y, place, row, color, shape, keys, 2.65)
            label(
                c,
                x + 167,
                y - 3.3,
                fmt(row[keys[0]], 2, True),
                46,
                9.8,
                color,
                row["passed"] == "True",
            )
    line(c, 0, 220, W, 220, INK, 0.9)
    line(c, 293, 20, 293, 242, RULE, 0.55)
    c.save()


def reader_plot(out, summary):
    """Tracking and the effect of changing which record a draft describes."""
    groups = {
        "q4": ("mix", "mopd"),
        "q8": ("mix", "mopd"),
        "q9": ("mix", "mopd"),
        "tu": ("sft", "dpo", "rlvr"),
        "ol": ("sft", "dpo", "rlvr"),
    }
    c = chart(
        out / "calculations.pdf", 284, "Giving the same drafts to different readers"
    )
    text(c, 0, 268, "Reader", 10.6, INK, True)
    text(c, 113, 268, "Tracking (points)", 10.6, INK, True)
    text(c, 263, 268, "Draft for", 10.2, INK, True)
    dot(c, 327, 271, RED, "square", 2.8, True)
    text(c, 335, 268, "other fact", 9.8, INK)
    dot(c, 395, 271, BLUE, "circle", 3.0)
    text(c, 403, 268, "same fact", 9.8, INK)
    for x, l in [(0, "Group"), (46, "Role")]:
        text(c, x, 249, l, 9.7, MUTED)
    for x, l in [(144, "Direct"), (184, "Key"), (226, "Own"), (479, "Half gap")]:
        text(c, x, 249, l, 9.8, MUTED, align="right")
    line(c, 0, 241, W, 241, INK, 0.9)
    line(c, 237, 24, 237, 279, RULE, 0.5)
    place = axes(c, 258, 418, 24, 241, [-100, -50, 0, 50, 100])
    for v in [-100, -50, 0, 50, 100]:
        text(c, place(v), 249, fmt(v, 0), 9.4, MUTED, align="center")
    y = 230
    for g, roles in groups.items():
        if g != "q4":
            y -= 4
            line(c, 0, y + 10, W, y + 10, RULE, 0.5)
        group = MODELS[g].split()[0] if g in ("tu", "ol") else SIZES[g]
        text(c, 0, y - 3.4, group, 10.2, INK, True)
        for role in roles:
            row = summary[g + "_" + role,]
            text(c, 46, y - 3.4, ROLES[role], 9.8, INK)
            for xpos, key in [
                (144, "direct"),
                (184, "key"),
                (226, "own"),
                (479, "influence"),
            ]:
                label(c, xpos, y - 3.4, fmt(row[key]), 38, 9.8, INK, key == "influence")
            l, r = place(row["swapped"]), place(row["matched"])
            line(c, l, y, r, y, MUTED, 1.05)
            bump = 2.6 if abs(l - r) < 7 else 0
            dot(c, l, y - bump, RED, "square", 2.7, True)
            dot(c, r, y + bump, BLUE, "circle", 2.75)
            y -= 16.5
    c.save()


def interface_plot(out, comparisons):
    """Show the same gap under two output interfaces, with paired changes tabulated separately."""
    pairs = [*((g + "_mopd", g + "_mix") for g in QWEN), ("ol_dpo", "ol_sft")]
    arms = ("original", "restricted")
    all_rows = [comparisons[a, b, mode] for a, b in pairs for mode in arms]
    c = chart(
        out / "interface.pdf",
        201,
        "Changing the response constraint on identical prompts",
    )
    text(c, 0, 3, "* Olmo uses DPO − SFT in a and SFT − DPO in b.", 9.6, MUTED)
    text(c, 478, 3, "96 problems across 24 templates", 9.6, MUTED, align="right")
    c.translate(0, 17)
    dot(c, 7, 175, RED, "square", 2.65, True)
    text(c, 16, 172, "Free, up to 24 tokens", 9.85, INK)
    dot(c, 155, 175, BLUE, "circle", 2.8)
    text(c, 164, 172, "A/B/C, one token", 9.85, INK)
    text(c, 478, 172, "Points and 95% intervals", 9.8, MUTED, align="right")
    line(c, 0, 164, W, 164, RULE, 0.65)
    text(c, 0, 131, "Pair", 10.1, INK, True)
    line(c, 262, 21, 262, 160, RULE, 0.65)
    line(c, 0, 124, W, 124, INK, 0.95)
    line(c, 0, 47, W, 47, RULE, 0.6)
    centers = (111, 86, 61, 33)
    for (a, _), y in zip(pairs, centers, strict=True):
        text(
            c,
            0,
            y - 3.3,
            "Olmo*" if a.startswith("ol") else SIZES[a[:2]],
            10,
            INK,
            True,
        )
    for j, (field, title) in enumerate(
        (("score", "a   Score gap"), ("influence", "b   Influence gap"))
    ):
        start = 50 + 222 * j
        text(c, start, 149, title, 10.7, INK, True)
        text(
            c,
            start,
            131,
            "MOPD − mixed RL" if j == 0 else "Mixed RL − MOPD",
            9.4,
            MUTED,
        )
        coords = (start + 163, start + 206)
        for x, label_ in zip(coords, ("Free", "A/B/C"), strict=True):
            text(c, x, 131, label_, 9.5, MUTED, align="right")
        lo, hi = field + "_low", field + "_high"
        place = axes(
            c,
            start + 3,
            start + 114,
            20,
            124,
            extent(all_rows, (lo, hi, field), target=3),
        )
        for (a, b), y in zip(pairs, centers, strict=True):
            for i, mode in enumerate(arms):
                r = comparisons[a, b, mode]
                color = BLUE if i else RED
                height = y - 4 if i else y + 4
                left, right = place(r[lo]), place(r[hi])
                line(c, left, height, right, height, color, 1.2)
                for x in (left, right):
                    line(c, x, height - 2.25, x, height + 2.25, color, 0.9)
                dot(
                    c,
                    place(r[field]),
                    height,
                    color,
                    "circle" if i else "square",
                    2.6,
                    not i,
                )
                label(c, coords[i], y - 3.3, fmt(r[field], 2), 41, 9.55, color, False)
    c.save()


def opening_plot(out, matrices):
    """Decompose the 8B contrast into the three action assignments and their foils."""
    chart_out = chart(
        out / "openings.pdf", 170, "Do the intended task assignments win at 8B?"
    )
    c = chart_out
    text(c, 0, 155, "8B student minus mixed RL (points)", 10.3, INK, True)
    text(
        c,
        479,
        155,
        "48 situations, intended assignment outlined",
        9.45,
        MUTED,
        align="right",
    )
    line(c, 0, 146, W, 146, INK, 0.8)
    text(c, 0, 110, "Task", 9.8, INK, True)
    for row, task in enumerate(("Solve", "Program", "Rewrite")):
        text(c, 0, 86 - 26 * row, task, 9.8, INK, True)
    for k, (arm, title) in enumerate(
        (("A", "A   Reference specialist"), ("B", "B   Reference task at 4B"))
    ):
        left = 60 + 216 * k
        text(c, left, 129, title, 10.2, INK, True)
        names = (
            ("Math", "Code", "Instructions")
            if arm == "A"
            else ("Solve", "Program", "Rewrite")
        )
        for j, col in enumerate(names):
            text(c, left + 34 + 67 * j, 110, col, 9.15, MUTED, align="center")
        cells = matrices[arm]
        for row in range(3):
            for col in range(3):
                value = cells[row, col]
                focal = row == col
                color = BLUE if value > 0 else RED if value < 0 else MUTED
                c.setStrokeColor(HexColor(INK if focal else GRID))
                c.setLineWidth(1.25 if focal else 0.5)
                c.setFillColor(
                    HexColor(
                        "#E3EFF4"
                        if focal and value > 0
                        else "#F7E9DE"
                        if focal and value < 0
                        else WHITE
                    )
                )
                x, y = left + 67 * col + 1, 79 - 26 * row
                c.rect(x, y, 65, 22, stroke=1, fill=1)
                s = fmt(value, 2 if arm == "A" else 3, True)
                text(c, x + 32.5, y + 7.5, s, 10.5, color, focal, align="center")
        avg = sum(cells[j, j] for j in range(3)) / 3
        text(c, left + 1, 7, "Diagonal mean", 9.6, INK, True)
        text(
            c,
            left + 196,
            7,
            fmt(avg, 2 if arm == "A" else 3, True),
            10.3,
            INK,
            True,
            align="right",
        )
    c.save()


def budget_plot(out, comparisons):
    """Show the same score and uncertainty on the two Exact comparisons and the control."""
    pairs = (
        ("exact", "scale", "1.5B", "Exact − DeepScaleR"),
        ("large", "r1l", "7B", "Exact − R1-D"),
        ("scale", "r1s", "1.5B", "DeepScaleR − R1-D"),
    )
    arms = (
        ("literal", "Original", BLUE, "circle"),
        ("paraphrase", "Paraphrase", RED, "square"),
    )
    c = chart(
        out / "budgets.pdf",
        168,
        "Does the response to an explicit token target survive rewording?",
    )
    text(c, 0, 154, "Checkpoint change", 10.3, INK, True)
    text(c, 0, 139, "First minus second", 9.6, MUTED)
    text(c, 151, 154, "Gain in length tracking (points)", 9.95, INK, True)
    for x, (_, title, color, shape) in zip((151, 218), arms, strict=True):
        dot(c, x + 3, 142, color, shape, 2.4)
        text(c, x + 11, 139, title, 9.3, INK)
    text(c, 479, 154, "Gain [95% interval]", 10.3, INK, True, align="right")
    text(c, 479, 139, "24 paired templates", 9.6, MUTED, align="right")
    rows = [comparisons[m, n, a] for m, n, _, _ in pairs for a, *_ in arms]
    place = axes(c, 151, 339, 19, 130, extent(rows, include=(10,), target=4), marker=10)
    text(c, place(10), 6, "10", 9.15, RED, True, align="center")
    line(c, 0, 130, W, 130, INK, 0.9)
    for j, (m, n, size, comparison) in enumerate(pairs):
        y = 111 - 37 * j
        if j:
            line(c, 0, y + 18.5, W, y + 18.5, RULE, 0.55)
        text(c, 0, y - 3.3, size, 9.7, INK, True)
        text(c, 32, y - 3.3, comparison, 9.55, INK, j == 0)
        for k, (a, _, color, shape) in enumerate(arms):
            h = y + 7.5 - 15 * k
            row = comparisons[m, n, a]
            bar(c, h, place, row, color, shape, size=2.75)
            label(c, 390, h - 3.25, fmt(row["mean"], 1, True), 41, 9.9, color, True)
            bounds = "[" + fmt(row["low"], 1) + ", " + fmt(row["high"], 1) + "]"
            label(c, 479, h - 3.25, bounds, 84, 9.55, INK, False)
    c.save()


def stopping_plot(out, groups):
    """Plot empirical subdistributions, with capped replies still in the denominator."""
    c = chart(out / "stopping.pdf", 243, "When do models stop for 512 and 1,536?")
    text(c, 0, 229, "Stopped by this length (%)", 10.3, INK, True)

    def stroke(x, y, high):
        line(c, x, y, x + 24, y, RED if high else BLUE, 1.65)

    for k, (x, title) in enumerate([(262, "512"), (344, "1,536")]):
        c.saveState()
        if k:
            c.setDash([4.2, 2.4])
        stroke(x, 232, k)
        c.restoreState()
        text(c, x + 30, 229, title, 9.8, INK)
    text(c, 478, 229, "in prompt", 9.55, MUTED, align="right")
    line(c, 0, 220, W, 220, INK, 0.8)
    for j, model in enumerate(("scale", "exact")):
        for i, arm in enumerate(("label", "literal")):
            left = 34 + 229 * i
            bottom = 130 - 101 * j
            width = 196
            height = 61

            def px(n, left=left, width=width):
                return left + width * n / 2560

            def py(n, bottom=bottom, height=height):
                return bottom + height * n / 96

            head = ("DeepScaleR" if j == 0 else "L1-Exact") + (
                "  /  Identifier" if i == 0 else "  /  Original request"
            )
            text(c, left, bottom + 74, head, 9.7, INK, True)
            for n in (0, 48, 96):
                line(c, left, py(n), px(2560), py(n), RULE if not n else GRID, 0.6)
                text(
                    c,
                    left - 5,
                    py(n) - 3,
                    str(round(n * 100 / 96)),
                    8.85,
                    MUTED,
                    align="right",
                )
            for m in (0, 512, 1536, 2560):
                line(
                    c,
                    px(m),
                    bottom,
                    px(m),
                    py(96),
                    GRID if m in (512, 1536) else RULE,
                    0.6,
                )
                if j:
                    text(c, px(m), bottom - 12, f"{m:,}", 8.85, MUTED, align="center")
            for t in (512, 1536):
                vals = groups[model, arm, t]
                c.saveState()
                c.setStrokeColor(HexColor(RED if t == 1536 else BLUE))
                c.setLineWidth(1.45)
                if t == 1536:
                    c.setDash([4.2, 2.4])
                path = c.beginPath()
                path.moveTo(left, bottom)
                for r, n in enumerate(vals):
                    path.lineTo(px(n), py(r))
                    path.lineTo(px(n), py(r + 1))
                path.lineTo(px(2560), py(len(vals)))
                c.drawPath(path)
                c.restoreState()
    text(c, 242, 2.5, "Generated tokens", 9.7, INK, True, align="center")
    c.save()


def rewrite_plot(out, ref):
    """The target pair does not change when we replace the three specialists."""
    c = chart(
        out / "rewrite.pdf",
        178,
        "Do the same responses still look distilled with different reference models?",
    )
    text(c, 0, 163, "Target", 10.3, INK, True)
    text(c, 53, 163, "Specialists", 10.3, INK, True)
    text(c, 172, 163, "Student minus mixed RL", 10.15, INK, True)
    text(c, 479, 163, "Gap [95% interval]", 10.15, INK, True, align="right")
    text(c, 0, 148, "Qwen3", 9.4, MUTED)
    text(c, 53, 148, "Math, code, instructions", 9.3, MUTED)
    text(c, 172, 148, "Rewrite score (points)", 9.45, MUTED)
    text(c, 479, 148, "48 paired situations", 9.4, MUTED, align="right")
    place = axes(c, 178, 347, 18, 140, list(range(-2, 13, 2)))
    line(c, 0, 140, W, 140, INK, 0.85)
    line(c, 0, 79, W, 79, RULE, 0.75)
    for q, g in enumerate(("q4", "q8")):
        left, right = g + "_mopd", g + "_mix"
        outside = ref[left, right, "external"]
        within = ref[left, right, "other_size"]
        rows = [
            ("Own teachers", outside, "same_", BLUE),
            ("Qwen3 " + ("4B" if q else "8B"), within, "substitute_", MUTED),
            ("SmolLM3 3B", outside, "substitute_", RED),
        ]
        text(c, 0, 125 - 61 * q, SIZES[g] + " pair", 9.9, INK, True)
        for i, (label_text, row, prefix, color) in enumerate(rows):
            y = 129 - 61 * q - 19.5 * i
            text(c, 53, y - 3.45, label_text, 9.9, INK, not i)
            v, lo, hi = [float(row[prefix + s]) for s in ("mean", "low", "high")]
            assert -2 <= lo <= v <= hi <= 12
            line(c, place(lo), y, place(hi), y, color, 1.5)
            for x in (place(lo), place(hi)):
                line(c, x, y - 2.8, x, y + 2.8, color, 1.0)
            dot(c, place(v), y, color, "square" if i == 2 else "circle", 3, i == 1)
            label(c, 391, y - 3.45, fmt(v, 2, True), 41, 10.0, color, True)
            msg = "[" + fmt(lo, 2) + ", " + fmt(hi, 2) + "]"
            label(c, 479, y - 3.45, msg, 84, 9.65, INK, False)
    c.save()
