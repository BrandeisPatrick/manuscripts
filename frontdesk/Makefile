SHELL = /bin/sh
PYTHON ?= python3
BUILD ?= .build
export MPLCONFIGDIR = $(abspath $(BUILD))/mpl
export XDG_CACHE_HOME = $(abspath $(BUILD))/cache
export PYTHONDONTWRITEBYTECODE = 1
export SOURCE_DATE_EPOCH = 1798675200
export FORCE_SOURCE_DATE = 1
export TZ = UTC

.PHONY: all exhibits text pdf
all: pdf text

exhibits:
	mkdir -p $(BUILD) $(MPLCONFIGDIR) $(XDG_CACHE_HOME) generated
	$(PYTHON) exhibits.py

pdf: exhibits
	pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode -output-directory=$(BUILD) paper.tex > $(BUILD)/pass1.txt
	cd $(BUILD) && BIBINPUTS="$(CURDIR):" BSTINPUTS="$(CURDIR):" bibtex paper > references.txt
	pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode -output-directory=$(BUILD) paper.tex > $(BUILD)/pass2.txt
	pdflatex -no-shell-escape -halt-on-error -interaction=nonstopmode -output-directory=$(BUILD) paper.tex > $(BUILD)/pass3.txt
	! grep -E 'Overfull|undefined|LaTeX Warning|multiply defined|Package .* Warning' $(BUILD)/paper.log
	cp $(BUILD)/paper.bbl $(BUILD)/paper.pdf .

text: exhibits
	$(PYTHON) edition.py
