"""Readable, reflowable edition from the same TeX, table rows and figure data."""

import re

HEADERS = {
    "panels": "Panel|Problems|Draws per prompt|API calls|Audited replies|Design",
    "blockloss": "Panel|First 4.8|First 5|Last 4.8|Last 5|First gap|Last gap|Difference|Adjusted interval",
    "mechanism": "Position|Opus|Multiple|First|Last|First only|Last only|First minus last",
    "blocktypes": "Opus|None|One|Multiple|One, accepted|Multiple, first accepted|Multiple, last accepted",
    "content": "Opus|Disagreements|Syntax failure|Matching call|Other parseable block",
    "adjacent": "Panel|Measure|4.7 to 4.8|4.8 to 5|5 to 5.5|Middle minus earlier [95% CI]|Middle minus later [95% CI]",
    "newcontrasts": "Measure|4.7 to 4.8|4.8 to 5|5 to 5.5|Contrast|Estimate|98.75% interval",
    "newcounts": "Opus|Capped|Definition by 128|Function|Strict|Closing fence alone|Remaining difference",
    "checks": "Predicted property|Difference|98.75% interval",
    "markers": "Opus|Solve, early|Solve, anywhere|Code fence first|Early definition|Rewrite heading|Question mark",
    "versions": "Opus|Requests|Input tokens|Output tokens|Capped|Short|Empty",
    "sensitivity": "Representation or comparison|Excess|95% interval",
    "matched": "Opening comparison|Estimate|95% interval",
    "controls": "Switch|New 2B|New 4B|New 9B|New mean|New 95% interval|Repeat mean|Repeat 95% interval",
    "other": "Model|Pair|Switch|Switch 95% interval|Alternating|Alternating 95% interval",
    "reference": "Quantity|Difference|95% interval",
    "coding": "Opus|Definition by 128|By 256|By 512|All capped|Extracted|Strict",
    "transitions": "Releases|J|95% interval for J|All MMD²|Code MMD²|Loss|95% interval for loss",
    "lengths": "Characters|E|95% interval|Full cases|Full E|Code cases|Earlier|Selected|Later",
    "parser": "Opus|Capped failures|With def|Without return|Capped successes|Flagged|Revised",
    "heldout": "Opus|Cap|Request|Spec. 1|Spec. 2|Extracted|Strict|Capped|Early|Mean output tokens",
}
EQUATIONS = [
    "For a given task and specification, d is the new release’s mean vector minus the earlier release’s mean vector. Subtract the average d over the three tasks at that specification to obtain r.",
    "J is 50 times the mean over tasks of the inner product of r under specification 1 with r under specification 2.",
    "E is J(b,c) minus the average of J(a,b) and J(c,d).",
    "Add k(x₁,x₂) and k(y₁,y₂), subtract half the sum of all four cross-release similarities k(xᵢ,yⱼ), then multiply the result by 50.",
    "The difference in squared MMD, merge minus student, multiplied by 100, equals 100 times the within-model repetition difference (merge minus student) plus 200 times the cross-similarity difference to the teacher (student minus merge).",
]
CITATIONS = {
    "chen": "Chen et al.",
    "leekang": "Lee and Kang",
    "outputbias": "Macedo et al.",
    "livecode": "Jain et al.",
    "cheap": "Chauvin et al.",
    "regression": "Sheng and Lu",
    "dn": "Li et al.",
    "wu": "Wu et al.",
    "ma": "Ma et al.",
    "counting": "Anthropic, Token counting",
    "cards": "Anthropic, Model system cards",
    "settings": "Anthropic, Adaptive thinking",
    "tulu": "Lambert et al.",
    "olmo": "Team Olmo",
    "equality": "Gao et al.",
    "mmd": "Gretton et al.",
    "dima": "Dima et al.",
    "stable": "Leshin et al.",
    "diff": "Kempf et al.",
    "rawat": "Rawat et al.",
    "scout": "Jang et al.",
    "zhou": "Zhou and Li",
}


def render(root, out):
    paper = (root / "paper.tex").read_text()
    guide = (out / "figures.md").read_text()
    plots = re.split(r"^## Figure \d+\..*$", guide, flags=re.MULTILINE)[1:]
    values = (out / "values.tex").read_text()
    stats = dict(re.findall(r"\\csname ob(\w+)\\endcsname\{(.*?)\}", values))
    macros = dict(re.findall(r"\\newcommand\{\\(\w+)\}\{(.*)\}", values))
    bib = (root / "references.bib").read_text()
    records = {}
    for block in re.split(r"(?m)^@", bib)[1:]:
        key = re.search(r"\{(\w+),", block)[1]
        year = re.search(r"year = \{(\d+)\}", block)[1]
        title = re.search(r"title = \{\{(.+)\}\}", block)[1]
        url = re.search(r"\\href\{([^}]+)\}", block)[1]
        records[key] = (year, title.replace(r"T\"ulu", "Tülu"), url)
    if set(records) != set(CITATIONS):
        raise ValueError("Check author index")
    first = paper.index(r"\section{Introduction}")
    intro = paper[first : paper.index(r"\clearpage", first)]
    abstract = paper[: paper.index(r"\end{minipage}")].strip().split("\n")[-1]
    order = re.findall(r"\\input\{([a-z_]+)\}", paper)
    parts = [intro, *[(root / (name + ".tex")).read_text() for name in order]]
    refs = {}
    counts = {"fig": 0, "tab": 0}

    # Follow the section commands in the source, including appendices with several files.
    headers = {}
    appendix_start = (
        len(re.findall(r"\\input\{([a-z_]+)\}", paper.split(r"\appendix")[0])) + 2
    )
    counters = [0, 0, 0]
    for i, source in enumerate(parts, 1):
        if i == appendix_start:
            counters = [0, 0, 0]
        for line in source.splitlines():
            section = re.match(r"\\((?:sub){0,2}section)\{(.*)\}", line)
            if section:
                depth = section[1].count("sub")
                counters[depth] += 1
                for j in range(depth + 1, 3):
                    counters[j] = 0
                primary = (
                    str(counters[0]) if i < appendix_start else chr(64 + counters[0])
                )
                key = ".".join([primary, *map(str, counters[1 : depth + 1])])
                headers[i, line] = (depth, key, section[2])
            for name in re.findall(r"\\label\{([\w:]+)\}", line):
                tag = name.split(":")[0]
                if tag in counts:
                    counts[tag] += 1
                    refs[name] = str(counts[tag])
                else:
                    refs[name] = key
    if counts != {"fig": 11, "tab": 21} or len(plots) != 11:
        raise ValueError("Figure or table count changed")

    def clean(text):
        text = re.sub(
            r"\\(vobs|cobs)\{(\w+)\}",
            lambda x: stats[x[2] + ("ci" if x[1] == "cobs" else "")],
            text,
        )
        text = re.sub(r"\\ref\{([\w:]+)\}", lambda x: refs[x[1]], text)
        for name, token in macros.items():
            text = text.replace("\\" + name, token)
        text = re.sub(r"\\href\{([^{}]+)\}\{([^{}]+)\}", r"[\2](\1)", text)

        def cite(x):
            links = []
            for key in x[2].split(","):
                year, _paper, url = records[key]
                name = CITATIONS[key]
                if x[1] != "author":
                    name += " (" + year + ")" if x[1] == "t" else " " + year
                links.append("[" + name + "](" + url + ")")
            v = ", ".join(links)
            return "(" + v + ")" if x[1] == "p" else v

        text = re.sub(r"\\cite(p|t|author)\{([\w,]+)\}", cite, text)
        for cmd, marker in (
            ("lead", "**"),
            ("textbf", "**"),
            ("texttt", "\x60"),
            ("emph", "*"),
        ):
            text = re.sub(
                r"\\" + cmd + r"\{([^{}]+)\}", lambda a, m=marker: m + a[1] + m, text
            )
        text = re.sub(r"\\mbox\{([^{}]+)\}", r"\1", text)
        text = re.sub(r"\\addlinespace\[[^\]]+\]", "", text)
        for old, new in (
            (r"\,", " "),
            (r"\%", "%"),
            (r"\#", "#"),
            (r"\times", " × "),
            (r"\to", "→"),
            (r"\theta_0", "θ₀"),
            (r"\alpha", "α"),
            (r"\Delta_i", "Δᵢ"),
            (r"\sum_i", " ∑ᵢ "),
            (r"\textstyle", ""),
            (r"T\"ulu", "Tülu"),
            ("A_1", "A₁"),
            ("A_2", "A₂"),
            ("B_1", "B₁"),
            ("B_2", "B₂"),
            ("x_{vts}", "x(v,t,s)"),
            ("x_1,x_2", "x₁, x₂"),
            ("y_1,y_2", "y₁, y₂"),
            ("^2", "²"),
            (r"\ ", " "),
            ("~", " "),
            ("{,}", ","),
            ("$", ""),
        ):
            text = text.replace(old, new)
        return re.sub(r"\s+", " ", text).strip()

    def table(name):
        header = HEADERS[name].split("|")
        data = [header, ["---"] + ["---:"] * (len(header) - 1)]
        for row in (out / (name + ".tex")).read_text().splitlines():
            cells = [clean(cell) for cell in row.rstrip("\\").split(" & ")]
            if len(cells) != len(header):
                raise ValueError("Wrong column count: " + name)
            if name == "heldout" and not cells[0]:
                cells[0] = data[-1][0]
            data.append(cells)
        return "\n".join("| " + " | ".join(row) + " |" for row in data)

    result = [
        "# Which Code Block Counts? Comparing Claude Opus 4.8 and 5",
        "OpenBench · Working paper · December 2026 · [Typeset paper](../paper.pdf)",
        "## Abstract",
        clean(abstract),
    ]
    eq = 0
    for i, source in enumerate(parts, 1):
        if i == appendix_start:
            result.extend(
                [
                    "## References",
                    "\n".join(
                        f"- {CITATIONS[k]} ({year}). [{title}]({url})."
                        for k, (year, title, url) in sorted(
                            records.items(), key=lambda t: CITATIONS[t[0]]
                        )
                    ),
                ]
            )
        quoted = False
        lines = iter(source.splitlines())
        for line in lines:
            if not line.strip():
                continue
            if (i, line) in headers:
                depth, key, heading = headers[i, line]
                result.append(
                    "#" * (2 + depth)
                    + " "
                    + key
                    + (". " if depth == 0 else " ")
                    + clean(heading)
                )
            elif line.startswith((r"\begin{table}", r"\begin{figure}")):
                isfig = "figure" in line
                acc = []
                for t in lines:
                    if t.startswith((r"\end{table}", r"\end{figure}")):
                        break
                    acc.append(t)
                body = "\n".join(acc)
                ref = refs[re.search(r"\\label\{(.+)\}", body)[1]]
                caption = clean(re.search(r"\\caption\{(.+)\}", body)[1])
                result.append(
                    ("**Figure " if isfig else "**Table ") + ref + ".** " + caption
                )
                if isfig:
                    result.append(plots[int(ref) - 1].strip())
                else:
                    result.append(table(re.search(r"\\rows\{(\w+)\}", body)[1]))
            elif line.startswith(r"\begin{center}"):
                for t in lines:
                    if t.startswith(r"\end{center}"):
                        break
                result.append(
                    "| Sequence | a | b | c | d | Expected middle excess |\n"
                    "|---|---|---|---|---|---|\n"
                    "| One switch | A₂ | A₁ | B₁ | B₂ | Positive for a detectable switch |\n"
                    "| Alternating | A₂ | B₁ | A₁ | B₂ | Zero for exchangeable draws |"
                )
            elif line.startswith(r"\["):
                for t in lines:
                    if t.startswith(r"\]"):
                        break
                result.append("> " + EQUATIONS[eq])
                eq += 1
            elif line.startswith(r"\begin{quote}"):
                quoted = True
            elif line.startswith(r"\end{quote}"):
                quoted = False
            elif not line.startswith(
                (
                    r"\label",
                    r"\setlength",
                    r"\begingroup",
                    r"\endgroup",
                    r"\renewcommand",
                    r"\small",
                )
            ):
                result.append(("> " if quoted else "") + clean(line))
    content = "\n\n".join(result) + "\n"
    if "\\" in content or eq != len(EQUATIONS) or "{" in content:
        raise ValueError([s for s in content.splitlines() if "\\" in s or "{" in s])
    (out / "paper.md").write_text(content)
