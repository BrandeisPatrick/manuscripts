"""Regenerate the paper using a clean checkout at the specified OpenBench revision."""

import csv
import hashlib
import json
import os
import subprocess
import sys
from functools import cache
from pathlib import Path

import figures as fig

REVISION = "86629b9185395f4f9f04c00a54e6903e8c45df13"
ROOT = Path(__file__).resolve().parent
OUT = ROOT / "generated"
EXHIBITS = {}
SOURCES = {}


def num(x, n=2):
    return fig.rounded(float(x), n)


def interval(r, n=1):
    return "[" + num(r["low"], n) + ", " + num(r["high"], n) + "]"


def record(name, source, headers, body, columns=None, breaks=()):
    rows = [[str(x) for x in row] for row in body]
    if any(len(row) != len(headers) for row in rows) or not rows:
        raise ValueError(name)
    EXHIBITS[name] = {"source": source.split(), "header": headers, "rows": rows}
    if columns:
        if len(columns) != len(headers):
            raise ValueError(name)

        def tex(s):
            return (
                s.replace("→", r"$\to$")
                .replace("–", "--")
                .replace("−", "$-$")
                .replace("%", r"\%")
            )

        lines = [
            r"\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}" + columns + r"@{}}",
            r"\toprule",
            " & ".join(map(tex, headers)) + r" \\",
            r"\midrule",
        ]
        for i, row in enumerate(rows):
            if i in breaks:
                lines.append(r"\midrule")
            cells = [tex(t) for t in row]
            lines.append(" & ".join(cells) + r" \\")
        lines.extend([r"\bottomrule", r"\end{tabular*}"])
        (OUT / (name + ".tex")).write_text("\n".join(lines) + "\n")


def checked(name):
    key, file = name.split("/", 1)
    f = DATA / key / "results" / file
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


def vals(rows, key):
    return sum(float(x[key]) for x in rows)


def count(a, b):
    if a != int(a) or b != int(b):
        raise ValueError("Fractional count")
    return f"{int(a)}/{int(b)}"


def pct(x, n=1):
    return num(100 * x, n) + "%"


def signed(x, n=2):
    return fig.rounded(float(x), n, float(x) != 0)


def related():
    details = []
    for task, label in (
        ("stages", "Prior"),
        ("test", "Short"),
        ("work", "With work"),
    ):
        for engine, display in (("ridge", "Ridge"), ("full", "Lexical")):
            rows = [
                one("paths/assignment", task=task, group=g, subset="all", engine=engine)
                for g in ("tu", "ol")
            ]
            details.append(
                [
                    label,
                    display,
                    *(str(int(float(r["constrained"]))) + "/3" for r in rows),
                    *(pct(float(r["share"]), 1) for r in rows),
                ]
            )
    record(
        "stages",
        "paths/assignment",
        ["Format", "Rule", "To Tülu", "To Olmo", "Tülu stability", "Olmo stability"],
        details,
        "llrrrr",
        (2, 4),
    )
    controls = []
    for cap in (16384, 8192):
        for side, key in (("same", "Same size"), ("other", "Other sizes")):
            a = {
                "panel": cap,
                "view": "distinct",
                "reference": side,
                "measure": "correct",
            }
            r = one("paths/matches", **a)
            allrows = select("paths/baselines", **a)
            regular = [t for t in allrows if t["contrast"].isdigit()]
            fixed = [t for t in allrows if t["contrast"].startswith("unit_")]
            more = [t for t in allrows if t["contrast"].endswith("_adaptive")]

            def hit(items, k):
                return count(sum(float(t[k]) > 0 for t in items), len(items))

            controls.append(
                [
                    f"{cap:,}",
                    key,
                    count(int(r["correct"]), int(r["targets"])),
                    hit(regular, "raw"),
                    hit(regular, "overall"),
                    hit(fixed, "raw"),
                    hit(more, "raw"),
                ]
            )
    record(
        "matched",
        "paths/matches paths/baselines",
        [
            "Tokens",
            "References",
            "Alone",
            "Paired",
            "Accuracy",
            "Fixed vs Unit",
            "Adaptive vs Fixed",
        ],
        controls,
        "rlrrrrr",
        (2,),
    )
    rows = []
    for family, name in (("q2", "2B"), ("q4", "4B"), ("q9", "9B")):
        group = select("alignment/identification", family="Qwen", target=family)
        for t in group:
            if t["change"] == "unchanged":
                continue
            labels = {
                "distill": "Distill",
                "merge": "Merge",
                "weight": "Reweight",
                "abstain": "Abstain",
            }
            rows.append(
                [
                    name,
                    labels[t["change"]],
                    *(
                        signed(t[k + "_mean"], 3)
                        for k in ("distill", "weight", "merge")
                    ),
                    labels[t["first"]],
                    labels[t["screen"]],
                ]
            )
    assert len(rows) == 9 and sum(v[1] == v[5] for v in rows) == 5
    record(
        "directions",
        "alignment/identification",
        ["Size", "True shift", "Distill", "Reweight", "Merge", "Highest", "Screened"],
        rows,
        "llrrrll",
        (3, 6),
    )


def held():
    rows = sorted(load("cutoffs/scores"), key=lambda r: int(r["rank"]))
    assert [int(r["rank"]) for r in rows] == list(range(1, 21))
    assert all(float(r["code"]) < 0 < float(r["rewrite"]) for r in rows)
    groups = {
        "wu4": "Wu 4B",
        "wu8": "Wu 8B",
        "smol": "SmolLM3",
        "tu": "Tülu",
        "ol": "Olmo",
        "vl9": "M3OPD",
    }
    roles = {
        "mopd": "student",
        "parent": "parent",
        "merge": "merge",
        "mix": "mixed RL",
        "sft": "SFT",
        "dpo": "DPO",
        "rlvr": "final RL",
    }

    def title(key):
        family, role = key.split(".")
        return groups[family] + " " + roles[role]

    fig.ordering(OUT / "ordering.pdf", rows)
    headings = ["Rank", "Checkpoint", "Class", "Solve", "Code", "Rewrite", "Mean"]
    ranking = [
        [
            r["rank"],
            title(r["name"]),
            "control" if r["class"] == "outside" else r["class"],
            *(
                signed(100 * float(r[k]), 5 if k == "gap" else 3)
                for k in ("solve", "code", "rewrite", "gap")
            ),
        ]
        for r in rows
    ]
    record("ordering", "cutoffs/scores", headings, ranking)
    record("roster", "cutoffs/scores", headings, ranking, "rllrrrr", (6, 15))
    targets = sorted(
        (r for r in rows if r["class"] != "outside"), key=lambda r: float(r["code"])
    )
    # Anchor the post-hoc limits to decisions made before threshold search.
    assert sum((float(r["gap"]) > 0) == (r["class"] == "student") for r in targets) == 3
    assert sum(r["earlier_decision"] == r["class"] for r in targets) == 2
    assert (
        sum(
            r["class"] == "outside" and r["earlier_decision"] != "abstain" for r in rows
        )
        == 7
    )
    assert sum(r["earlier_decision"] == "abstain" for r in rows) == 9
    binary = [
        one(
            "paths/classification",
            question="recipe",
            split="repeat",
            centering="raw",
            group=g,
            scope="all",
            reference="other",
            labels=2,
        )
        for g in ("q2", "q4", "q9")
    ]
    assert [r["predicted"] for r in binary] == ["0|0|0|0", "0|0|0|0", "1|1|1|1"]
    assert all(float(r["correct"]) == 2 for r in binary)
    assert (
        sum(
            r["correct"] == "3"
            for r in load("paths/lengths")
            if r["format"] != "repeat"
        )
        == 1
    )
    assert all(float(r["rl"]) == 1 for r in select("paths/lengths", format="test"))
    ordered = load("cutoffs/signed")
    assert (ordered[0]["name"], ordered[-1]["name"]) == ("wu8.merge", "vl9.mopd")
    assert num(float(ordered[1]["score"]) - float(ordered[0]["score"]), 5) == "0.00024"
    assert len(load("cutoffs/task_hulls")) == 20
    orig = select("cutoffs/frontier", orientation=1)
    assert (
        min(
            int(r["false"])
            for r in select("cutoffs/cuts", orientation=1, correct=3, wrong=0)
        )
        == 6
    )
    rev = select("cutoffs/frontier", orientation=-1)
    assert [r["min_false"] for r in orig] == ["0", "4", "4", "6", "10", "11", "13", ""]
    assert len(select("cutoffs/cuts", orientation=1)) == 231
    assert [r["false"] for r in select("cutoffs/cuts", orientation=1, correct=6)] == [
        "13"
    ]
    assert rows[10]["class"] == "merge" and rows[11]["class"] == "student"
    closed = one("cutoffs/cuts", orientation=1, merge_calls=11, student_calls=9)
    assert [int(closed[k]) for k in ("correct", "wrong", "false")] == [6, 1, 13]
    assert targets[0]["class"] == "student" and targets[-1]["class"] == "merge"
    assert (
        max(int(r["correct"]) for r in select("cutoffs/cuts", orientation=1, wrong=0))
        == 3
    )
    assert all(
        r["cap"] == "512" and r["standard"] == "47"
        for r in load("cutoffs/contrasts")
        if float(r["high"]) >= 0
    )
    route = one("graders/routing", panel="both", model="ordinary")
    assert [int(route[k]) for k in ("n", "changed")] == [3840, 832]
    assert (
        min(
            int(r["min_false"])
            for r in select("cutoffs/blockers", criterion="interval")
        )
        == 4
    )
    assert (
        sum(
            float(r["gap_change"]) > 0
            for r in load("cutoffs/parent")
            if r["name"].endswith((".merge", ".mopd"))
        )
        == 7
    )
    record(
        "cost",
        "cutoffs/frontier",
        ["At least this many correct", *map(str, range(1, 8))],
        [
            [name, *[r["min_false"] or "—" for r in cars[1:]]]
            for name, cars in [
                ("Original direction", orig),
                ("Reversed direction", rev),
            ]
        ],
        "lrrrrrrr",
    )
    controls = load("cutoffs/dominance")
    cells = []
    for r in controls:
        tgt = r["comparison"]
        c = title(r["control"])
        t = "8B and 9B students" if "|" in tgt else title(tgt)
        cells.append(
            [
                *((t, c) if r["direction"] == "-1" else (c, t)),
                *(num(float(r[k]) * 100, 3) for k in ("solve", "code", "rewrite")),
            ]
        )
    record(
        "inequality",
        "cutoffs/dominance",
        ["Higher scorer", "Lower scorer", "Solve", "Code", "Rewrite"],
        cells,
        "llrrr",
        (3,),
    )
    assert len(controls) == 6 and all(
        float(r[k]) > 0 for r in controls for k in ("solve", "code", "rewrite")
    )
    rows = load("cutoffs/sensitivity")
    diag = []
    for change, description in [
        ("all", "Full panel"),
        ("drop_problem", "Omit a problem"),
        ("drop_topic", "Omit a topic"),
        ("drop_project", "Omit a project"),
        ("drop_controls", "Omit a control group"),
        ("draw_half", "Half of draws"),
        ("problem_half", "Half of problems"),
        ("wording", "One wording"),
    ]:
        sub = [r for r in rows if r["change"] == change]

        def limits(k):
            ns = [int(r[k]) for r in sub]
            return str(min(ns)) if min(ns) == max(ns) else f"{min(ns)}–{max(ns)}"

        diag.append(
            [
                description,
                len(sub),
                *(
                    limits(k)
                    for k in (
                        "targets",
                        "controls",
                        "least_false",
                        "clean_equal",
                        "clean_weighted",
                    )
                ),
            ]
        )
    record(
        "stability",
        "cutoffs/sensitivity",
        ["Panel", "Sets", "Targets", "Controls", "Min. false", "Equal", "Weighted"],
        diag,
        "lrrrrrr",
        (1, 5),
    )
    assert (
        int(one("cutoffs/resamples", statistic="false_to_first", value=0)["count"])
        == 80
    )
    assert [
        int(r["count"])
        for r in select("cutoffs/resamples", statistic="max_clean_reweighted")
    ] == [13660, 5759, 580, 1]
    assert len(select("cutoffs/hulls", coordinates="outputs")) == 6
    other = select("paths/cohort", panel="shared", ref="other")
    assert [int(vals(other, k)) for k in ("raw", "centered", "joint")] == [3, 7, 8]
    q = one("paths/precision", panel="shared", ref="other")
    assert pct(float(q["rate"])) == "26.0%"
    actual = select("alignment/identification", family="Opus")
    assert len(actual) == 5 and all(r["screen"] == "abstain" for r in actual)


def deployment():
    data = load("cutoffs/opus")
    releases = {"47": "4.7", "48": "4.8", "5": "5", "55": "5.5"}
    fig.span(OUT / "span.pdf", data)
    record(
        "span",
        "cutoffs/opus",
        ["Limit", "Opus", "Standard", "Code first"],
        [
            [
                r["cap"],
                releases[r["release"]],
                signed(r["standard"], 4),
                signed(r["first"], 4),
            ]
            for r in data
        ],
    )
    pairs = load("cutoffs/contrasts")
    assert len(pairs) == 32 and max(float(r["difference"]) for r in pairs) < 0
    assert sum(float(r["high"]) < 0 for r in pairs) == 28
    assert all(r["stable_split"] == "0" for r in load("cutoffs/overlap"))
    levels = []
    for n, combos in (
        (512, [(k, "47") for k in releases]),
        (512, [("5", "48"), ("48", "5")]),
        (1536, [("5", "48"), ("48", "5")]),
    ):
        for a, b in combos:
            r = one("cutoffs/contrasts", cap=n, first=a, standard=b)
            levels.append(
                [
                    f"{n:,}",
                    releases[a],
                    releases[b],
                    signed(r["difference"], 3),
                    interval(r, 3),
                ]
            )
    record(
        "spans",
        "cutoffs/contrasts",
        [
            "Limit",
            "Code-first release",
            "Standard release",
            "Difference",
            "Adjusted interval",
        ],
        levels,
        "rrrrr",
        (4,),
    )
    for view, target in [("original", "0.069"), ("masked", "−0.003")]:
        assert (
            num(
                one("alignment/intervals", edge="5_55", view=view, contrast="distill")[
                    "mean"
                ],
                3,
            )
            == target
        )


def grading():
    labels = ["Both fail (F)", "Both pass (P)", "Opposite (O)", "Agree (A)"]
    body = []
    for name, code in zip(labels, "FPOA", strict=True):
        r = one("cutoffs/grade_types", panel="two", type=code)
        body.append(
            [
                name,
                f"{int(r['count']):,}",
                *[signed(r[k], 0) for k in ("program", "ai", "rescue", "bonus")],
            ]
        )
    fig.contrast(OUT / "contrast.pdf", body)
    record(
        "contrast",
        "cutoffs/grade_types",
        ["Program result", "Pairs", "Program", "AI", "Rescue", "Bonus"],
        body,
    )
    a = load("cutoffs/identification")
    assert len(a) == 15 and all(r["radius"] == "0" for r in a[:10])
    assert [r["radius"] for r in a[10:]] == ["1/4", "1/4", "1/8", "1/8", "1/4"]
    record(
        "radii",
        "cutoffs/identification",
        [
            "Types",
            "M vs J",
            "M vs R",
            "M vs B",
            "J vs R",
            "J vs B",
            "R vs B",
            "Minimum",
        ],
        [[r["types"], *list(r.values())[8:], r["radius"]] for r in a[4:]],
        "lrrrrrrr",
        (6, 10),
    )
    cov = one("graders/coverage", panel="count/2")
    assert int(cov["rows"]) == 420305 and int(cov["complete"]) == 294551
    assert (
        sum(int(r["count"]) for r in select("cutoffs/grade_types", panel="two"))
        == 106338
    )
    assert [
        int(r["count"]) for r in select("cutoffs/grade_types", panel="source/cn_k12")
    ] == [26090, 59482, 2245, 4280]
    assert len(select("cutoffs/grade_types", type="A")) == 9


def render():
    held()
    deployment()
    grading()
    related()


def run():
    global DATA
    ob = Path(sys.argv[1]).resolve()

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=ob, text=True).strip()

    if git("rev-parse", "HEAD") != REVISION or git("status", "--porcelain"):
        raise ValueError("Use a clean checkout at " + REVISION)
    DATA = ob / "experiments"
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

    sys.path.insert(0, str(ob))
    for experiment in ("paths", "alignment", "graders", "cutoffs"):
        subprocess.run(
            [sys.executable, "-m", "experiments." + experiment],
            cwd=ob,
            env=env,
            check=True,
        )
        for f in sorted((DATA / experiment / "results").iterdir()):
            if f.suffix in (".csv", ".json", ".gz"):
                checked(experiment + "/" + f.name)
    OUT.mkdir(exist_ok=True)
    render()
    manifest = {"experiment": REVISION, "sha256": SOURCES}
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
