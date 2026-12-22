"""Data for the block-selection analysis and its vector figures."""

from figures import block_choice, instruction_effect, reader_replay, scope_effect


def build(
    *,
    out,
    index,
    doc,
    read,
    rows,
    show,
    value,
    ci,
    describe,
    interval,
    table,
    title,
    guide,
    link,
):
    base = "confirm/results/"
    scores = index(base + "selection_contrasts.csv", "panel rule minus")
    counts = index(base + "selection_counts.csv", "panel model")
    stress = index(base + "stress_intervals.csv", "condition measure")
    sc = index(base + "stress_counts.csv", "condition model")
    distances = index(base + "reader_order.csv", "panel rule left right")
    readers = index(base + "reader_steps.csv", "panel limit request rule stat step")
    level = index(base + "reader_counts.csv", "panel limit request model")
    for x in ("readers", "selection", "stress"):
        read("confirm/" + x + ".md")
        read("confirm/" + x + ".py")
    for x in ("reader", "selection", "stress"):
        doc(base + x + "_inputs.json")
    decisions = doc(base + "stress_decision.json")
    assert len(decisions) == 4 and all(decisions.values())
    assert len(scores) == 63 and len(distances) == 36 and len(stress) == 45
    assert sum(q["k"] == "3" for q in stress.values()) == 3
    assert all(int(q["k"]) == 63 and int(q["draws"]) == 200000 for q in scores.values())
    assert all(
        int(q["k"]) == 36 and int(q["draws"]) == 200000 for q in distances.values()
    )

    def adj(r):
        return interval(r, ("mean", "adjusted_low", "adjusted_high"))

    def stat(arm, k="H"):
        return interval(stress[arm, k])

    def level_count(key, v, field):
        return int(sc[key, v][field])

    def test(p, a, b="none", *, wide=False):
        return (adj if wide else interval)(scores[p, a, b])

    summary = {}
    first, last, h = (stat("opposite", t) for t in ("first_gap", "last_gap", "H"))
    assert first[1] > 0 and last[2] < 0 and h[1] > 0
    n_first = [level_count("opposite", v, "first") for v in ("48", "5")]
    n_last = [level_count("opposite", v, "last") for v in ("48", "5")]
    assert (n_first, n_last) == ([352, 160], [98, 143])
    main = [
        ("First", *n_first, first),
        ("Last", *n_last, last),
        ("First minus last", n_first[0] - n_last[0], n_first[1] - n_last[1], h),
    ]
    title(1, "The same replies, scored by block position")
    guide.extend(
        [
            "Opus 4.8 minus Opus 5, in percentage points. A positive number means more successes at 4.8. A success requires an accepted function in the selected complete Python or unlabeled block. Each release has 384 responses to the same 96 problems. These replies used the opposite placement of each instruction. Each interval uses 20,000 paired whole-problem bootstrap draws with tail area 0.025/3.",
            "",
            "| Block | Opus 4.8 | Opus 5 | Difference [98.33% interval] |",
            "|---|---:|---:|---:|",
        ]
    )
    for label, a, b, q in main:
        assert abs(q[0] - 100 * (a - b) / 384) < 1e-8
        guide.append(f"| {label} | {a} | {b} | {describe(q)} |")
    block_choice(out, main)
    link(base + "stress_counts.csv", "Counts")
    link(base + "stress_intervals.csv", "Paired intervals")
    link(base + "stress_decision.json", "Three decisions")
    summary.update(flipfirst=first, fliplast=last, fliph=h)

    title(3, "How the reported 4.8-to-5 gap changes with the reader")
    guide.extend(
        [
            "Each cell gives the percentage point gap (4.8 minus 5) with a pointwise 95% interval. All three panels use standard requests at 512 tokens. Each release contributed 384, 96 and 384 coding replies, respectively. The final column uses the assigned positions. These intervals use 200,000 draws. Figures 5, 7 and 9 use the original 20,000 draws, which can change a percentile endpoint without changing the estimate. The last two rows change only the selection within an identical list of eligible complete blocks.",
            "",
            "| Rule | Initial | Transfer | Matched, assigned |",
            "|---|---:|---:|---:|",
        ]
    )
    panels = (("first", "Initial"), ("transfer", "Transfer"), ("matched", "Matched"))
    values = []
    for label, key in (
        ("Function", "function"),
        ("Any complete", "strict"),
        ("CommonMark", "commonmark"),
        ("Last pair", "last_pair"),
        ("First complete", "first_closed"),
        ("Last complete", "last_closed"),
    ):
        ts = []
        for panel, _ in panels:
            q = test(panel, key)
            ts.append(q)
            a, b = [counts[panel, v] for v in ("48", "5")]
            assert abs((int(a[key]) - int(b[key])) * 100 / int(a["n"]) - q[0]) < 1e-9
            if key in ("last_pair", "commonmark", "function", "strict"):
                assert all(
                    counts[panel, v][key] == level[panel, "512", "standard", v][key]
                    for v in ("48", "5")
                )
                assert (
                    abs(
                        float(
                            readers[panel, "512", "standard", key, "loss", "48_5"][
                                "mean"
                            ]
                        )
                        - q[0]
                    )
                    < 1e-9
                )
        values.append((label, *ts))
        guide.append("| " + label + " | " + " | ".join(describe(x) for x in ts) + " |")
    reader_replay(out, values)
    link(
        base + "selection_contrasts.csv",
        "Six rules and 15 paired differences per panel",
    )
    link(base + "selection_counts.csv", "Counts by release")
    title(4, "Block selection when the request or the cap changes")
    guide.extend(
        [
            "Transfer study, 48 problems, 96 replies per release in each condition. The counts are replies with multiple eligible complete blocks. The final column subtracts the last-block gap from the first-block gap in percentage points with a pointwise 95% interval.",
            "",
            "| Cap | Request | Multiple, 4.8 | Multiple, 5 | Difference of gaps |",
            "|---|---|---:|---:|---:|",
        ]
    )
    data = []
    for key, n, label in (
        ("standard", "512", "Standard"),
        ("first", "512", "Code first"),
        ("long", "1,536", "Standard"),
        ("long_first", "1,536", "Code first"),
    ):
        a, b = [level_count(key, v, "multiple") for v in ("48", "5")]
        q = stat(key)
        data.append([n, label, a, b, q])
        guide.append(f"| {n} | {label} | {a} | {b} | {describe(q)} |")
    changes = [stat("first_minus_standard"), stat("long_first_minus_long")]
    instruction_effect(out, data, changes)
    guide.extend(
        [
            "",
            "Code first minus standard at each cap, paired within problem. Negative differences mean less separation between the two release gaps.",
            "",
            "| Cap | Change in H (pp) with 95% interval |",
            "|---|---:|",
            f"| 512 | {describe(changes[0])} |",
            f"| 1,536 | {describe(changes[1])} |",
        ]
    )
    link(base + "stress_intervals.csv", "Reader gaps and paired prompt comparisons")
    link(base + "stress_counts.csv", "Counts under each condition")

    # Cross-check the count of unique replies across nested public indicator files.
    r1 = rows(base + "reader_flags.csv")
    r2 = rows(base + "selection_flags.csv")
    r3 = rows(base + "stress_flags.csv")
    assert [len(x) for x in (r1, r2, r3)] == [4608, 3456, 1536]
    calls = set()
    for x in r1:
        calls.add(
            (
                x["panel"],
                x["model"],
                x["case"],
                x["spec"],
                x["draw"],
                x["limit"],
                x["request"],
            )
        )
    assert len(calls) == 4608
    for x in r2:
        assert (
            x["panel"],
            x["model"],
            x["case"],
            x["spec"],
            x["draw"],
            "512",
            "standard",
        ) in calls
    ids = {
        "first": ("transfer", "512", "first"),
        "long": ("transfer", "1536", "standard"),
        "long_first": ("transfer", "1536", "first"),
        "disabled": ("first", "512", "disabled"),
        "opposite": ("matched", "512", "opposite"),
    }
    for x in r3:
        p, cap, kind = ids[x["condition"]]
        calls.add((p, x["model"], x["case"], x["spec"], x["draw"], cap, kind))
    assert len(calls) == 5568
    totals = [sum(k[0] == p for k in calls) for p, _ in panels]
    assert totals == [1728, 1536, 2304]
    table(
        "panels",
        [
            [
                "Initial",
                96,
                2,
                "7,488",
                f"{totals[0]:,}",
                "Six releases and a thinking control",
            ],
            ["Transfer", 48, 1, "1,536", f"{totals[1]:,}", "Two caps and two requests"],
            [
                "Matched",
                96,
                2,
                "6,144",
                f"{totals[2]:,}",
                "Original wording on new problems",
            ],
        ],
    )
    effect_rows = []
    for panel, title0 in panels:
        first0 = test(panel, "first_closed", wide=True)
        last0 = test(panel, "last_closed", wide=True)
        gap = test(panel, "first_closed", "last_closed", wide=True)
        assert first0[1] > 0 and last0[1] <= 0 <= last0[2] and gap[1] > 0
        assert abs(first0[0] - last0[0] - gap[0]) < 1e-9
        nums = [
            int(counts[panel, v][k])
            for k in ("first_closed", "last_closed")
            for v in ("48", "5")
        ]
        effect_rows.append(
            [title0, *nums, value(first0[0]), value(last0[0]), value(gap[0]), ci(gap)]
        )
        summary["h" + panel] = gap
        summary["last" + panel] = last0
    table("blockloss", effect_rows)
    mechanism = []
    for arm, label in (("assigned", "Assigned"), ("opposite", "Opposite")):
        for v in ("48", "5"):
            a, b, m, c, e = (
                level_count(arm, v, k)
                for k in ("first", "last", "multiple", "first_only", "last_only")
            )
            assert a - b == c - e and m >= c + e
            mechanism.append([label, "4.8" if v == "48" else v, m, a, b, c, e, c - e])
    table("mechanism", mechanism)
    for key, label in [
        ("first_minus_standard", "askfirst"),
        ("long_minus_standard", "addtokens"),
        ("long_first_minus_long", "asklong"),
        ("opposite_minus_assigned", "altchange"),
        ("adaptive", "onh"),
        ("disabled", "offh"),
        ("disabled_minus_adaptive", "diffh"),
        ("standard", "normalh"),
        ("first", "firsth"),
        ("long", "longh"),
        ("long_first", "bothh"),
        ("code_first_change_long_minus_short", "interacth"),
    ]:
        summary[label] = stat(key)
    for metric, tag in (
        ("last_pair", "lastpair"),
        ("commonmark", "common"),
        ("strict", "whole"),
    ):
        summary[tag + "gap"] = test("matched", metric)
        summary[tag + "bound"] = test("matched", metric, wide=True)
    summary["wholeselect"] = test("matched", "strict", "last_pair", wide=True)
    for k, tag in (
        ("function", "function"),
        ("strict", "complete"),
        ("last_pair", "selector"),
    ):
        summary["rank" + tag] = adj(distances["matched", k, "48_5", "5_55"])
    read("confirm/scope.md")
    read("confirm/scope.py")
    doc(base + "scope_inputs.json")
    allflags = rows(base + "scope_flags.csv")
    cases = index(base + "scope_counts.csv", "panel spec model")
    sensitivity = index(base + "scope_intervals.csv", "panel spec measure k")
    assert len(cases) == 24 and len(allflags) == 2496 and len(sensitivity) == 154

    def check(k, spec="both", p="opposite", adj=1):
        return interval(sensitivity[p, spec, k, str(adj)])

    title(2, "When the selection rule reverses the ranking")
    guide.extend(
        [
            "On the matched problems with opposite positions, positive values favor 4.8. Each gap is 4.8 minus 5 in percentage points. The final column is the first-block gap minus the last-block gap. The first group allows unlabeled blocks. The next requires explicit Python labels. The pooled estimate uses 384 replies per release and individual instructions 192 each. These are post hoc, pointwise 95% intervals computed by convolution, distinct from the adjusted intervals in Figure 1.",
            "",
            "| Eligible blocks | Instruction | First gap | Last gap | Difference |",
            "|---|---|---:|---:|---:|",
        ]
    )
    graph = []
    for rule, labels in (
        ("Python or unlabeled", ("first_gap", "last_gap", "H")),
        ("Python tag required", ("tag_first", "tag_last", "tag_H")),
    ):
        for spec, label in (("both", "Both"), ("1", "Code 1"), ("2", "Code 2")):
            metrics = [check(k, spec) for k in labels]
            assert abs(metrics[0][0] - metrics[1][0] - metrics[2][0]) < 1e-9
            graph.append([label, *metrics])
            guide.append(
                f"| {rule} | {label} | "
                + " | ".join(describe(x) for x in metrics)
                + " |"
            )
    scope_effect(out, graph)
    link(base + "scope_intervals.csv", "Discrete bootstrap checks")
    link(base + "scope_counts.csv", "Individual instructions and labels")

    raw = [r for r in allflags if r["panel"] == "opposite"]
    discordant = [r for r in raw if r["first"] != r["last"]]
    assert len(raw) == 768 and len(discordant) == 275
    assert sum(int(x["any"] != x["first"]) for x in raw) == 2
    assert sum(int(x["call"]) for x in discordant) == 95
    assert sum(int(x["simple_call"]) for x in discordant) == 93
    assert sum(int(x["rejected_invalid"]) for x in discordant) == 163
    assert sum(int(x["reject_plain"]) for x in discordant) == 180
    assert all(
        x["reject_plain"] == "1" for x in discordant if x["rejected_invalid"] == "1"
    )
    assert all(
        x["first"] == "1" and x["reject_plain"] == "0"
        for x in discordant
        if x["call"] == "1"
    )
    assert int(sensitivity["opposite", "both", "both_signs", "1"]["positive"]) == 36
    assert int(sensitivity["opposite", "both", "H", "1"]["positive"]) == 90
    breakdown = []
    callstats = []
    for v, label in (("48", "4.8"), ("5", "5")):
        r = cases["opposite", "both", v]
        fn = int(r["first_only"]) + int(r["last_only"])
        fail, call, _simple = [
            int(r[h]) for h in ("rejected_invalid", "call", "simple_call")
        ]
        callstats.append([label, fn, fail, call, fn - fail - call])
        shots = [
            int(r[k])
            for k in (
                "zero",
                "single",
                "multiple",
                "single_pass",
                "multi_first",
                "multi_last",
            )
        ]
        assert sum(shots[:3]) == 384
        assert shots[3] + shots[4] == int(r["first"])
        assert shots[3] + shots[5] == int(r["last"])
        breakdown.append([label, *shots])
    table("blocktypes", breakdown)
    table("content", callstats)
    assert [int(cases["opposite", "both", v]["any"]) for v in ("48", "5")] == [353, 161]
    assert [int(cases["opposite", "both", v]["empty_cap"]) for v in ("48", "5")] == [
        31,
        219,
    ]
    assert [
        int(cases["opposite", "both", v]["empty_refused"]) for v in ("48", "5")
    ] == [0, 2]
    for k, tag in (
        ("tag_first", "tagfirst"),
        ("tag_last", "taglast"),
        ("tag_H", "tagh"),
        ("cad_first", "cad"),
        ("last_pair", "lastline"),
        ("external_difference", "external"),
    ):
        summary[tag] = check(k)
    summary["largelast"] = check("last_gap", adj=63)
    summary["largeh"] = check("H", adj=63)
    summary["wordlast"] = check("last_gap", spec="2_minus_1")
    summary["wordh"] = check("H", spec="2_minus_1")
    summary["wordone"] = check("last_gap", spec="1")
    summary["wordtwo"] = check("last_gap", spec="2")
    assert [
        sum(int(sc[c, v][r]) for v in ("48", "5") for r in ("first_only", "last_only"))
        for c in ("standard", "first", "long", "long_first")
    ] == [64, 3, 73, 5]
    assert [int(cases["opposite", "both", v]["tag_last"]) for v in ("48", "5")] == [
        212,
        153,
    ]
    assert [int(cases["opposite", "both", v]["last_pair"]) for v in ("48", "5")] == [
        76,
        120,
    ]
    assert [int(cases["opposite", "both", v]["cad_first"]) for v in ("48", "5")] == [
        353,
        161,
    ]
    read("confirm/fallback.py")
    doc(base + "fallback_inputs.json")
    fall = index(base + "fallback_counts.csv", "panel model")
    scans = index(base + "fallback_intervals.csv", "panel rule")
    assert sum(int(r["n"]) for r in fall.values()) == 2496
    assert sum(int(r["closed"]) for r in fall.values()) == 2835
    assert sum(int(r["spaced_tag"]) for r in fall.values()) == 0
    assert [int(fall["opposite", v]["last_valid"]) for v in ("48", "5")] == [201, 152]
    summary["scanlast"] = interval(scans["opposite", "last"])
    summary["scanh"] = interval(scans["opposite", "H"])
    for panel in ("first", "matched", "transfer"):
        summary["tagpanel" + panel] = check("tag_H", p=panel)
    assert [int(cases["transfer", "both", v]["tag_multiple"]) for v in ("48", "5")] == [
        2,
        1,
    ]
    # Partition the signed contribution to the first-versus-last change.
    contribution = [0, 0, 0]
    for x in discordant:
        sign = 1 if x["model"] == "48" else -1
        group = 0 if int(x["rejected_invalid"]) else 1 if int(x["call"]) else 2
        contribution[group] += sign * (int(x["first"]) - int(x["last"]))
    assert contribution == [143, 79, 15]
    assert [show(c / 384 * 100) for c in contribution] == ["37.24", "20.57", "3.91"]
    assert abs(sum(contribution) / 384 * 100 - h[0]) < 1e-9
    for panel, expected in (
        ("first", [62, 251, 33, 34]),
        ("matched", [29, 236, 21, 33]),
        ("transfer", [0, 47, 17, 6]),
    ):
        assert [
            int(counts[panel, v]["first_closed"]) - int(counts[panel, v]["last_closed"])
            for v in ("47", "48", "5", "55")
        ] == expected
    return summary
