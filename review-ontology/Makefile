# Rebuild both editions from the same source text and aggregate counts.
export SOURCE_DATE_EPOCH := 1798675200
export FORCE_SOURCE_DATE := 1
.PHONY: all
all:
	python3 -I -B figures.py
	latexmk -norc -pdf -interaction=nonstopmode -halt-on-error paper.tex
	python3 -I -B reading.py
