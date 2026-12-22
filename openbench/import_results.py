"""Regenerate the vector figures, text guide, tables and point estimates from OpenBench."""

import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter
from itertools import pairwise
from pathlib import Path

from figures import controls, delivery, heldout, repeatability, transitions
from reading import render

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "generated"
DEFAULT = "07af27dc8ea0a305eac285a1b261ae46b84db984"
VERSIONS = {"45": "4.5", "46": "4.6", "47": "4.7", "48": "4.8", "5": "5", "55": "5.5"}
PAIRS = list(pairwise(VERSIONS))
FROZEN = "6d4883b469c963e2faba8467cdf6ed081b20da55"


def interval(row, fields=("mean", "low", "high")):
    return tuple(float(row[x]) for x in fields)


def csvkey(rows, cols):
    result = {tuple(x[k] for k in cols.split()): x for x in rows}
    if len(result) != len(rows):
        raise ValueError("Duplicate table key")
    return result


def show(x, n=2):
    from decimal import ROUND_HALF_UP, Decimal

    v = Decimal(str(x)).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP)
    return f"{v if v else 0:.{n}f}"


def value(x, n=2):
    return "$" + show(x, n) + "$"


def ci(t, n=2):
    return "$[" + show(t[1], n) + r",\, " + show(t[2], n) + "]$"


def table(name, rows):
    (OUT / (name + ".tex")).write_text(
        "".join(" & ".join(map(str, row)) + r" \\" + "\n" for row in rows)
    )


def describe(x):
    return f"{show(x[0])} [{show(x[1])}, {show(x[2])}]".replace("-", "−")


def build(ob):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ob, text=True).strip()

    rev = git("rev-parse", "HEAD")
    if rev != DEFAULT or git("status", "--porcelain", "--", "experiments"):
        raise ValueError("Use a clean checkout at OpenBench revision " + DEFAULT)
    OUT.mkdir(exist_ok=True)
    for task in (
        "shift.calibrate",
        "shift.release",
        "shift.reference",
        "delivery.assess",
        "delivery.timing",
        "delivery.inspection",
        "delivery.heldout",
        "delivery.readers",
        "shift.windows",
        "shift.placement",
        "delivery.steps",
    ):
        subprocess.run(
            [sys.executable, "-m", "experiments." + task],
            check=True,
            cwd=ob,
            stdout=subprocess.DEVNULL,
        )
    files = {}

    def read(path):
        p = ob / "experiments" / path
        files[path] = hashlib.sha256(p.read_bytes()).hexdigest()
        return p.read_text()

    def rows(path):
        return list(csv.DictReader(read(path).splitlines()))

    def index(path, keys):
        return csvkey(rows(path), keys)

    def doc(path):
        return json.loads(read(path))

    def triple(x):
        return interval(x, ("estimate", "low", "high"))

    root = "https://github.com/BrandeisPatrick/openbench"
    base = root + "/tree/" + rev + "/experiments"
    filebase = root + "/blob/" + rev + "/experiments"
    shift = "shift/results/"
    code = "delivery/results/"
    api = index(shift + "opus_intervals.csv", "panel measure")
    observed = index(shift + "opus_observed.csv", "model panel task spec")
    open_rows = index(shift + "open_windows.csv", "panel comparison size measure")
    gate = doc(shift + "open_gate.json")
    decision = doc(shift + "opus_decision.json")
    exposure = doc(shift + "opus_inputs.json")
    assert gate["proceed"] and not decision["localized"]
    assert sum(x["requests"] for x in decision["usage"].values()) == 7488
    assert sum(x["n"] for x in exposure["acquisition"].values()) == 7488
    assert sum(x["early_cap"] for x in decision["usage"].values()) == 0
    assert sum(x["empty"] for x in decision["usage"].values()) == 7
    tests = index(code + "transition_checks.csv", "panel quantity comparison")
    delivery_rows = rows(code + "discovery_items.csv")
    levels = index(code + "discovery_levels.csv", "model spec measure")
    gaps = index(code + "discovery_gaps.csv", "measure contrast spec")
    reference = index(
        shift + "reference_sensitivity.csv", "panel size student comparator measure"
    )
    previous = index("replication/results/comparisons.csv", "panel size left right")
    prior_levels = index("replication/results/levels.csv", "panel size model")
    prior_teachers = index("replication/results/teacher_checks.csv", "panel size")
    old_score = index("evidence/routing/results/comparisons.csv", "test left right")
    earlier = doc("evidence/routing/results/decision.json")["A"]
    bad = index("evidence/results/levels.csv", "model panel subset")
    assert (
        earlier["student_passes"],
        earlier["students"],
        earlier["control_passes"],
        earlier["controls"],
    ) == (4, 8, 1, 7)
    assert len(delivery_rows) == 2496
    assert not doc("replication/results/decision.json")["ordering"]

    def api_score(name, panel="all96"):
        return interval(api[panel, name])

    def open_score(comparison, which="switch", panel="new", size="pool"):
        return interval(open_rows[panel, comparison, size, which + "_excess"])

    def change(name, comparison, panel="all96"):
        return triple(tests[panel, name, comparison])

    def count(v, key):
        return int(levels[v, "both", key]["total"])

    def seen(v, task, k):
        return int(observed[v, "all96", task, "both"][k])

    guide = [
        "# Reading the figures",
        "",
        (
            "Except where marked, intervals are pointwise 95% percentile intervals from 20,000 paired bootstrap draws. "
            "The unit of resampling is a situation within topic. The release comparison uses responses "
            "under a 512-token ceiling. Figure 4 includes a second budget and Figure 5 uses shorter open-model responses."
        ),
        "",
    ]

    def title(num, label):
        guide.extend([f"## Figure {num}. {label}", ""])

    def link(path, desc="Numerical source"):
        guide.extend(["", f"[{desc}]({filebase}/{path})", ""])

    title(1, "Opening change and loss of extractable functions")
    guide.extend(
        [
            (
                "Panel A shows task-centered similarity of changes across two specifications. "
                "Panel B shows a second opening distance on coding prompts alone (scaled squared MMD). Panel C gives earlier minus later extraction, in percentage points. "
                "Diamonds mark the preselected 4.8 to 5 step. Compare only within columns. The extraction check is exploratory. "
                "Each release has 96 situations and 384 code replies. The 4.5 to 4.6 step also changes thinking mode."
            ),
            "",
            "| Opus update | Opening change J | Coding distance | Extraction loss |",
            "|---|---:|---:|---:|",
        ]
    )
    fig1 = []
    edges = []
    for a, b in PAIRS:
        p = a + "_" + b
        label = VERSIONS[a] + " → " + VERSIONS[b]
        j = api_score("j_" + p)
        f = change("function", p)
        assert abs(j[0] - change("j", p)[0]) < 1e-8
        assert (
            abs((count(a, "function") - count(b, "function")) * 100 / 384 - f[0]) < 1e-8
        )
        mmd = api_score("mmd_code_" + p)
        fig1.append((label, j, mmd, f))
        guide.append(f"| {label} | {describe(j)} | {describe(mmd)} | {describe(f)} |")
        edges.append(
            [
                label.replace("→", r"$\to$"),
                value(j[0]),
                ci(j),
                value(api_score("mmd_" + p)[0]),
                value(api_score("mmd_code_" + p)[0]),
                value(f[0]),
                ci(f),
            ]
        )
    transitions(OUT, fig1)
    table("transitions", edges)
    link(code + "transition_checks.csv")
    fig3 = []
    title(2, "Repeatability of openings")
    guide.extend(
        [
            (
                "C is the mean similarity of two rewrite openings minus that for solving and "
                "programming, averaged over both specifications and 96 situations. The right column "
                "of the figure compares individual tasks between 4.8 and 5. All quantities use a "
                "100-point similarity scale."
            ),
            "",
            "| Opus | C | Solve | Code | Rewrite |",
            "|---|---:|---:|---:|---:|",
        ]
    )
    for v, name in VERSIONS.items():
        c = api_score("c_" + v)
        task = [api_score("a_" + t + "_" + v)[0] for t in ("solve", "code", "rewrite")]
        assert abs(c[0] - task[2] + 0.5 * (task[0] + task[1])) < 1e-8
        fig3.append((name, c, task))
        guide.append(
            f"| {name} | {describe(c)} | " + " | ".join(show(x) for x in task) + " |"
        )
    guide.extend(
        [
            "",
            "5 minus 4.8 in solve, code and rewrite order is "
            + ", ".join(
                show(b - a) for a, b in zip(fig3[3][2], fig3[4][2], strict=True)
            )
            + ".",
        ]
    )
    repeatability(OUT, fig3)
    link(shift + "opus_intervals.csv")
    title(3, "What the code budget leaves visible")
    guide.extend(
        [
            (
                "Each of the three disjoint categories counts replies out of 384. "
                "A capped reply may already contain a parseable function. Missing includes all "
                "replies without an extracted function, regardless of stop reason."
            ),
            "",
            "| Opus | Extracted, normal stop | Extracted, capped | Missing |",
            "|---|---:|---:|---:|",
        ]
    )
    fig4 = []
    for v, name in VERSIONS.items():
        data = [r for r in delivery_rows if r["model"] == v]
        n = Counter((r["function"], r["cap"]) for r in data)
        counts = [n["1", "0"], n["1", "1"], n["0", "1"] + n["0", "0"]]
        assert len(data) == sum(counts) == 384 and sum(counts[:2]) == count(
            v, "function"
        )
        assert all(
            r["terminated"] == "1"
            for r in data
            if r["function"] == "1" and r["cap"] == "0"
        )
        assert seen(v, "code", "max_tokens") == count(v, "cap")
        fig4.append((name, counts))
        guide.append(f"| {name} | " + " | ".join(map(str, counts)) + " |")
    delivery(OUT, fig4)
    link(code + "discovery_items.csv")
    fresh = index(code + "heldout_levels.csv", "model limit request spec measure")
    experiments = index(code + "heldout_gaps.csv", "measure contrast spec")
    pairs = index(code + "paired_counts.csv", "measure test")
    diff = index(code + "comparison_panels.csv", "measure panel")
    decision2 = doc(code + "heldout_status.json")
    assert decision2["n"] == 1536 and not any(
        decision2[k] for k in ("repeated", "first_recovery", "limit_recovery")
    )
    assert (
        abs(
            decision2["subset_cost_usd"]
            - doc(code + "heldout_inputs.json")["raw"]["usage"]["usd"]
        )
        < 1e-6
    )
    configurations = [
        ("512", "standard"),
        ("512", "first"),
        ("1536", "standard"),
        ("1536", "first"),
    ]

    def observed2(v, n, arm, metric, spec="both"):
        return int(fresh[v, n, arm, spec, metric]["total"])

    title(4, "Release gaps and changes within Opus 5")
    guide.extend(
        [
            "A. Each gap is the 4.8 rate minus the 5 rate in percentage points at 512 tokens with the standard request. The first study has 384 replies per release, the follow-up 96. Each release answered 96 problems initially and 48 on transfer. The primary transfer test failed. Intervals are pointwise 95% except the held-out function estimate, which uses the planned 98.33% interval.",
            "",
            "| Measure | First study | Held out |",
            "|---|---:|---:|",
        ]
    )

    def three(x):
        return f"{show(x[0], 3)} [{show(x[1], 0)}, {show(x[2], 3)}]"

    measures = (
        ("Early definition", "def128"),
        ("Function", "function"),
        ("Strict extraction", "closed_function"),
    )
    effects = []
    for label, k in measures:
        a = interval(diff[k, "discovery"])
        b = interval(experiments[k, "initial", "both"])
        assert int(experiments[k, "initial", "both"]["k"]) == (
            3 if k == "function" else 1
        )
        assert abs(a[0] - 100 * (count("48", k) - count("5", k)) / 384) < 1e-8
        assert (
            abs(
                b[0]
                - 100
                * (
                    observed2("48", "512", "standard", k)
                    - observed2("5", "512", "standard", k)
                )
                / 96
            )
            < 1e-8
        )
        effects.append((label, a, b))
        guide.append(
            f"| {label} | {describe(a)} | {three(b) if k == 'function' else describe(b)} |"
        )
    link(code + "comparison_panels.csv", "First study and panel differences")
    link(code + "heldout_gaps.csv", "Follow-up contrasts and interval adjustments")
    guide.extend(
        [
            "B. Within Opus 5 each cell counts occurrences per 96 replies to the same 48 problems. The first measure counts a definition marker within 128 characters. The second counts a parseable function with an argument and a return expression. The third also requires a closed, parseable block. These outcomes can overlap.",
            "",
            "| Tokens | Request | Early definition | Function | Strict extraction |",
            "|---:|---|---:|---:|---:|",
        ]
    )
    trial = []
    for n, arm in configurations:
        row = [format(int(n), ","), "Standard" if arm == "standard" else "Code first"]
        hits = [observed2("5", n, arm, k) for _, k in measures]
        guide.append("| " + " | ".join(map(str, [*row, *hits])) + " |")
        trial.append([*row, hits])
    heldout(OUT, effects, trial)
    link(code + "heldout_levels.csv")
    title(5, "Open checkpoints with a known switch")
    guide.extend(
        [
            (
                "Equal means across sizes on 96 situations, except the final unchanged 9B comparison "
                "on 48 situations. Hollow circles mark the two controls."
            ),
            "",
            "| Comparison | Excess |",
            "|---|---:|",
        ]
    )
    fig2 = [
        ("Parent to student", open_score("base_label80"), False),
        ("Mean to Sum (merge)", open_score("mean_sum"), False),
        ("Mean to student", open_score("mean_label80"), False),
        ("Teacher reweighting", open_score("norm80_label80"), False),
        ("Alternating checkpoints", open_score("base_label80", "alternating"), True),
        ("Unchanged 9B", open_score("identical", "switch", "rerun", "q9"), True),
    ]
    for name, q, _ in fig2:
        guide.append(f"| {name} | {describe(q)} |")
    controls(OUT, fig2)
    link(shift + "open_windows.csv")
    (OUT / "figures.md").write_text("\n".join(guide))

    table(
        "checks",
        [
            [label, value(api_score(key)[0]), ci(api_score(key))]
            for label, key in (
                ("Larger than 4.7 to 4.8", "vs_left"),
                ("Larger than 5 to 5.5", "vs_right"),
                ("Larger than 4.6 to 4.7", "vs_earlier"),
                ("Persists at 5.5", "persistence"),
            )
        ],
    )
    assert all(
        api["all96", x]["k"] == "4"
        for x in ("vs_left", "vs_right", "vs_earlier", "persistence")
    )
    table(
        "markers",
        [
            [
                name,
                seen(v, "solve", "number_first"),
                seen(v, "solve", "number"),
                seen(v, "code", "fence"),
                seen(v, "code", "definition"),
                seen(v, "rewrite", "heading"),
                seen(v, "rewrite", "question"),
            ]
            for v, name in VERSIONS.items()
        ],
    )
    table(
        "coding",
        [
            [
                name,
                count(v, "def128"),
                count(v, "def256"),
                count(v, "def512"),
                count(v, "cap"),
                count(v, "function"),
                count(v, "closed_function"),
            ]
            for v, name in VERSIONS.items()
        ],
    )
    table(
        "versions",
        [
            [
                VERSIONS[v.rstrip("d")] + (" off" if v.endswith("d") else ""),
                f"{q['requests']:,}",
                f"{q['input']:,}",
                f"{q['output']:,}",
                q["cap"],
                q["short"],
                q["empty"],
            ]
            for v in [*VERSIONS, "48d", "5d"]
            for q in [decision["usage"][v]]
        ],
    )
    table(
        "sensitivity",
        [
            [label, value(api_score(k)[0]), ci(api_score(k))]
            for label, k in (
                ("Both specifications, all three views", "excess"),
                ("First specification, disjoint draws", "e_spec1"),
                ("Second specification, disjoint draws", "e_spec2"),
                ("Omit exact prefixes", "e_no_prefix"),
                ("Exact prefixes alone", "e_prefix"),
                ("Text trigrams alone", "e_trigrams"),
                ("Structural trigrams alone", "e_shape"),
                ("Omit task centering", "e_uncentered"),
                ("Remove punctuation and case", "e_plain"),
                ("Next 128 characters", "e_next128"),
                ("Same-prompt distance, all tasks", "e_mmd"),
                ("Same-prompt distance, coding only", "e_mmd_code"),
            )
        ],
    )
    table(
        "matched",
        [
            [label, value(q[0]), ci(q)]
            for label, q in (
                ("4.8 to 5, adaptive", api_score("j_48_5", "matched24")),
                ("4.8 to 5, disabled", api_score("j_48d_5d", "matched24")),
                ("Disabled minus adaptive", api_score("setting_gap", "matched24")),
                ("Setting change within 4.8", api_score("j_48_48d", "matched24")),
                ("Setting change within 5", api_score("j_5_5d", "matched24")),
                (
                    "Alignment between the two updates",
                    api_score("alignment", "matched24"),
                ),
            )
        ],
    )
    table(
        "controls",
        [
            [
                label,
                *[value(open_score(k, size=s)[0]) for s in ("q2", "q4", "q9")],
                value(open_score(k)[0]),
                ci(open_score(k)),
                value(open_score(k, panel="repeat")[0]),
                ci(open_score(k, panel="repeat")),
            ]
            for k, label in (
                ("base_label80", "Parent to student"),
                ("mean_sum", "Mean to Sum"),
                ("mean_label80", "Mean to student"),
                ("sum_label80", "Sum to student"),
                ("norm80_label80", "Weights at 80"),
                ("norm160_label160", "Weights at 160"),
            )
        ],
    )
    older = []
    for size, name, comparisons in [
        ("q4", "Qwen3 4B", ("parent", "mix", "merge")),
        ("q8", "Qwen3 8B", ("parent", "mix", "merge")),
        ("q9", "Qwen3.5 9B", ("parent", "mix")),
        ("sm", "SmolLM3 3B", ("parent", "merge")),
        ("tu", r"T\"ulu 3 8B", ("sft_dpo", "dpo_rlvr")),
        ("ol", "Olmo 3 7B", ("sft_dpo", "dpo_rlvr")),
    ]:
        for a in comparisons:
            label = {
                "parent": "Parent to student",
                "mix": "Mixed RL to student",
                "merge": "Merge to student",
                "sft_dpo": "SFT to DPO",
                "dpo_rlvr": "DPO to final RL",
            }[a]
            pair = a if "_" in a else a + "_mopd"
            q = open_score(pair, panel="test", size=size)
            alt = open_score(pair, "alternating", "test", size)
            group = r"\addlinespace[2.5pt]" if older and a == comparisons[0] else ""
            older.append(
                [group + name, label, value(q[0]), ci(q), value(alt[0]), ci(alt)]
            )
    table("other", older)

    def ref(name, against="sum"):
        return interval(reference["new", "pooled", "label80", against, name])

    table(
        "reference",
        [
            [label, value(q[0]), ci(q)]
            for label, k in (
                ("Relative instruction similarity on rewriting", "relative"),
                ("Relative similarity across all three tasks", "three_tasks"),
                ("Relative rewrite score adjusted for other tasks", "adjusted"),
                (
                    "Absolute instruction similarity on rewriting",
                    "absolute_instruction",
                ),
                ("Within-model repetition, Sum minus student", "repeat_term"),
                ("Distance advantage, instruction teacher", "mmd_instruction"),
                ("Distance advantage, math teacher", "mmd_math"),
                ("Distance advantage, code teacher", "mmd_code"),
            )
            for q in [ref(k)]
        ],
    )
    # Spot-check each older result quoted in the prose against its original release.
    assert (
        show(float(previous["new", "pooled", "label80", "mean"]["rewrite"])) == "1.40"
    )
    for s, expected, direct in (("q4", "5.08", "3.89"), ("q9", "4.00", "3.29")):
        assert show(prior_levels["new", s, "sum"]["rewrite"]) == expected
        assert show(prior_teachers["new", s]["routed"]) == direct
    for size, x in (("q8", "3.16"), ("q4", "-1.00")):
        assert show(old_score["A", size + "_mopd", size + "_mix"]["mean"]) == x
    for v, x in (("q8_mopd", "59.0"), ("q8_mix", "93.5")):
        assert show(bad[v, "test", "all"]["invalid"], 1) == x
    numbers = {}
    for k in (
        "excess",
        "b",
        "vs_left",
        "vs_right",
        "vs_earlier",
        "persistence",
        "j_47_48",
        "j_48_5",
        "j_5_55",
        "mmd_47_48",
        "mmd_48_5",
        "mmd_code_47_48",
        "mmd_code_48_5",
        "c_47",
        "c_48",
        "c_5",
        "c_55",
    ):
        numbers[k] = api_score(k)
    numbers.update(
        {
            "switch": open_score("base_label80"),
            "merge": open_score("mean_sum"),
            "alt": open_score("base_label80", "alternating"),
            "same": open_score("identical", "switch", "rerun", "q9"),
            "coding": change("function", "48_5"),
            "codingpre": change("function", "47_48"),
            "codingpost": change("function", "5_55"),
            "lead": change("function", "target_minus_later"),
            "codeopening": change("mmd_code", "earlier_minus_target"),
            "closed": change("closed_function", "48_5"),
            "refusal": change("favorable", "48_5"),
            "order1": interval(gaps["function", "initial", "1"]),
            "order2": interval(gaps["function", "initial", "2"]),
            "codeoff": change("function", "disabled", "matched24"),
            "codeon": change("function", "adaptive", "matched24"),
            "codeoffon": change("function", "disabled_minus_adaptive", "matched24"),
            "align": api_score("alignment", "matched24"),
            "codeloss": tuple(
                -x
                for x in (
                    change("function", "earlier_minus_target")[i] for i in (0, 2, 1)
                )
            ),
        }
    )
    width = index(shift + "length_sensitivity.csv", "width scope measure")
    controls_extra = index(shift + "paired_checks.csv", "sample quantity")
    checks = index(shift + "marker_checks.csv", "model")
    guard = index(code + "cut_summary.csv", "model")
    audit = rows(code + "review_sample.csv")
    assert sum(int(r["sample"]) for r in audit) == 64
    assert all(r["disagree"] == r["ambiguous"] == "0" for r in audit)
    assert (
        sum(int(r["both_yes" if r["parser"] == "0" else "both_no"]) for r in audit) == 2
    )
    assert [checks[v,]["short_solve"] for v in ("47", "48")] == ["270", "4"]
    assert checks["47",]["early_short"] == "264"
    assert all(r["heading_second"] == "0" for r in checks.values())
    assert sum(int(g["suspect_prefix"]) for g in guard.values()) == 8
    assert [int(guard[v,]["after_flag"]) for v in ("48", "5")] == [377, 315]
    for key, source in (
        ("pairedmerge", "merge_minus_student"),
        ("dropfour", "merge_minus_student_omit_q4"),
    ):
        numbers[key] = interval(controls_extra["new", source])
    for v in ("q2", "q4", "q9"):
        numbers["parent" + v] = open_score("base_label80", size=v)
    numbers["jointcode"] = api_score("e_mmd_code")
    numbers["jointloss"] = change("function", "target_minus_flanks")

    def win(k, sub, q):
        return width[str(k), sub, q]

    table(
        "lengths",
        [
            [
                w,
                value(v[0]),
                ci(v),
                sub["n"],
                value(sub["mean"]),
                long["n"],
                value(long["mean"]),
                value(win(w, "complete_code", "mmd_middle")["mean"]),
                value(win(w, "complete_code", "mmd_right")["mean"]),
            ]
            for w in (32, 64, 128)
            for v in [interval(win(w, "all", "excess"))]
            for sub in [win(w, "complete", "excess")]
            for long in [win(w, "complete_code", "mmd_left")]
        ],
    )
    table(
        "parser",
        [
            [
                VERSIONS[v],
                a["capped_missing"],
                a["have_def"],
                a["lack_return"],
                r["capped_extracted"],
                r["suspect_prefix"],
                r["after_flag"],
            ]
            for v in ("47", "48", "5", "55")
            for a in [checks[v,]]
            for r in [guard[v,]]
        ],
    )
    for name in ("initial", "first_reduction", "limit_reduction"):
        assert [
            experiments["function", name, "both"][k] for k in ("mean", "low", "high")
        ] == ["3.125000000000", "0.000000000000", "9.375000000000"]
        assert experiments["function", name, "both"]["k"] == "3"
    assert (
        sum(
            observed2(v, n, p, "cap")
            for v in ("47", "48", "5", "55")
            for n, p in configurations
        )
        == 190
    )
    assert int(pairs["function", "initial"]["positive"]) == 2
    assert float(pairs["function", "initial"]["two_sided_symmetry_p"]) == 0.5
    for key, name in (
        ("strictnew", "initial"),
        ("firststrict", "first_reduction"),
        ("limitstrict", "limit_reduction"),
    ):
        numbers[key] = interval(experiments["closed_function", name, "both"])
    numbers["panelchange"] = interval(diff["function", "discovery_minus_heldout"])
    table(
        "heldout",
        [
            [
                r"\addlinespace[4pt]" + VERSIONS[v]
                if n == "512" and arm == "standard"
                else "",
                format(int(n), ","),
                "Standard" if arm == "standard" else "Code first",
                observed2(v, n, arm, "function", "1"),
                observed2(v, n, arm, "function", "2"),
                *(
                    observed2(v, n, arm, k)
                    for k in ("function", "closed_function", "cap", "def128")
                ),
                show(float(fresh[v, n, arm, "both", "output"]["mean"]), 1),
            ]
            for v in ("47", "48", "5", "55")
            for n, arm in configurations
        ],
    )
    effect = index(code + "reader_comparisons.csv", "panel cap request measure")
    excluded = index(code + "reader_exclusions.csv", "panel model cap request")
    for k, panel, metric in (
        ("extraone", "discovery", "penalty_48_5"),
        ("extratwo", "heldout", "penalty_48_5"),
        ("testexcess", "heldout", "primary_excess"),
    ):
        numbers[k] = triple(effect[panel, "512", "standard", metric])

    def add(p, m, k):
        return int(excluded[p, m, "512", "standard"][k])

    assert [
        add(p, v, "excluded") for p in ("discovery", "heldout") for v in ("48", "5")
    ] == [20, 141, 3, 18]
    assert all(
        add("heldout", v, "excluded") == add("heldout", v, "excluded_capped")
        for v in ("48", "5")
    )
    assert sum(add("heldout", v, "both") for v in ("48", "5")) == 20
    assert [
        observed2(v, "512", "standard", "function") for v in ("47", "48", "5", "55")
    ] == [96, 96, 93, 86]
    assert all(sum(int(x[k]) for x in audit) == 0 for k in ("ambiguous", "disagree"))
    numbers["cdip"] = interval(controls_extra["api", "c_48_5"])
    numbers["othermerge"] = interval(
        controls_extra["repeat", "merge_minus_student_omit_q2"]
    )
    numbers["altnew"] = open_score("norm80_label80", "alternating", "new", "q2")
    numbers["altrepeat"] = open_score("base_label80", "alternating", "repeat", "q2")
    # Derive the per-specification differences between readers from paired cells.
    for stage, losses in (
        ("discovery", ["21.88", "41.15"]),
        ("heldout", ["10.42", "20.83"]),
    ):
        entries = rows(code + stage + "_items.csv")
        for j in range(2):
            by_version = {}
            for version in ("48", "5"):
                block = [
                    q
                    for q in entries
                    if q["limit"] == "512"
                    and q["request"] == "standard"
                    and q["model"] == version
                    and int(q["spec"]) == j
                ]
                by_version[version] = sum(
                    int(q["function"]) - int(q["closed_function"]) for q in block
                )
            assert (
                show(100 * (by_version["5"] - by_version["48"]) / len(block))
                == losses[j]
            )
    assert [
        int(pairs[x, "initial"][k])
        for x in ("function", "closed_function")
        for k in ("positive", "negative")
    ] == [2, 0, 15, 1]
    by_position = index(shift + "placement.csv", "spec1 spec2 measure")

    def pos(label, group=("all", "all")):
        q = by_position[*group, label]
        assert int(q["n"]) == (96 if group[0] == "all" else 24)
        return interval(q)

    for key, study in (
        ("code_excess", "jointcode"),
        ("earlier_minus_selected", "codeopening"),
        ("task_excess", "excess"),
        ("extraction_loss", "coding"),
    ):
        assert all(
            abs(u - v) < 1e-8 for u, v in zip(pos(key), numbers[study], strict=True)
        )
    for key, kind in (("within", "within_term"), ("across", "cross_term")):
        numbers[key] = pos(kind)
    order = ("before", "after")
    for key, kind in (
        ("matchcode", "code_excess"),
        ("matchearlier", "earlier_minus_selected"),
        ("matchloss", "extraction_loss"),
        ("matche", "task_excess"),
    ):
        numbers[key] = pos(kind, order)
    assert all(pos("task_excess", (a, b))[0] < 0 for a in order for b in order)
    q = interval(diff["def128", "discovery_minus_heldout"])
    numbers["growth"] = (-q[0], -q[2], -q[1])
    assert [
        (
            add(p, "5", "excluded_unclosed") - add(p, "48", "excluded_unclosed"),
            add(p, "5", "excluded") - add(p, "48", "excluded"),
        )
        for p in ("discovery", "heldout")
    ] == [(119, 121), (14, 15)]
    for p, expected in (
        ("discovery", (28, 28, 289, 356)),
        ("heldout", (28, 28, 65, 68)),
    ):
        records = [
            r
            for r in rows(code + p + "_items.csv")
            if (r["model"], r["limit"], r["request"]) == ("5", "512", "standard")
        ]
        actual = []
        for tag in ("1", "0"):
            selected = [r for r in records if r["def128"] == tag]
            actual.extend([sum(int(r["function"]) for r in selected), len(selected)])
        assert tuple(actual) == expected
    assert [z[2] for z in trial] == [
        [28, 93, 75],
        [96, 96, 93],
        [30, 96, 96],
        [96, 96, 96],
    ]
    flagged = index(code + "step_comparisons.csv", "panel measure statistic comparison")
    order_comparisons = rows(code + "step_order.csv")
    comparisons = csvkey(order_comparisons, "measure first second")
    assert len(comparisons) == 30
    edges_five = {a + "_" + b for a, b in PAIRS}
    max_sets = {metric: edges_five.copy() for metric in ("j", "mmd_code", "function")}
    for q in order_comparisons:
        assert (int(q["n"]), int(q["k"]), int(q["draws"])) == (96, 30, 500000)
        _, lo, hi = interval(q)
        if lo > 0:
            max_sets[q["measure"]].discard(q["second"])
        if hi < 0:
            max_sets[q["measure"]].discard(q["first"])
    assert max_sets == {
        "j": {"47_48"},
        "mmd_code": {"46_47", "47_48"},
        "function": {"48_5", "5_55"},
    }
    numbers["mcoding"] = interval(comparisons["mmd_code", "47_48", "48_5"])
    numbers["mdrops"] = interval(comparisons["function", "48_5", "5_55"])
    q = interval(comparisons["function", "47_48", "48_5"])
    numbers["mextract"] = (-q[0], -q[2], -q[1])

    def flag(p, k, e, t="loss"):
        r = flagged[p, k, t, e]
        assert int(r["n"]) == (96 if p == "discovery" else 48)
        return interval(r)

    contrast_rows = []
    for p, panel in (("discovery", "First"), ("heldout", "Held out")):
        for key, name in (
            ("def128", "Early"),
            ("function", "Function"),
            ("closed_function", "Strict"),
        ):
            label = panel
            if p == "heldout" and key == "def128":
                label = r"\addlinespace[3pt]" + label
            updates = [flag(p, key, v)[0] for v in ("47_48", "48_5", "5_55")]
            first, mid, last = updates
            assert abs(mid - float(diff[key, p]["mean"])) < 1e-8
            contrasts = [
                flag(p, key, c) for c in ("middle_minus_earlier", "middle_minus_later")
            ]
            assert (
                abs(mid - first - contrasts[0][0]) < 1e-8
                and abs(mid - last - contrasts[1][0]) < 1e-8
            )
            contrast_rows.append(
                [
                    label,
                    name,
                    *(value(t) for t in updates),
                    *(value(q[0]) + " " + ci(q) for q in contrasts),
                ]
            )
        for k, tag in (("strict", "strict"), ("penalty", "penalty")):
            numbers[tag + ("initial" if p == "discovery" else "transfer")] = triple(
                effect[p, "512", "standard", k + "_excess"]
            )
    table("adjacent", contrast_rows)
    for key, tag in [("def256", "dshort"), ("def512", "dlong")]:
        for panel, suffix in (("discovery", "first"), ("heldout", "held")):
            numbers[tag + suffix] = flag(panel, key, "48_5")
    for key, tag in [
        ("def128", "binmarker"),
        ("function", "binfunc"),
        ("closed_function", "binstrict"),
    ]:
        for field, suffix in [
            ("47_48", "early"),
            ("48_5", "mid"),
            ("5_55", "late"),
            ("middle_excess", "excess"),
        ]:
            numbers[tag + suffix] = flag("discovery", key, field, "binary_mmd")
    links = [
        r"\newcommand{\study}{" + base + "}",
        r"\newcommand{\sourcefile}{" + filebase + "}",
        r"\newcommand{\protocol}{"
        + root
        + "/blob/"
        + FROZEN
        + "/experiments/shift/protocol.md}",
        r"\newcommand{\revision}{" + rev[:9] + "}",
    ]
    for k, vals in numbers.items():
        links.append(
            r"\expandafter\def\csname ob" + k + r"\endcsname{" + value(vals[0]) + "}"
        )
        links.append(
            r"\expandafter\def\csname ob" + k + r"ci\endcsname{" + ci(vals) + "}"
        )
    (OUT / "values.tex").write_text("\n".join(links) + "\n")
    (OUT / "inputs.json").write_text(
        json.dumps({"revision": rev, "sha256": files}, indent=2, sort_keys=True) + "\n"
    )
    render(ROOT, OUT)
    print(
        "Verified data at", rev, len(files), "source files", len(numbers), "estimates"
    )


if __name__ == "__main__":
    build(
        Path(sys.argv[1]).resolve()
        if len(sys.argv) > 1
        else ROOT.parents[1] / "openbench"
    )
