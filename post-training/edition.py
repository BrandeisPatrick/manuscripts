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
            expr = (
                m[1].replace(r"\min_{h\leq i}", "min(h ≤ i) ").replace(r"\min(", "min(")
            )
            for a, b in [
                ("L_P", "L(P)"),
                ("L_F", "L(F)"),
                ("_{mj}", "(m,j)"),
                ("_{00}", "₀₀"),
                ("_{01}", "₀₁"),
                ("_{10}", "₁₀"),
                ("_{11}", "₁₁"),
                ("^2", "²"),
                (r"\varepsilon", "ε"),
                (r"d_t", "dₜ"),
                (r"L_t", "Lₜ"),
                (r"\pi", "π"),
                (r"\boxed{19}", "19 inside a box"),
                ("10^{-10}", "10⁻¹⁰"),
                ("2^k", "2ᵏ"),
                ("t^3", "t³"),
                ("t^2", "t²"),
                ("t^6", "t⁶"),
                (r"\log", " log"),
                ("1.9^4", "1.9⁴"),
                (r"\lambda", "λ"),
                (r"\beta", "β"),
                (r"\max", "max"),
                (r"\exp", "exp"),
                (r"\mid", " | "),
                (r"\pm", "±"),
                (r"\approx", "≈"),
                (r"\propto", " ∝ "),
                (r"\Gamma", "Γ"),
                ("_0", "₀"),
                (r"\to", "→"),
                (r"\times", "×"),
                (r"\cdot", "·"),
                (r"\Delta", "Δ"),
                (r"\geq", "≥"),
                (r"\leq", "≤"),
                (r"\delta", "δ"),
                (r"\mid ", " | "),
                (r"\Pr", "Pr"),
                (r"\varepsilon_*", "ε*"),
                (r"\sum_j", "Σⱼ "),
                (r"\min_{h\le i}", "min(h ≤ i) "),
                (r"\ldots", "…"),
            ]:
                expr = expr.replace(a, b)
            expr = expr.replace(r"\varepsilon_*", "εₘᵢₙ").replace("ε*", "εₘᵢₙ")
            expr = expr.replace("_{ts}", "ₜₛ")
            expr = re.sub(
                r"_\{([ihj]+)\}",
                lambda z: z[1].translate(str.maketrans("ihj", "ᵢₕⱼ")),
                expr,
            )
            return (
                expr.strip()
                .replace("-", "−")
                .replace("_i", "ᵢ")
                .replace("_j", "ⱼ")
                .replace("_b", "(b)")
                .replace("_1", "₁")
                .replace("_2", "₂")
                .replace("_3", "₃")
            )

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
            result.append(row(cells))

        def link(file):
            f = file if file.endswith(".gz") else file + ".csv"
            folder, name = f.split("/")
            return (
                "["
                + name
                + "]("
                + aliases["sources"]
                + "/"
                + folder
                + "/results/"
                + name
                + ")"
            )

        result.extend(["", "Source data · " + " · ".join(map(link, table["source"]))])
        return "\n".join(result)

    body = [
        "# " + title,
        "OpenBench · Working paper · December 2026 · [PDF](../paper.pdf) · [Data and code]("
        + aliases["study"]
        + "/cutoffs) · [Grading experiments]("
        + aliases["study"]
        + "/graders) · [Probe]("
        + aliases["study"]
        + "/probe)",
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
                label = f"**{kind} {no}.** " + clean(c)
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
