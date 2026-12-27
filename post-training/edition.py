"""Generate a reflowable reading edition with figures as tables and linked sources."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "generated"


def bib_read():
    raw = (ROOT / "references.bib").read_text()
    data = {}
    for item in re.split(r"\n\s*\n(?=@)", raw.strip()):
        code = re.search(r"@\w+\{(\w+),", item)[1]
        title = re.search(r"title\s*=\s*\{(.+)\},", item)[1]
        title = title.replace("{", "").replace("}", "").replace(r"\"u", "ü")
        year = re.search(r"year\s*=\s*\{(\d+)\}", item)[1]
        who = re.search(r"author\s*=\s*\{(.+)\},", item)[1].split(" and ")
        author = who[0].replace("{", "").replace("}", "")
        if len(who) > 1:
            author = author.split(",")[0] if "," in author else author.split()[-1]
            author += " et al." if len(who) > 2 else " and " + who[-1].split()[-1]
        url = re.search(r"\\href\{([^}]+)\}", item)[1]
        data[code] = (author + " (" + year + ")", title, url)
    return data


def build():
    paper = (ROOT / "paper.tex").read_text()
    title = re.search(r"pdftitle=\{([^}]+)\}", paper)[1]
    aliases = {
        k: v
        for k, v in re.findall(r"\\newcommand\{\\(study|sources)\}\{([^}]+)\}", paper)
    }
    inputs = re.findall(r"\\input\{(\w+)\}", paper)
    first_app = len(re.findall(r"\\input\{(\w+)\}", paper.split(r"\appendix")[0]))
    bib = bib_read()
    figures = json.loads((OUT / "tables.json").read_text())
    refs = {}
    headers = {}
    tables = {}
    seen = set()
    sections = 0
    counters = {"tableart": 0, "plotart": 0}
    pages = []
    for i, key in enumerate(inputs):
        lines = (ROOT / f"{key}.tex").read_text().splitlines()
        pages.append(lines)
        for j, line in enumerate(lines):
            if line.startswith(r"\section{"):
                sections += 1
                chapter = str(sections) if i < first_app else chr(65 + i - first_app)
                headers[i, j] = "## " + chapter + ". " + line[9:-1]
                sub = 0
            elif line.startswith(r"\subsection{"):
                sub += 1
                headers[i, j] = "### " + chapter + "." + str(sub) + " " + line[12:-1]
            elif line.startswith(r"\label{"):
                refs[line[7:-1]] = chapter if sub == 0 else chapter + "." + str(sub)
            else:
                match = re.fullmatch(r"\\(plotart|tableart)\{(\w+)\}\{(.*)\}", line)
                if match:
                    kind, ident, caption = match.groups()
                    counters[kind] += 1
                    tag = "fig" if kind == "plotart" else "tab"
                    refs[tag + ":" + ident] = str(counters[kind])
                    tables[i, j] = (
                        "Figure" if tag == "fig" else "Table",
                        counters[kind],
                        ident,
                        caption,
                    )

    def cite(x):
        def one(k):
            seen.add(k)
            author, _, url = bib[k]
            if x[1] == "p":
                author = author.replace(" (", ", ").rstrip(")")
            return "[" + author + "](" + url + ")"

        v = ", ".join(one(k.strip()) for k in x[3].split(","))
        if x[2]:
            if x[1] == "t":
                v = v.replace(")](", ", " + x[2] + ")](", 1)
            else:
                v += ", " + x[2]
        return "(" + v + ")" if x[1] == "p" else v

    def clean(s):
        s = (
            s.replace(r"\ ", " ")
            .replace("~", " ")
            .replace(r"\%", "%")
            .replace("--", "–")
            .replace("–check", "--check")
        )
        s = s.replace(r"\#", "#").replace(r"\_", "_")
        for k, v in aliases.items():
            s = s.replace("\\" + k, v)
        s = re.sub(r"\\cite([tp])(?:\[\]\[([^\]]*)\])?\{([^}]+)\}", cite, s)
        s = re.sub(r"\\href\{([^}]+)\}\{([^}]+)\}", r"[\2](\1)", s)
        s = re.sub(r"\\ref\{([^}]+)\}", lambda m: refs[m[1]], s)
        s = re.sub(r"\\(?:textbf|lead)\{([^}]+)\}", r"**\1**", s)
        s = re.sub(r"\\texttt\{([^}]+)\}", r"`\1`", s)
        s = re.sub(r"\\emph\{([^}]+)\}", r"*\1*", s)

        def formula(m):
            expr = m[1]
            for latex, text in (
                (r"\lambda", "λ"),
                ("^{1-B}", "^(1−B)"),
                ("^4", "⁴"),
                (r"\max(", "max("),
                (r"\leq", "≤"),
                (r"\geq", "≥"),
                (r"\times", "×"),
                (r"\log", "log"),
                (r"\approx", "≈"),
                ("4^R", "4 to the power R"),
                ("_{mj}", "(m,j)"),
                ("_{00}", "₀₀"),
                ("_{01}", "₀₁"),
                ("_{10}", "₁₀"),
                ("_{11}", "₁₁"),
                ("^2", "²"),
                ("p_i", "pᵢ"),
                ("q_i", "qᵢ"),
                ("p_R", "p(R)"),
                ("-", "−"),
                ("<", " < "),
                (">", " > "),
            ):
                expr = expr.replace(latex, text)
            return re.sub(r"\s*([≥≤])\s*", r" \1 ", expr).strip()

        s = re.sub(r"\$([^$]+)\$", formula, s)
        if any(c in s for c in ("\\", "{", "}", "$")):
            raise ValueError(s)
        return s

    def exhibit(ident):
        table = figures[ident]

        def row(xs):
            return "| " + " | ".join(xs) + " |"

        result = [row(table["header"]), row(["---"] * len(table["header"]))]
        for values in table["rows"]:
            cells = values.copy()
            if ident == "ranks":
                for start in [1, 4]:
                    winner = max(range(start, start + 3), key=lambda j: float(cells[j]))
                    cells[winner] = "**" + cells[winner] + "**"
            result.append(row(cells))

        def link(file):
            return (
                "[" + file.split("/")[-1] + "](" + aliases["sources"] + "/" + file + ")"
            )

        result.extend(["", "Source data · " + " · ".join(map(link, table["source"]))])
        return "\n".join(result)

    body = [
        "# " + title,
        "OpenBench · Working paper · December 2026 · [PDF](../paper.pdf) · [Data and code]("
        + aliases["study"]
        + "/grading_results) · [Training protocol]("
        + aliases["study"]
        + "/factorial)",
        "## Abstract",
    ]
    for i, lines in enumerate(pages):
        if i == first_app:
            body.append("## References")
            for author, title0, url in sorted(bib.values()):
                body.append("- " + author + ". [" + title0 + "](" + url + ")")
        formula = False
        for j, line in enumerate(lines):
            if line == r"\[":
                formula = True
                continue
            if line == r"\]":
                formula = False
                continue
            if line.startswith("%alt "):
                body[-1] += " " + line[5:]
                continue
            if not line or formula or line.startswith((r"\label", "%")):
                continue
            if (i, j) in headers:
                body.append(clean(headers[i, j]))
            elif (i, j) in tables:
                kind, no, key, c = tables[i, j]
                alternatives = {
                    "distances": "The nearest example always matched the learner but often missed the grading rule. Each row is one hidden fit. Only distance-to-radius ratios below one admit a decision. SFT denotes reward-weighted supervised fine-tuning and DPO denotes direct preference optimization.",
                    "rates": "The procedures separate within each grading rule. Each trained policy contributes 2,304 replies. Percentages give equal weight to both wordings of each problem. The last row gives the parent rates.",
                    "units": "The two DPO Rescue fits exceed all other fits on the unit marker. A program choosing a reply by checking the last numeric box lands inside their range on both wordings. Counts are out of 576 and 288 replies per setting. Rescue seed two has the higher original rate and the lower reworded rate. The eleven prespecified controls reuse some draws. The last two rows are additional selectors.",
                    "rescue": "An upper cutoff catching all four Rescue fits flags at least five controls. The minimum Rescue rate is 5.86%. Each row gives raw AI-only pass counts and their equally weighted rate. Rows for twelve trained fits and eleven controls are expanded to include each observed setting.",
                }
                label = f"**{kind} {no}.** " + alternatives.get(key, clean(c))
                body.append(label)
                body.append(exhibit(key))
            else:
                body.append(clean(line))
    if any("experiments –" in line for line in body):
        raise ValueError("Invalid command flag in the text edition")
    if seen != set(bib):
        raise ValueError(set(bib) - seen)
    if {t[2] for t in tables.values()} != set(figures):
        raise ValueError("Unmatched table or plot")
    (OUT / "paper.md").write_text("\n\n".join(body) + "\n")
    print(len(pages) - 1, "sections", counters, len(seen), "references")


if __name__ == "__main__":
    build()
