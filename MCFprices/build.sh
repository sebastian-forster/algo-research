#!/bin/sh
# Run "sh build.sh" to build the manuscript.
set -eu
cd "$(dirname "$0")"
paper=${1:-main}

# Keep the engine fixed for all passes, including references and page links.
typeset_paper() {
	lualatex -file-line-error -halt-on-error -interaction=nonstopmode "$paper.tex"
}
typeset_paper
biber "$paper"
typeset_paper
typeset_paper
typeset_paper

# When Poppler is installed, show the fonts actually embedded in the PDF.
if command -v pdffonts >/dev/null 2>&1; then
	pdffonts "$paper.pdf"
fi
