"""Typeset the same manuscript as GitHub Markdown. Uses Python 3.10+ only."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent


def read(name):
    return (ROOT / name).read_text(encoding="utf-8").strip()


def section(name):
    text = read(f"sections/{name}.tex")
    text = re.sub(r"\\section\{([^}]+)\}", r"## \1", text)
    text = re.sub(r"\\textbf\{([^}]+)\}", r"**\1**", text)
    text = re.sub(r"\\href\{([^}]+)\}\{([^}]+)\}", r"[\2](\1)", text)
    text = re.sub(r"\\cite\{([^}]+)\}", citation, text)
    if "\\" in text or "{" in text or "}" in text:
        raise ValueError("unhandled markup")
    return text


bib = read("references.bib")
authors = {"musique": "Harsh Trivedi", "wang": "Pengyu Wang",
           "specs": "Mateusz Czyżnikiewicz"}
references = []
by_id = {part.split(",")[0]: part for part in re.split(r"@\w+\{", bib)[1:]}


def citation(match):
    key = match[1]
    entry = by_id[key]
    title = re.search(r"title = \{(.+)\},", entry)[1].replace("{", "").replace("}", "")
    year = re.search(r"year = \{(\d+)\}", entry)[1]
    url = re.search(r"\\href\{([^}]+)\}", entry)[1]
    source = f"{authors[key]} et al. ({year}). [{title}]({url})."
    if source not in references:
        references.append(source)
    return f"[[{references.index(source)+1}]]({url})"


title = re.search(r"pdftitle=\{([^}]+)\}", read("paper.tex"))[1]
values = read("generated/figures.md").split("\n## ")
figure, table = ["## " + item.strip() for item in values[1:3]]
article = [
    f"# {title}",
    "**Review Ontology · Working draft · 31 December 2026 · Engineering feasibility only**",
    "[PDF](../paper.pdf) · [Figure values](figures.md) · [Reading guide](../README.md)",
    section("decision"), figure, section("finding"), section("method"), table,
    "Each supplier could be used once in this table. Only the last row fell short. "
    "The later check with two paired uses was separate.",
    section("limits"), "## References",
    "\n".join(f"{i}. {item}" for i, item in enumerate(references, 1))
]
assert len(references) == len(by_id) == 3
(ROOT / "generated/paper.md").write_text("\n\n".join(article) + "\n", encoding="utf-8")
