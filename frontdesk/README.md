# Did This AI Panel Catch Front-Desk Errors?

**Frontdesk · Working paper · December 2026**

[PDF](paper.pdf) · [Reflowable text](generated/paper.md) · [Methods and evidence](https://github.com/BrandeisPatrick/paper-frontdesk/tree/5c105b792f333d4abc3369a479bc483330023bdd/work/calibration) · [LaTeX source](paper.tex)

**Decision.** Keep the tested panel out of procurement scoring. It missed 22 of 200 deliberately wrong answers and flagged 93 of 400 correct answers. Sonnet, the designated third judge, made no errors on these cases. That result cannot qualify it as a replacement. The one revised test has no accuracy result. Two blank supporting fields failed the required format. No service framework or customer-facing model has been compared.

## Reading guide

| Page | Question |
|---:|---|
| 1 | What would a manager have sent for human review? |
| 2 | What could each judge see, and what counted as an error? |
| 3 | Where did the panel fail, and why is the repair unscored? |
| 4 | What can a buyer reasonably conclude? |

## Evidence and reproduction

- The [first result](https://github.com/BrandeisPatrick/paper-frontdesk/blob/5c105b792f333d4abc3369a479bc483330023bdd/work/calibration/RESULT-01.md) links the threshold decision, joint counts and implementation. [Repair procedure](https://github.com/BrandeisPatrick/paper-frontdesk/blob/5c105b792f333d4abc3369a479bc483330023bdd/work/calibration/REPAIR.md) and [unscored repair](https://github.com/BrandeisPatrick/paper-frontdesk/blob/5c105b792f333d4abc3369a479bc483330023bdd/work/calibration/HOLD-02.md) document the new material, two format failures and usage. The principal test is original checkpoint 2(a), with a separate approval for calibration using Claude. The service comparison remains open.
- The [local evidence folder](evidence/) contains those public aggregates. It cannot reconstruct private material or support a new model run. No model or network access is needed for the build. The first result is scored on 600 answers. The second file contains receipts and charges only.
- [exhibits.py](exhibits.py) checks byte digests and recomputes errors, rates, panel overlap, Wilson intervals, task groups, metering and totals. [figures.py](figures.py) draws Figure 1. The [generated checks](generated/tables.json) expose the derived values. [edition.py](edition.py) builds the text edition from the same sources, representing the figure as a table.
- The provider versions were `claude-haiku-5-5`, `claude-haiku-4-5-20251001` and `claude-sonnet-5-6`. All three were used for calibration only. Per-million batch prices, token counts and prior costs are in the two evidence files. Cost is an estimate at the [published prices](https://platform.claude.com/docs/en/about-claude/pricing) checked on 30 December 2026, New York time.

### Clean build

From a fresh copy of this directory, run `make`. The build requires GNU Make, Python 3.10 or later, Matplotlib, Pandoc 3 with citeproc, pdfLaTeX and BibTeX. A full TeX Live distribution supplies the Times, Helvetica and Courier fonts, microtype, caption, fancyhdr, titlesec, booktabs, natbib and hyperref. No shell escape is needed.

The source includes the bibliography database and the generated bibliography. The build regenerates the exhibits, bibliography, [four-page PDF](paper.pdf) and [Markdown edition](generated/paper.md). Intermediate files stay under `.build/`. A clean build is reproducible from the aggregate files. Individual model responses and answer keys are excluded.

## Review and scope

This is a business working paper. Internal AI-assisted checks covered the design, arithmetic and completeness of the captures. Two rounds of internal manuscript review, with revision between them, covered methods, statistics, wording and figure design. The separate blind human check is pending. There has been no external peer review. All examples were invented and no customer data was used.
