"""Build a text and data companion to every figure, in reading order."""

import csv
import gzip
import json
from collections import defaultdict

from calibration_tables import GITHUB
from evidence_figures import QWEN, ROLES, SIZES, fmt
from figures import NAMES, RECIPES, paired
from replication_tables import NAMES as DN_NAMES
from replication_tables import PRIMARY
from seed_tables import ALTERNATIVES, REFS, SUBSETS


def estimate(r, k="mean", prefix="", precision=2):
    return (
        fmt(r[k], precision, True)
        + " ["
        + ", ".join(fmt(r[prefix + s], precision) for s in ("low", "high"))
        + "]"
    )


def read(p):
    with gzip.open(p, "rt") if p.suffix == ".gz" else p.open() as f:
        return list(csv.DictReader(f))


def guide(ob, out, rev, matrices):
    root = ob / "experiments"
    short = "evidence/results/"
    route = "evidence/routing/results/"
    rep = "replication/results/"
    bud = "evidence/budgets/results/"
    transfer = "transfer/results/"
    pilot = "fusion/results/4b/"
    body = [
        "# OpenBench figure guide",
        "[Read the paper](../paper.pdf) · [Reproduction instructions](../README.md)",
        (
            "This guide gives the plotted values in reading order. Column labels describe the direction of each difference. "
            "Intervals in brackets are paired 95% intervals unless a different level is given. They describe variation across problems for fixed models. "
            "MOPD denotes multi-teacher on-policy distillation. Mixed RL is reinforcement learning on several tasks. "
            "B denotes billions of parameters. All differences use the underlying estimates before rounding."
        ),
    ]
    seen = []

    def item(name, title, summary, header, values, files):
        seen.append(name)
        labels = header.split("|")
        lines = [
            "| " + " | ".join(labels) + " |",
            "| " + " | ".join(["---"] * len(labels)) + " |",
        ]
        for row in values:
            assert len(row) == len(labels) and all(
                str(x).strip() and "|" not in str(x) for x in row
            )
            lines.append("| " + " | ".join(map(str, row)) + " |")
        assert len(lines) > 2
        links = [f"[Figure PDF]({name}.pdf)"]
        for j, source in enumerate(files):
            assert (root / source).is_file()
            label = "Source data" if len(files) == 1 else f"Source {j + 1}"
            links.append(f"[{label}]({GITHUB}/blob/{rev}/experiments/{source})")
        heading = (
            "Additional pilot detail" if name == "pilot" else f"Figure {len(seen)}"
        )
        body.extend(
            [
                f"## {heading}. {title}",
                summary,
                "\n".join(lines),
                " · ".join(links),
            ]
        )

    def table(file, keys):
        data = read(root / file)
        index = {tuple(r[k] for k in keys.split()): r for r in data}
        assert len(data) == len(index)
        return index

    levels_file = rep + "levels.csv"
    levels = table(levels_file, "panel size model")
    cells = [
        [
            name,
            *(
                fmt(levels["new", size, model]["rewrite"], 2)
                for model in ("mean", "label80", "sum")
            ),
        ]
        for size, name in (
            ("q2", "2B"),
            ("q4", "4B"),
            ("q9", "9B"),
            ("pooled", "Pooled"),
        )
    ]
    item(
        "merge_rank",
        "A student lies between two merges of its teachers",
        "For each Qwen3.5 size, the 80-update student used ordinary distillation weights. Mean averages the three specialists. Sum adds their three changes to the parent. "
        "The rewrite score is similarity to the instruction specialist minus average similarity to the math and code specialists, multiplied by 100. "
        "Each row shows points for the same 96 situations. The pooled row weights sizes equally. The student ranks second at every size. Figure 4 gives intervals on the gaps.",
        "Size|Mean|Student|Sum",
        cells,
        [levels_file, rep + "comparisons.csv"],
    )
    cells = []
    means = {}
    for panel, title, digits in [("A", "A. Specialists", 2), ("B", "B. 4B change", 3)]:
        means[panel] = fmt(
            sum(matrices[panel][j, j] for j in range(3)) / 3, digits, True
        )
        for i, task in enumerate(["Solve", "Program", "Rewrite"]):
            cells.append(
                [title, task, *(fmt(x, digits, True) for x in matrices[panel][i])]
            )
    item(
        "openings",
        "Switch the task while holding the facts fixed",
        "The 8B student minus mixed RL, in points on 48 situations. In panel A the three columns use the math, code and instruction specialists. "
        "In B they use the 4B student’s change from mixed RL on solving, programming and rewriting. "
        "The diagonal pairs each task with its intended reference. "
        f"The three paired values average to {means['A']} in A and {means['B']} in B.",
        "Reference|8B task|Math or Solve|Code or Program|Instructions or Rewrite",
        cells,
        [route + "kernels.csv.gz", route + "comparisons.csv"],
    )
    refs = route + "reference.csv"
    sources = table(refs, "left right reference")
    cells = []
    for g, other in [("q4", "Qwen3 8B"), ("q8", "Qwen3 4B")]:
        k = g + "_mopd", g + "_mix"
        a = sources[*k, "other_size"]
        b = sources[*k, "external"]
        for name, r, h in [
            ("Own", a, "same_"),
            (other, a, "substitute_"),
            ("SmolLM3 3B", b, "substitute_"),
        ]:
            cells.append(["Qwen3 " + SIZES[g], name, estimate(r, h + "mean", h)])
    item(
        "rewrite",
        "Replace the specialists",
        "For 48 situations, compare student and mixed-RL openings on rewrites. Own uses the specialists that trained the student. "
        "The score subtracts mean similarity to math and code specialists from similarity to the instruction specialist and multiplies by 100. Replacing the specialists shrinks the gap for both target pairs.",
        "Pair|Reference specialists|Student minus mixed RL",
        cells,
        [refs],
    )
    comparison = rep + "comparisons.csv"
    rows = table(comparison, "panel size left right")
    cells = []
    for a, b in PRIMARY:
        r = rows["new", "pooled", a, b]
        cells.append(
            [
                DN_NAMES[b],
                estimate(r, "rewrite", "primary_"),
                *(
                    fmt(rows["new", s, a, b]["rewrite"], 2, True)
                    for s in ("q2", "q4", "q9")
                ),
                "Yes" if r["passed"] == "True" else "No",
            ]
        )
    item(
        "weighting",
        "Hold the teachers fixed across training rules",
        "Compare the Label student with its parent, two weight combinations and domain-normalized distillation (DN) at 80 updates. "
        "Positive gaps favor Label on relative agreement with the instruction specialist. Pooled results weight sizes equally and use adjusted 98.75% intervals over 96 situations. "
        "The rule also checks the signs by size, instruction and draw block.",
        "Alternative|Label minus alternative, points|2B|4B|9B|Meets rule",
        cells,
        [comparison, rep + "teacher_checks.csv"],
    )
    file = "weighting/results/projections.csv"
    slopes = table(file, "cap reference contrast size")
    cells = []
    for k, alt in ALTERNATIVES.items():
        for s, ref in REFS.items():
            r = slopes["16384", s, k, "pooled"]
            cells.append([alt, ref, estimate(r, "estimate", "adjusted_")])
    item(
        "seeds",
        "Do the same questions improve across training runs?",
        "Public evaluations by Li et al. on 1,243 questions, with benchmark means removed. "
        "The slope is DN minus the listed alternative in percentage points per standard deviation of the reference change. "
        "References average DN minus Label over two other training seeds. Common fixes math, code and instruction weights at 2, 1 and 0.25. Initial keeps the first batch’s weights for each size. Intervals adjust for the six comparisons. "
        "The same-size slope is positive against Label. Neither reference separates DN from both fixed alternatives.",
        "Alternative|Reference|Slope with 99.17% interval",
        cells,
        [file],
    )
    file = "weighting/results/subsamples.csv"
    subs = table(file, "questions reference size comparison")
    cells = []
    for k, title in SUBSETS.items():
        cells.append(
            [
                title.replace(">", "above"),
                *(
                    fmt(subs[n, s, "pooled", k]["percent"], 1)
                    for s in REFS
                    for n in ("150", "1243")
                ),
            ]
        )
    item(
        "subsamples",
        "More questions and the ordering of the training rules",
        "Percent of 5,000 paired selections with a positive slope. Sizes are weighted equally. "
        "Each target has four draws per question. The reference uses the remaining positions. Rerun repeats Label with the same training seed. Above all three requires positive pooled slopes for DN against Label, Common and Initial in the same selection. "
        "With same-size references, more questions stabilize both DN and Common against Label. DN versus Common stays close to an even split. "
        "The rows are conditional on the published questions and responses. The percentages are not estimates of statistical power.",
        "Ordering|Same size, 150|Same size, 1,243|Other sizes, 150|Other sizes, 1,243",
        cells,
        [file],
    )
    pairs = [(g + "_mopd", g + "_mix") for g in QWEN] + [("ol_dpo", "ol_sft")]
    tags = ["4B", "8B", "9B", "Olmo"]
    profiles = table(short + "profile.csv", "left right")
    levels = table(short + "levels.csv", "model panel subset")
    cells = []
    for (a, b), tag in zip(pairs, tags, strict=True):
        cells.append(
            [
                tag + (" DPO − SFT" if tag == "Olmo" else " MOPD − mixed RL"),
                *(fmt(levels[k, "test", "all"]["invalid"]) for k in (a, b)),
                estimate(profiles[a, b]),
            ]
        )
    item(
        "separation",
        "A score learned at 4B changes sign at 8B",
        "For 192 problems on 24 test templates, the first three rows subtract mixed RL from MOPD. The Olmo row subtracts supervised fine-tuning (SFT) from direct preference optimization (DPO). "
        "An invalid reply received zero on each component of the score. "
        "The Olmo comparison passes the rule despite having no MOPD step.",
        "Pair|Invalid first (%)|Invalid second (%)|Gap in points",
        cells,
        [short + "profile.csv", short + "levels.csv"],
    )
    components = table(short + "components.csv", "left right signal")
    reference = json.loads((root / short / "direction.json").read_text())
    cells = [
        ["4B discovery", *(fmt(100 * v, 2, True) for v in reference["difference"])]
    ]
    for (a, b), tag in zip(pairs[:3], tags[:3], strict=True):
        cells.append(
            [
                tag + " test",
                *(estimate(components[a, b, s]) for s in reference["features"]),
            ]
        )
    item(
        "signals",
        "Which component reversed?",
        "MOPD minus mixed RL in points. The observed suggestion-following gap was negative at 4B and positive at 8B. Invalid replies score zero. Discovery used 12 templates and the test used 24 different templates.",
        "Pair|Evidence tracking|Selective uncertainty|Suggestion following",
        cells,
        [short + "direction.json", short + "components.csv"],
    )
    file = short + "teacher_comparisons.csv"
    cells = []
    for r in read(root / file):
        g, role = r["right"].split("_")
        cells.append(
            [SIZES[g], ROLES[role], estimate(r), estimate(r, "excess", "excess_")]
        )
    item(
        "teachers",
        "Distances to the teachers’ choices",
        "For 24 templates, a positive matched advantage means the student is closer to its teachers than the alternative. Excess subtracts the advantage after shifting the teachers’ questions. "
        "Both are in distance points. Only the 9B comparison with its parent met all criteria.",
        "Size|Alternative|Matched advantage|Excess over shift",
        cells,
        [file],
    )
    file = "evidence/drafts/results/summary.csv"
    data = table(file, "reader")
    cells = []
    for g in (*QWEN, "tu", "ol"):
        for m in ("mix", "mopd") if g in QWEN else ("sft", "dpo", "rlvr"):
            r = data[g + "_" + m,]
            label = SIZES[g] if g in QWEN else {"tu": "Tülu", "ol": "Olmo"}[g]
            cells.append(
                [
                    label + " " + ROLES[m],
                    *(
                        fmt(r[k])
                        for k in (
                            "direct",
                            "key",
                            "own",
                            "matched",
                            "swapped",
                            "influence",
                        )
                    ),
                ]
            )
    item(
        "calculations",
        "When the reader sees someone’s calculation",
        "On 96 problems, the first five columns of numbers show tracking in points. Key is a supplied solution and Own is the reader’s own draft. "
        "Matched and Swapped average across writers. Influence is half their difference. A swapped draft concerns the other record.",
        "Reader|Direct|Key|Own|Matched|Swapped|Influence",
        cells,
        [file],
    )
    file = "evidence/choices/results/contrasts.csv"
    data = table(file, "left right interface")
    cells = []
    for (a, b), tag in zip(pairs, tags, strict=True):
        for k, label in (("original", "Free"), ("restricted", "One letter")):
            r = data[a, b, k]
            cells.append(
                [
                    tag,
                    label,
                    estimate(r, "score", "score_"),
                    estimate(r, "influence", "influence_"),
                ]
            )
    item(
        "interface",
        "Require a valid letter",
        "The same 96 problems from 24 templates use either unconstrained responses up to 24 tokens or one of three permitted letters. Scores subtract mixed RL from MOPD (DPO minus SFT for Olmo). "
        "Influence reverses those subtractions. All gaps are in points.",
        "Pair|Allowed output|Score gap|Influence gap",
        cells,
        [file],
    )
    length = bud + "contrasts.csv"
    data = table(length, "left right arm")
    cells = []
    for a, b, tag in [
        ("exact", "scale", "1.5B L1-Exact minus DeepScaleR"),
        ("large", "r1l", "7B L1-Exact minus R1-D"),
        ("scale", "r1s", "1.5B DeepScaleR minus R1-D"),
    ]:
        cells.append(
            [
                tag,
                *(
                    estimate(data[a, b, k], precision=1)
                    for k in ("literal", "paraphrase")
                ),
            ]
        )
    item(
        "budgets",
        "Reword the request for a token budget",
        "Differences in the score for stopping near the requested length, after subtracting the identifier control. On 24 paired templates the lower 95% bound must exceed ten points. "
        "R1-D refers to the corresponding DeepSeek-R1 distilled model. For 1.5B L1-Exact versus DeepScaleR the estimated gain reverses sign on a paraphrase.",
        "Comparison|Original (points)|Paraphrase (points)",
        cells,
        [length],
    )
    file = bud + "counts.csv.gz"
    groups = defaultdict(list)
    for r in read(root / file):
        groups[r["model"], r["arm"], int(r["target"])].append(r)
    cells = []
    for model, title in (("scale", "DeepScaleR"), ("exact", "L1-Exact")):
        for arm, condition in (("label", "Identifier"), ("literal", "Length")):
            for t in (512, 1536):
                block = groups[model, arm, t]
                assert len(block) == 96
                ends = [int(r["output_tokens"]) for r in block if int(r["stopped"])]
                cells.append(
                    [
                        title,
                        condition,
                        f"{t:,}",
                        *(
                            fmt(100 * sum(v <= n for v in ends) / 96)
                            for n in (512, 1024, 1536, 2048, 2560)
                        ),
                    ]
                )
    item(
        "stopping",
        "Cumulative normal stops at 1.5B",
        "Percent of 96 replies per condition that have ended normally by each token count. The actual limit is 2,560 throughout. "
        "Capped replies stay in the denominator. The requested number separates the L1-Exact curves more strongly as a length request than as an identifier.",
        "Model|Use of number|Number|512|1,024|1,536|2,048|2,560",
        cells,
        [file],
    )
    file = pilot + "comparisons.csv"
    pair = table(file, "left right metric")["MOPD", "Mix", "cost"]
    base = table(pilot + "costs_pp.csv", "model")
    cells = [
        [
            "4B pilot (24)",
            fmt(base["MOPD",]["cost"]),
            fmt(base["Mix",]["cost"]),
            fmt(pair["mean_pp"], 1, True)
            + " ["
            + fmt(pair["low_pp"])
            + ", "
            + fmt(pair["high_pp"])
            + "]",
        ]
    ]
    gaps = table(transfer + "contrasts.csv", "series left right limit")
    levels = table(transfer + "levels.csv", "series model limit")
    for series, g, title in [
        ("pilot", "q4", "4B repeat (24)"),
        *(("fresh", g, SIZES[g] + " new (150)") for g in QWEN),
    ]:
        a, b = g + "_mopd", g + "_mix"
        cells.append(
            [
                title,
                *(fmt(levels[series, m, "1024"]["cost"]) for m in (a, b)),
                estimate(gaps[series, a, b, "1024"], precision=1),
            ]
        )
    item(
        "transfer",
        "Report cost on the pilot and new questions",
        "Accuracy loss from requiring a report, in percentage points. A positive gap means a larger loss for the student. Only 8B passed on new problems. The estimate must reach the five-point threshold, its lower bound must exceed zero and the stability checks must pass.",
        "Panel (questions)|MOPD|Mixed RL|Gap",
        cells,
        [
            file,
            pilot + "costs_pp.csv",
            transfer + "contrasts.csv",
            transfer + "levels.csv",
        ],
    )
    file = transfer + "screen.csv"
    by_wording = transfer + "parser_contrasts.csv"
    bands = table(by_wording, "left right wording limit metric")
    cells = []
    for r in read(root / file):
        if r["group"] != "target":
            continue
        row = [SIZES[r["left"][:2]]]
        for word in ("A", "B"):
            dist = bands[r["left"], r["right"], word, "1024", "correct"]
            assert abs(float(r[word.lower()]) - float(dist["mean"])) < 1e-5
            row.append(estimate(dist, precision=1))
        row.extend(fmt(r[k], 1, True) for k in ("long_a", "long_b", "first", "last"))
        cells.append(row)
    item(
        "contrast",
        "Wording and the output deadline",
        "Student minus mixed RL report cost in percentage points on 150 problems. A is the original instruction and B rewords it. The gap at 4B changes sign across the wordings. "
        "The plot shows the 1,024-token estimates and paired 95% intervals. The last columns pool wordings at 1,024 tokens for each half of the six draws.",
        "Size|A at 1,024|B at 1,024|A at 2,048|B at 2,048|Draws 1–3|Draws 4–6",
        cells,
        [file, by_wording],
    )
    file = transfer + "location_totals.csv"
    data = table(file, "model form limit")
    cells = []
    for g in QWEN:
        for role in ("mix", "mopd"):
            m = g + "_" + role
            cells.append(
                [
                    SIZES[g] + " " + ROLES[role],
                    *(
                        fmt(int(data[m, a, "1024"][k]) * 100 / 900)
                        for k in ("strict", "anywhere")
                        for a in ("original", "moved")
                    ),
                ]
            )
    item(
        "order",
        "Where the correct label appeared",
        "Percent correct for 150 problems with six draws per condition and a 1,024-token deadline. In each column pair, R puts the result rule first and P puts the report rule first. "
        "In fresh samples, many more 4B responses ended with the correct label when the report rule came first. At 8B fewer correct labels appeared anywhere.",
        "Model|Last line R|Last line P|Anywhere R|Anywhere P",
        cells,
        [file],
    )
    file = "fusion/published/contrasts.csv"
    cells = [
        [
            r["model"],
            *(fmt(r[k], 2, True) for k in ("aime25", "aime26", "ifeval", "ifbench")),
        ]
        for r in read(root / file)
        if r["left"] == "MOPD" and r["right"] == "TA"
    ]
    item(
        "profiles",
        "Published benchmark comparisons",
        "MOPD minus task arithmetic in percentage points. The signs for both mathematics and instruction-following scores reverse at 30B-A3B. Wu et al. report the two smaller sizes, Ma et al. the 30B-A3B model.",
        "Checkpoint|AIME 2025|AIME 2026|IFEval|IFBench",
        cells,
        [file],
    )
    file = pilot + "wording_effects.csv"
    data = table(file, "model metric")
    cells = [
        [
            NAMES[m],
            *(
                fmt(100 * int(data[m, t][k]) / int(data[m, t]["n"]))
                for t in ("compliance", "correct")
                for k in ("direct", "explicit")
            ),
        ]
        for m in RECIPES
    ]
    gap_file = pilot + "wording_gaps.csv"
    comparisons = table(gap_file, "left right metric variant")
    gaps = [
        fmt(comparisons["MOPD", "Mix", metric, version]["mean_pp"], 1, True)
        for metric in ("compliance", "correct")
        for version in ("direct", "explicit")
    ]
    item(
        "wording",
        "Direct and explicit requests for one line",
        "Percent of 144 trials per condition. "
        f"From Direct to Explicit, MOPD minus mixed RL changes from {gaps[0]} to {gaps[1]} percentage points for compliance and from {gaps[2]} to {gaps[3]} for accuracy.",
        "Model|Compliance direct|Compliance explicit|Accuracy direct|Accuracy explicit",
        cells,
        [file, gap_file],
    )
    file = pilot + "item_counts.csv"
    values = table(file, "model form id")
    items = sorted({q[2] for q in values})
    cells = []
    for m in RECIPES:
        plain = [int(values[m, "plain", i]["primary"]) for i in items]
        report = [int(values[m, "footer", i]["primary"]) for i in items]
        scores = paired([(x - y) / 6 for x, y in zip(plain, report, strict=True)])
        cells.append(
            [
                NAMES[m],
                fmt(100 * sum(plain) / 144),
                fmt(100 * sum(report) / 144),
                fmt(scores[0]) + " [" + fmt(scores[1]) + ", " + fmt(scores[2]) + "]",
            ]
        )
    item(
        "pilot",
        "Accuracy in the original reporting pilot",
        "The separate figure gives the rates underlying the first reporting comparison. The 24 science problems have six draws per condition. "
        "The MOPD loss exceeds the mixed RL loss by 11.1 percentage points [1.4, 21.5].",
        "Model|Plain (%)|Report (%)|Loss in percentage points",
        cells,
        [file, pilot + "comparisons.csv"],
    )
    assert set(seen) == {p.stem for p in out.glob("*.pdf")}
    (out / "figures.md").write_text("\n\n".join(body) + "\n", encoding="utf-8")
