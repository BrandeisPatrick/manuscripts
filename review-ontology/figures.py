"""Rebuild the aggregate figure and table with Python 3. No input files."""
from pathlib import Path

OUT=Path(__file__).resolve().parent/'generated'
OUT.mkdir(exist_ok=True)
# Transcribed from checkpoints/02-source-capacity.md at cf730b9.
# Field, notice, two, longer, collection, missing.
practice=(8,10,16,8,8,10)
hidden=(25,30,65,30,20,30)
availability=157
paired=2
distinct=258
rows=[('Broad','Record ID',260),('Broad','Source type',260),
      ('Cautious','Record ID',260),('Cautious','Source type',258)]
counts=tuple(a+b for a,b in zip(practice,hidden))
focus=counts[1:4]
need=sum(focus)
total=sum(counts)
assert sum(practice)==60 and sum(hidden)==200 and total==260
assert focus==(40,81,38) and need==159
assert need-availability==paired and total-distinct==paired
assert distinct==rows[-1][2] and availability-paired+2*paired==need

def chart():
    # Equal horizontal units on both rows. Explicit labels survive grayscale.
    first=r"""\begin{center}
\begin{tikzpicture}[x=1cm,y=1cm,font=\small\sffamily]
\node[anchor=west,inner sep=0pt,font=\sffamily\bfseries] at (0,1.35) {Notice and linked questions compete for the same suppliers};
\node[anchor=west,inner sep=0pt] at (0,0.63) {Slots};
\node[anchor=west,inner sep=0pt] at (0,-0.21) {Suppliers};
"""
    x=lambda n: 2.03+12.82*n/need
    start=0
    for number,word,shade in zip(focus,('notice','(2 rows)','(3--4 rows)'),('ink','accent','muted')):
        end=start+number
        first+=rf"\fill[{shade}] ({x(start):.4f},.31) rectangle ({x(end):.4f},.95);"+"\n"
        first+=rf"\node[white,font=\small\sffamily\bfseries] at ({x((start+end)/2):.4f},.63) {{{number} {word}}};"+"\n"
        if start:
            first+=rf"\draw[white,line width=1.2pt] ({x(start):.4f},.31)--({x(start):.4f},.95);"+"\n"
        start=end
    first+=rf"""
\fill[light] (2.03,-.53) rectangle ({x(availability):.4f},.11);
\draw[ink,line width=.5pt] ({x(availability):.4f},-.53) rectangle ({x(need):.4f},.11);
\node[anchor=west,inner sep=0pt] at (2.22,-.21) {{Potential suppliers under the cautious source screen}};
\node[anchor=east,inner sep=0pt,font=\sffamily\bfseries] at (15.93,.63) {{{need}}};
\node[anchor=east,inner sep=0pt,font=\sffamily\bfseries] at (15.93,-.21) {{{availability}}};
\draw[ink,thin] ({x(availability+paired/2):.4f},-.53)--++(0,-.34)--++(-.53,0);
\node[anchor=east,inner sep=0pt] at (14.11,-.87) {{Short by {paired} with one use per firm}};
\end{{tikzpicture}}
\end{{center}}
{{\small\textbf{{Figure 1.}} The {need} slots combine practice and hidden questions. The 38 longer slots call for three or four records. The other {total-need} slots cover fields, collections and missing facts.\par}}
"""
    return first

def table():
    head=r"""\begin{center}
\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}llrr@{}}
\toprule
\textbf{Supplier screen} & \textbf{Linked records must differ by} & \textbf{Slots filled} & \textbf{Shortfall}\\
\midrule
"""
    for name,units,n in rows:
        head+=rf"{name} & {units} & {n} of {total} & {total-n} \\"+"\n"
    return head+r"""\bottomrule
\end{tabular*}
\end{center}
{\small\textbf{Table 1.} Maximum slots with one supplier per slot and no supplier used twice. Only the last row falls short. The later two-use check is separate.\par}
"""

def values():
    doc="""# Figure and table values

Source [revision cf730b9](https://github.com/BrandeisPatrick/review-ontology/blob/cf730b9aa740f1d9536eb4791d28d98c352c22a6/checkpoints/02-source-capacity.md).

## Figure 1. Slots and distinct suppliers

| Question type | Practice | Hidden | Total |
|---|---:|---:|---:|
"""
    for label,a,b in zip(('Field','Notice','Two records','Three or four records','Collection','Missing fact'),practice,hidden):
        doc+=f'| {label} | {a} | {b} | {a+b} |\n'
    doc+=f"""
The notice and two linked categories need {need} slots. Their union has {availability} eligible suppliers under the cautious source screen. The other categories need {total-need} slots. Eligibility overlaps, so individual category counts do not sum to the union.

## Table 1. Distinct suppliers, single use

| Screen | Linked records must differ by | Maximum filled | Gap |
|---|---|---:|---:|
"""
    for label,u,n in rows:
        doc+=f'| {label} | {u} | {n} | {total-n} |\n'
    doc+=f"""
## Follow-up under the two-use rule

The check found 57 candidates and one arrangement in which two firms each covered two different hidden slots on distinct records. The {availability} suppliers in the constrained groups then cover {availability-paired} single uses plus {2*paired} paired uses. Counting all groups, {distinct} distinct anchors fill {total} structural slots. This does not verify the answers.
"""
    return doc

if __name__=='__main__':
    for name,content in [('chart.tex',chart()),('table.tex',table()),('figures.md',values())]:
        (OUT/name).write_text(content,encoding='utf-8')
