# Can supplier records support a fair test of graph retrieval?

**Review Ontology · 31 December 2026 · Interim engineering note**

[Read the PDF](paper.pdf) · [Reflowable text](generated/paper.md) · [Figure and table values](generated/figures.md) · [Research source](https://github.com/BrandeisPatrick/review-ontology/tree/cf730b9aa740f1d9536eb4791d28d98c352c22a6)

A procurement team wants to know whether any of five graph systems or a proposed in-house design is worth its cost. This draft asks a necessary earlier question. Can one council's records support the planned test without reusing suppliers across practice and evaluation?

The strictest single-use check filled 258 of 260 places. The allowed reuse of two suppliers within the hidden set made one complete arrangement possible. All 157 firms in the constrained groups were needed. Even a complete match on identifiers cannot establish that a passage contains a required fact. No allocation was kept. No benchmark questions, system scores, rankings or savings estimates are available.

## Reading the evidence

All study counts refer to [research revision `cf730b9aa740f1d9536eb4791d28d98c352c22a6`](https://github.com/BrandeisPatrick/review-ontology/tree/cf730b9aa740f1d9536eb4791d28d98c352c22a6).

- [Goal and controls](https://github.com/BrandeisPatrick/review-ontology/blob/cf730b9aa740f1d9536eb4791d28d98c352c22a6/plan/GOAL.md) and [fixed question mix](https://github.com/BrandeisPatrick/review-ontology/blob/cf730b9aa740f1d9536eb4791d28d98c352c22a6/plan/PLAN.md#3-the-test). The planned test has 60 practice and 200 hidden questions. In the hidden set 95 require linked records.
- [Record inventory](https://github.com/BrandeisPatrick/review-ontology/blob/cf730b9aa740f1d9536eb4791d28d98c352c22a6/checkpoints/02-record-inspection.md#result) and [revised local copy](https://github.com/BrandeisPatrick/review-ontology/blob/cf730b9aa740f1d9536eb4791d28d98c352c22a6/checkpoints/02-local-privacy.md#revised-private-copy). The update records are outside the matching calculation. The edit counts include them. The checks establish local file integrity only.
- [Matching results](https://github.com/BrandeisPatrick/review-ontology/blob/cf730b9aa740f1d9536eb4791d28d98c352c22a6/checkpoints/02-source-capacity.md#result) and [follow-up](https://github.com/BrandeisPatrick/review-ontology/blob/cf730b9aa740f1d9536eb4791d28d98c352c22a6/checkpoints/02-source-capacity.md#follow-up-result). Figure 1 combines 40 notice, 81 two-record and 38 longer slots. The six groups for those categories across both sets share 157 firms under the cautious source rule. Two paired uses give 155 + 2 × 2 = 159 slots. The four rows of Table 1 use the stricter single-use rule.
- [Methods and software](https://github.com/BrandeisPatrick/review-ontology/tree/cf730b9aa740f1d9536eb4791d28d98c352c22a6/work/scripts/inspection). The primary matching and independent subset counts compare the same eligibility conditions. Repeating the underlying calculations requires authorized access to the private inputs. This folder contains only public aggregates and manuscript sources.
- [Prior work](https://github.com/BrandeisPatrick/review-ontology/blob/cf730b9aa740f1d9536eb4791d28d98c352c22a6/work/search/targeted/evidence.md) and [screening record](https://github.com/BrandeisPatrick/review-ontology/blob/cf730b9aa740f1d9536eb4791d28d98c352c22a6/work/search/targeted/README.md#closed-receipts). Claude Haiku 5.5 screened seven public abstracts. A cutoff and its retry are included in the eight calls. The matching used local programs with no paid calls.
- [Open checks](https://github.com/BrandeisPatrick/review-ontology/blob/cf730b9aa740f1d9536eb4791d28d98c352c22a6/checkpoints/02-questions-and-scoring.md). Questions, independent proofs, shortcut tests and scoring checks are still pending. Supplier separation must hold across all roles. A company identifier alone cannot settle that issue.

## Rebuild both editions

Run `make` inside `review-ontology/`. The build needs Python 3.10 or newer, Make, latexmk, pdfLaTeX and BibTeX. Use TeX Live with Latin Modern, Palatino (mathpazo), microtype, booktabs, TikZ, titlesec, fancyhdr, geometry and hyperref. The checked build used Python 3.12.14, latexmk 4.86 and pdfTeX 1.40.26.

`figures.py` checks the transcribed totals, then redraws the chart and table and writes their values. `paper.tex` reads the four section files, generated TeX and bibliography. `reading.py` generates the reflowable edition from those sections, references and aggregate tables. A clean rebuild needs only the Makefile, both Python scripts, paper.tex, references.bib and sections/. It uses no network, models or record files. The checked PDF and bibliography are included.

Two rounds of internal AI review covered the argument, methods, figures and limits. This is a working draft. It has had no external peer review.
