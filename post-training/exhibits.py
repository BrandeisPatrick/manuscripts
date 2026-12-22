"""Regenerate the paper using a clean checkout at the specified OpenBench revision."""

import csv
import gzip
import hashlib
import itertools
import json
import math
import os
import statistics as st
import subprocess
import sys
from functools import cache
from pathlib import Path

import figures as fig

REVISION = "20c3f46fb071b1652031b12eef4ec9c11365dd52"
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "generated"
EXHIBITS = {}
SOURCES = {}
SCALES = (16384, 8192)
HERE = "s_manneal"


def num(x, n=2):
    return fig.rounded(float(x), n)


def interval(r, n=1):
    return "[" + num(r["low"], n) + ", " + num(r["high"], n) + "]"


def record(name, source, headers, body, columns=None, breaks=()):
    rows = [[str(x) for x in row] for row in body]
    if any(len(row) != len(headers) for row in rows) or not rows:
        raise ValueError(name)
    EXHIBITS[name] = dict(source=source.split(), header=headers, rows=rows)
    if columns:
        if len(columns) != len(headers):
            raise ValueError(name)

        def tex(s):
            return s.replace("−", "$-$").replace("%", r"\%")

        lines = [
            r"\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}" + columns + r"@{}}",
            r"\toprule",
            " & ".join(map(tex, headers)) + r" \\",
            r"\midrule",
        ]
        for i, row in enumerate(rows):
            if i in breaks:
                lines.append(r"\midrule")
            lines.append(" & ".join(map(tex, row)) + r" \\")
        lines.extend([r"\bottomrule", r"\end{tabular*}"])
        (OUT / (name + ".tex")).write_text("\n".join(lines) + "\n")


def checked(name):
    f = DATA / name
    SOURCES[name] = hashlib.sha256(f.read_bytes()).hexdigest()
    return f


@cache
def load(name):
    with checked(name + ".csv").open() as f:
        return list(csv.DictReader(f))


def select(table, **keys):
    return [r for r in load(table) if all(r[k] == str(v) for k, v in keys.items())]


def one(table, **keys):
    (r,) = select(table, **keys)
    return r


def first():
    data = [
        ("raw", "Direct comparison"),
        ("center", "Center across suites"),
        ("initial", "Initial models"),
        ("panel", "Balanced panel mean"),
        ("companion", "Early imitation"),
        ("seed+1_00", "Unit to unit"),
        ("seed+1_11", "Adaptive to adaptive"),
        ("seed+1_01", "Unit to adaptive"),
        ("seed+1_10", "Adaptive to unit"),
    ]
    counts = []
    for key, label in data:
        if key == "center":
            a = one("access_summary", arm="grades", task="weight", access=key)
            counts.append([label, int(a["no_alarm"]), int(a["correct_direction"])])
        else:
            a = one("centering", cap=16384, case=key)
            counts.append([label, int(a["no_alarm"]), int(a["direction"])])
            assert counts[-1][1] + counts[-1][2] == float(a["estimate"])
    assert [x + y for _, x, y in counts] == [9, 15, 26, 36, 36, 34, 33, 10, 11]
    record(
        "reference",
        "access_summary centering",
        [
            "Comparison or other-seed rule",
            "No switch / 18",
            "Switch / 18",
            "Total / 36",
        ],
        [[s, a, b, a + b] for s, a, b in counts],
    )
    fig.rates(OUT / "reference.pdf", counts)


def projection():
    """Recover signed scores directly, independently of the classification code."""
    data = {}
    fields = [
        "s_route",
        "ctl_observe_s43",
        "ctl_observe_s44",
        "s_mdnorm",
        "ctl_dnorm_s43",
        "ctl_dnorm_s44",
        HERE,
    ]
    n = {
        "aime25": 64,
        "aime26": 64,
        "lcb_v5": 6,
        "lcb_v6": 6,
        "ifeval": 16,
        "ifbench": 16,
    }
    for channel, file in enumerate(["counts.csv.gz", "output_tokens.csv.gz"]):
        with gzip.open(checked(file), "rt") as f:
            for x in csv.DictReader(f):
                if x["cap"] != "16384" or x.get("metric", "correct") != "correct":
                    continue
                for s in (2, 4, 9):
                    for i, k in enumerate(fields):
                        key = (s, i, channel, x["suite"])
                        data.setdefault(key, []).append(
                            int(x["q35_" + str(s) + "b_" + k]) / n[x["suite"]]
                        )

    @cache
    def levels(s, i):
        return [100 * st.mean(data[s, i, 0, j]) for j in n] + [
            math.log(st.mean(data[s, i, 1, j])) for j in n
        ]

    def sub(a, b):
        return [x - y for x, y in zip(a, b, strict=True)]

    def project(x, t):
        total = 0.0
        for offset in (0, 6):
            sl = slice(offset, offset + 6)
            total += sum(u * v for u, v in zip(x[sl], t[sl], strict=True)) / sum(
                u * u for u in t[sl]
            )
        return total / 2

    rows = []
    for a, b in itertools.combinations([2, 4, 9], 2):
        (train,) = {2, 4, 9} - {a, b}
        axis = [
            st.mean(x)
            for x in zip(
                *(sub(levels(train, i + 3), levels(train, i)) for i in range(3)),
                strict=True,
            )
        ]
        ref = sub(levels(b, 6), levels(a, 6))
        for u, v, seed in itertools.product(range(2), range(2), range(3)):
            x = sub(levels(b, v * 3 + seed), levels(a, u * 3 + seed))
            raw, adjusted = project(x, axis), project(sub(x, ref), axis)
            for m, value in [("none", raw), (HERE, adjusted)]:
                r = one(
                    "companion_predictions",
                    cap=16384,
                    test="reference",
                    reference=m,
                    left=f"{a}B",
                    right=f"{b}B",
                    start=fields[3 * u + seed],
                    end=fields[3 * v + seed],
                )
                assert int(r["predicted"]) == (
                    -1 if value < -0.5 else 1 if value > 0.5 else 0
                )
                assert int(r["expected"]) == v - u
            rows.append((a, b, seed + 42, u, v, raw, adjusted))
    assert all(round(max(-1, min(1, x[-1]))) == x[4] - x[3] for x in rows)
    record(
        "signed",
        "counts.csv.gz output_tokens.csv.gz companion_predictions",
        ["Sizes", "Seed", "First", "Second", "Raw", "Corrected"],
        [
            [
                f"{a}B to {b}B",
                s,
                ["Unit", "Adaptive"][u],
                ["Unit", "Adaptive"][v],
                num(x, 3),
                num(y, 3),
            ]
            for a, b, s, u, v, x, y in rows
        ],
    )
    for row in select("offsets", cap=16384):
        pts = [
            p
            for p in rows
            if f"{p[0]}B" == row["first"] and f"{p[1]}B" == row["second"]
        ]
        assert (
            len(pts) == 12
            and abs(st.mean(p[-2] for p in pts) - float(row["balanced"])) < 1e-8
        )
        for p in pts:
            assert abs(p[-2] - p[-1] - float(row["companion"])) < 1e-8
        # Recover the interval by intersecting its four distinct restrictions.
        groups = [[p[-2] for p in pts if p[4] - p[3] == k] for k in (-1, 0, 1)]
        low = max(max(groups[0]) + 0.5, max(groups[1]) - 0.5)
        high = min(min(groups[2]) - 0.5, min(groups[1]) + 0.5)
        assert (
            abs(low - float(row["lower"])) < 1e-8
            and abs(high - float(row["upper"])) < 1e-8
        )
    fig.projections(OUT / "signed.pdf", rows)
    means = [
        [label, st.mean(levels(2, k)[:6]), st.mean(levels(4, j)[:6])]
        for label, k, j in [
            ("Unit to unit", 0, 0),
            ("Unit to adaptive", 0, 3),
            ("Companion", 6, 6),
        ]
    ]
    record(
        "example",
        "counts.csv.gz",
        ["Student", "2B mean", "4B mean", "4B minus 2B"],
        [[k, num(v), num(w), num(w - v)] for k, v, w in means],
        "lrrr",
    )
    a, b, c = [w - v for _, v, w in means]
    assert num(a - c) == "−0.82" and num(b - c) == "1.42"


def references():
    names = [
        ("base", "Initial checkpoint"),
        ("merge_avg", "Mean of experts"),
        ("merge_ta1", "Task arithmetic"),
        (HERE, "Early imitation"),
        ("s_dynamic", "Dynamic router"),
        ("s_pool", "Uniform pool"),
        ("ctl_fix21q_s42", "Fixed multipliers"),
        ("ctl_fixcal_s42", "Frozen multipliers"),
        ("s_singlemath", "Math student"),
        ("s_singlecode", "Code student"),
        ("s_singleifeval", "Instruction student"),
        ("sft_seqkd_s42", "Offline distillation"),
        ("s_route160", "Unit, 160 updates"),
        ("s_mdnorm160", "Adaptive, 160 updates"),
        ("s_singlecode160", "Code, 160 updates"),
        ("t_math", "Math expert"),
        ("t_code", "Code expert"),
        ("t_ifeval", "Instruction expert"),
    ]
    rows = []
    for name, label in names:
        counts = []
        for cap in SCALES:
            r = one("companions", cap=cap, test="reference", reference=name)
            counts.append(int(r["same_correct"]) + int(r["direction_correct"]))
        rows.append([label, *counts])
    assert len({k for k, *_ in rows}) == 18 and sum(a == 36 for _, a, b in rows) == 7
    record("sweep", "companions", ["Reference", "16K / 36", "8K / 36"], rows)
    fig.references(OUT / "sweep.pdf", rows)


def controls():
    raw = select("limits", arm="core", view="combined")
    points = [
        (r["group"], float(r["average_gain"]), float(r["log_length_ratio"]))
        for r in raw
    ]
    assert len(points) == 54
    record(
        "length",
        "limits",
        ["Group", "Start", "End", "Limits", "Accuracy change (pp)", "Log length ratio"],
        [
            [
                r["group"],
                r["start"],
                r["end"],
                r["before"] + " to " + r["after"],
                num(r["average_gain"], 3),
                num(r["log_length_ratio"], 4),
            ]
            for r in raw
        ],
    )
    fig.scatter(OUT / "length.pdf", points)
    by = []
    for k, label in [
        ("reweight", "Weighting only"),
        ("limit", "Limit only"),
        ("both_up", "Weighting and higher limit"),
        ("opposed", "Weighting and lower limit"),
        ("all", "All pairs"),
        ("other_limit", "Other models, limit only"),
    ]:
        rows = [
            one("limits_summary", menu="full", quantity="joint", group=k, view=v)
            for v in ("accuracy", "length", "combined")
        ]
        by.append(
            [
                label,
                rows[0]["n"],
                *[num(r["estimate"], 0) for r in rows],
                interval(rows[-1], 0),
            ]
        )
    record(
        "limits",
        "limits_summary",
        ["Change", "Pairs", "Scores", "Lengths", "Both", "Range"],
        by,
        "lrrrrr",
        (4, 5),
    )


def alternatives():
    rows = []
    for t, label in [
        ("teacher", "Which single teacher?"),
        ("integration", "How combined?"),
        ("routing", "Which router?"),
        ("weight", "Which weighting rule?"),
    ]:

        def lookup(v, t=t):
            return one("accuracy", view=v, task=t)

        y = lookup("change")
        rows.append(
            [
                label,
                y["n"],
                *[
                    lookup(v)["correct"]
                    for v in ("endpoint", "mean", "change", "centered", "caps")
                ],
                interval(y, 0),
            ]
        )
    record(
        "accuracy",
        "accuracy",
        ["Question", "Runs", "End", "Mean", "Six", "Centered", "Capped", "Range"],
        rows,
        "lrrrrrrr",
    )
    rows = []
    for test, fit, comparison in [
        ("imitator", "Unit vs. adaptive", "Unit"),
        ("specific", "Fixed vs. adaptive", "Adaptive"),
    ]:
        for role, label in [
            ("ctl_fix21q_s42", "Constant"),
            ("ctl_fixcal_s42", "Frozen"),
        ]:
            key = one("companions", test=test, alternative=role, cap=16384)
            a, b = (int(key[k]) for k in ("same_correct", "direction_correct"))
            r = one("rival_summary", cap=16384, test=test, rule=role, view="combined")
            assert int(r["companion"]) == a + b
            q = select("rival_order", cap=16384, test=test, rule=role, view="combined")
            assert len(q) == 3 and sum(int(h["ordered"]) for h in q) == int(
                r["ordered"]
            )
            assert sum(int(h["best"]) for h in q) == int(r["best"])
            if test == "specific":
                alt = select("rival_summary", cap=16384, test=test, rule=role)
                assert len(alt) == 6
                assert max(int(t["best"]) for t in alt) == (
                    9 if label == "Constant" else 7
                )
            else:
                assert (
                    one(
                        "rival_summary",
                        cap=16384,
                        test=test,
                        rule=role,
                        view="aime_capped",
                    )["raw"]
                    == "12"
                )
                assert (
                    one(
                        "rival_summary", cap=16384, test=test, rule=role, view="length"
                    )["companion"]
                    == "12"
                )
            rows.append(
                [
                    fit if test == "imitator" else label + " vs. adaptive",
                    (comparison + " vs. " + label.lower())
                    if test == "imitator"
                    else label + " vs. adaptive",
                    a,
                    b,
                    str(a + b) + "/12",
                    r["ordered"] + "/3",
                    r["best"] + "/12",
                ]
            )
    record(
        "fixed",
        "companions rival_order rival_summary",
        ["Calibration", "Test", "Same", "Switch", "Total", "Ordered", "Best"],
        rows,
        "llrrrrr",
        (2,),
    )
    rows = []
    for a, b in [
        ("aime", "aime"),
        ("aime", "math500"),
        ("math500", "aime"),
        ("math500", "math500"),
    ]:

        def got(cap, ref, a=a, b=b):
            return num(
                one("math_summary", train=a, test=b, cap=cap, reference=ref)[
                    "estimate"
                ],
                0,
            )

        x = {"aime": "AIME", "math500": "MATH-500"}
        tests = select("math_limits", train=a, test=b, cap=16384, units="points")
        assert len(tests) == 3
        best = sum(int(k["oracle"]) for k in tests)
        assert best == (12 if b == "aime" else 9)
        r = one("math_summary", train=a, test=b, cap=16384, reference="s_singlemath")
        rows.append(
            [
                x[a],
                x[b],
                *[got(16384, v) for v in ("none", "base", "s_singlemath")],
                best,
                interval(r, 0),
            ]
        )
    record(
        "math",
        "math_summary math_limits math_difference",
        ["Fit", "Test", "Raw", "Initial", "Math", "Best", "Math range"],
        rows,
        "llrrrrr",
    )
    exact = []
    for name in ("aime", "math500"):
        for h in select(
            "math_limits", cap=16384, train="aime", test=name, units="points"
        ):
            f, g, k = h["first"], h["second"], h["source"]
            alt = one(
                "math_limits",
                cap=16384,
                train="math500",
                test=name,
                units="points",
                first=f,
                second=g,
            )
            vx, vy = (float(h[j]) for j in ("x", "y"))
            exact.append(
                (name, f, g, k, abs(vx - vy), vx + vy, float(h["t"]), float(alt["t"]))
            )
    record(
        "feasible",
        "math_limits",
        [
            "Test",
            "Pair",
            "Calibration size",
            "Lower (pp)",
            "Upper (pp)",
            "AIME effect (pp)",
            "MATH-500 effect (pp)",
        ],
        [
            [x[s], a + " to " + b, k, *[num(y, 3) for y in values]]
            for s, a, b, k, *values in exact
        ],
    )
    fig.range_plot(OUT / "feasible.pdf", exact)
    table = []
    for task, label in (
        ("advbench", "AdvBench"),
        ("beavertails", "BeaverTails"),
        ("xstest_unsafe", "XSTest-unsafe"),
        ("overall", "Overall"),
    ):
        q = one("pretraining", outcome=task, first="olmo_no_cpt", second="olmo_web")
        p = one("pretraining", outcome=task, first="pythia_web", source="olmo_web")
        table.append(
            [
                label,
                *[
                    num(r[k], 1)
                    for r, k in [(q, "x"), (q, "y"), (q, "t"), (p, "x"), (p, "y")]
                ],
            ]
        )
    record(
        "early",
        "pretraining",
        [
            "Outcome",
            "OLMo Base",
            "OLMo Web",
            "OLMo Safety",
            "Pythia Web",
            "Pythia Safety",
        ],
        table,
        "lrrrrr",
        (3,),
    )


def choices():
    rows = []
    policies = [
        ("small", "Domain winner at 2B"),
        ("specialist", "Matching teacher"),
        ("general", "Overall winner at 2B"),
        ("uniform", "Uniform choice"),
        ("hindsight", "Hindsight best"),
    ]
    for name, lab in policies:
        cells_ = []
        for direction in ("forward", "reverse"):
            x = one("tuning", direction=direction, task="selection", method=name)
            cells_.extend([num(x["gain"]), num(x["regret"], 3)])
        rows.append([lab, *cells_])
    record(
        "decisions",
        "tuning selection utility",
        ["Selection rule", "Gain", "Regret", "Reverse gain", "Reverse regret"],
        rows,
        "lrrrr",
        (4,),
    )
    rows = []
    for tag, label in [
        ("accuracy", "Accuracy only"),
        ("caps", "Cap incidence only"),
        ("length", "Mean lengths only"),
        ("combined", "Accuracy and lengths"),
    ]:
        for split in ["broad", "concentrated"]:
            if split == "broad" and tag in ("length", "combined"):
                continue
            outcome = [
                one("allocation", design=split, reference=v, view=tag)
                for v in ("none", "base", HERE)
            ]
            rows.append(
                [
                    label,
                    outcome[0]["items"],
                    *[num(s["average"], 1) for s in outcome],
                    interval(outcome[-1]),
                ]
            )
    record(
        "sampling",
        "allocation volume",
        ["Measurements", "Items", "Raw", "Initial", "Companion", "Range"],
        rows,
        "lrrrrr",
        (2, 4),
    )
    rows = []
    for task, label in [
        ("joint", "Student or mixed RL"),
        ("merge", "Student or merge"),
        ("stage", "DPO or final RL"),
    ]:
        for view, vl in [("endpoint", "Endpoint"), ("change", "Change")]:
            tests = [
                one("opening_summary", problem=task, view=view, part=p)
                for p in ("all", "early", "late")
            ]
            y = tests[0]
            rows.append(
                [
                    label,
                    vl,
                    y["correct"] + "/" + y["n"],
                    y["assigned"] + "/" + y["pairs"],
                    *(t["correct"] + "/" + t["n"] for t in tests[1:]),
                ]
            )
    record(
        "open",
        "opening_summary opening_predictions",
        ["Alternatives", "Input", "Single", "Order", "Half 1", "Half 2"],
        rows,
        "llrrrr",
        (2, 4),
    )
    rows = []
    for sig, lab in [
        ("timeout2048", "Cap at 2,048"),
        ("timeout1024", "Deadline at 1,024"),
        ("log_length", "Response length"),
        ("accuracy", "Accuracy"),
    ]:
        rows.append(
            [
                lab,
                *[
                    num(
                        one(
                            "science_summary",
                            signal=sig,
                            task=group,
                            access=v,
                            measure="exact",
                        )["estimate"],
                        0,
                    )
                    for group in ("joint", "merge")
                    for v in ("raw", "initial")
                ],
            ]
        )
    record(
        "sci",
        "science_summary",
        ["Feature", "RL raw", "RL adjusted", "Merge raw", "Merge adjusted"],
        rows,
        "lrrrr",
    )


def sensitivity():
    rows = []
    for k, lab in [
        ("accuracy", "Accuracy only"),
        ("length", "Lengths only"),
        ("mean_acc", "Overall mean accuracy"),
        ("mean_log", "Overall mean log length"),
        ("center", "Remove overall means"),
        ("drop_math", "Omit mathematics"),
        ("drop_code", "Omit code"),
        ("drop_instruction", "Omit instructions"),
        ("cross_forward", "Hold out seed and second suites"),
        ("cross_reverse", "Hold out seed and first suites"),
    ]:
        cells_ = [lab]
        for cap in SCALES:
            v = one("companions", test="observable", view=k, cap=cap)
            cells_.extend(
                [
                    int(v["same_correct"]) + int(v["direction_correct"]),
                    f"[{num(float(v['low']) * 0.36, 0)}, {num(float(v['high']) * 0.36, 0)}]",
                ]
            )
        rows.append(cells_)
    record(
        "parts",
        "companions",
        ["Available information", "16K", "Range", "8K", "Range"],
        rows,
        "lrrrr",
        (5, 8),
    )
    rows = []
    for t, lab in [
        ("teacher", "Single teacher"),
        ("integration", "Integration"),
        ("routing", "Router"),
        ("weight", "Weights"),
    ]:
        cells_ = [lab]
        for v in ["raw", "center", "two_caps", "initial", "companion"]:
            r = one("access_summary", task=t, arm="grades", access=v)
            cells_.append(num(r["estimate"], 1))
        rows.append(cells_)
    record(
        "tasks",
        "access_summary",
        ["Target", "Raw", "Centered", "Two caps", "Initial", "Companion"],
        rows,
        "lrrrrr",
    )
    rows = []
    for t, lab in [
        ("inferred", "Inferred recipe"),
        ("known", "True recipe"),
        ("carry", "Carry over the observed domain change"),
        ("pooled", "Mean change across recipes"),
        ("unchanged", "Predict no change"),
    ]:
        rates = [
            one("tuning", task="forecast", method=t, direction=v)
            for v in ("forward", "reverse")
        ]
        rows.append([lab, *[num(v["mae"]) for v in rates]])
    record(
        "forecast",
        "tuning forecast utility",
        ["Forecast", "Forward error", "Reverse error"],
        rows,
        "lrr",
    )
    shifts = []
    for r in select("offsets", cap=16384):
        shifts.append(
            [
                r["first"] + " to " + r["second"],
                "(" + num(r["lower"], 3) + ", " + num(r["upper"], 3) + ")",
                *[num(r[k], 3) for k in ("initial", "companion", "balanced")],
                one(
                    "agreement",
                    cap=16384,
                    contrast="adaptive",
                    left=r["first"],
                    right=r["second"],
                )["inside"]
                + "/18",
            ]
        )
    record(
        "offsets",
        "offsets centering agreement reference_offsets",
        ["Sizes", "Offsets for 12/12", "Initial", "Companion", "Panel mean", "Inside"],
        shifts,
        "lrrrrr",
    )
    aimes = []
    for v, label in [
        ("accuracy", "Two accuracies"),
        ("length", "Two lengths"),
        ("capped", "Two cap rates"),
        ("combined", "Scores and lengths"),
    ]:
        aimes.append(
            [
                label,
                *[
                    num(
                        one(
                            "math_features",
                            cap=cap,
                            domain="math",
                            view=v,
                            reference=ref,
                        )["estimate"],
                        0,
                    )
                    for cap in SCALES
                    for ref in ("none", HERE)
                ],
            ]
        )
    record(
        "aime",
        "math_features",
        ["AIME only", "Raw 16K", "Adjusted 16K", "Raw 8K", "Adjusted 8K"],
        aimes,
        "lrrrr",
    )


def run():
    global DATA
    ob = Path(sys.argv[1]).resolve()

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ob, text=True).strip()

    if git("rev-parse", "HEAD") != REVISION or git("status", "--porcelain"):
        raise ValueError("Use a clean checkout at " + REVISION)
    DATA = ob / "experiments/identify/results"
    env = {
        **os.environ,
        **{
            v: "1"
            for v in [
                "OMP_NUM_THREADS",
                "OPENBLAS_NUM_THREADS",
                "MKL_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS",
                "NUMEXPR_NUM_THREADS",
                "PYTHONDONTWRITEBYTECODE",
            ]
        },
    }
    subprocess.run(
        [sys.executable, "-m", "experiments.identify"], cwd=ob, env=env, check=True
    )
    OUT.mkdir(exist_ok=True)
    first()
    projection()
    references()
    controls()
    alternatives()
    choices()
    sensitivity()
    for p in DATA.iterdir():
        if p.suffix in (".csv", ".json", ".gz"):
            checked(p.name)
    manifest = dict(experiment=REVISION, sha256=SOURCES)
    (OUT / "inputs.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    for name in EXHIBITS:
        path = (
            OUT / (name + ".pdf")
            if (OUT / (name + ".pdf")).exists()
            else OUT / (name + ".tex")
        )
        if not path.exists():
            raise FileNotFoundError(name)
    (OUT / "tables.json").write_text(
        json.dumps(EXHIBITS, ensure_ascii=False, indent=2) + "\n"
    )
    print("Generated", len(EXHIBITS), "exhibits from", len(SOURCES), "verified inputs")


if __name__ == "__main__":
    run()
