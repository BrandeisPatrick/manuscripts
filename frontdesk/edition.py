"""Create a navigable text edition from the same LaTeX and checked aggregate tables."""
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent
GEN = ROOT / "generated"


def convert(body):
    return subprocess.run(
        ["pandoc", "--from=latex", "--to=gfm", "--wrap=none", "--citeproc",
         "--bibliography=references.bib", "--metadata=reference-section-title:References"],
        input=body, text=True, cwd=ROOT, capture_output=True, check=True)


def main():
    data = json.loads((GEN/"tables.json").read_text())
    body = "\n\n".join((ROOT/f"{stem}.tex").read_text()
                       for stem in ("opening", "methods", "results", "discussion"))
    title = body.split(r"\color{ink}", 1)[1].split(r"\par}", 1)[0]
    subtitle = body.split(r"\itshape ", 1)[1].split(r"\par}", 1)[0]
    body = body.split(r"\begin{abstract}", 1)[1].replace(r"\end{abstract}", "")
    body = r"\section*{Abstract}" + body
    for path in GEN.glob("*.tex"):
        body = body.replace(r"\input{generated/"+path.stem+"}", path.read_text().strip())
    body = body.replace(r"\begin{table}[h!]", r"\begin{table}")
    body = re.sub(r"\\begin\{tabular\*\}\{\\linewidth\}\{@\{\\extracolsep\{\\fill\}\}([a-z]+)@\{\}\}",
                  r"\\begin{tabular}{\1}", body).replace(r"\end{tabular*}", r"\end{tabular}")
    body = re.sub(r"\\begin\{figure\}.*?\\end\{figure\}", "\nREPLACEFIGURE\n", body, flags=re.S)
    body = body.replace(r"\label{tab:tasks}", "").replace(r"\label{fig:decision}", "")
    body = re.sub(r"\\ref\{fig:decision\}", "1", body)
    body = re.sub(r"\\ref\{tab:tasks\}", "1", body)
    body = body.replace(r"\noindent", "").replace(r"\clearpage", "")
    rendered = convert(body)
    if rendered.stderr:
        raise RuntimeError(rendered.stderr)
    lines = ["**Figure 1. Numbers of errors against the limits**", "",
             "| Test | Decision | Missed errors out of 200 | False alarms out of 400 |",
             "|---|---|---:|---:|", "| Limit | Each decision | 14 | 4 |"]
    for key, name in (("vote","Majority"), ("sonnet","Sonnet 5.6"), ("haiku55","Haiku 5.5"),
                      ("haiku45", "Haiku 4.5")):
        r = data["first"][key]
        lines.append(f"| First | {name} | {r['missed']} | {r['false_flags']} |")
    lines.append("\nLower is better. Only the majority and Sonnet alone determine qualification.")
    output = rendered.stdout.replace("REPLACEFIGURE", "\n".join(lines))
    output = re.sub(r"(?m)^</?div[^>]*>$", "", output)
    output = output.replace(r"$\tau$-Bench", "τ-bench")
    output = re.sub(r"\n{3,}", "\n\n", output)
    output = re.sub(r"^(#{1,3}) ",r"#\1 ", output, flags=re.M)
    output = ("# " + title + "\n\n*" + subtitle + "*\n\nFrontdesk · Working paper · December 2026\n\n"
              + "[PDF edition](../paper.pdf) · [Reading guide](../README.md)\n\n" + output)
    (GEN/"paper.md").write_text(output.rstrip()+"\n")


if __name__ == "__main__":
    main()
