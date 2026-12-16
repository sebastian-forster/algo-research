#!/bin/sh
# Usage: sh build.sh [paper] [standard|accessible|both]
# The standard build respects the draft or final option in the manuscript.
set -eu
cd "$(dirname "$0")"
paper=${1:-main}
paper=${paper%.tex}
mode=${2:-standard}
case "$paper" in
	''|[-.]*|*[!A-Za-z0-9._\ -]*)
		echo 'Use the base name of a .tex file in this directory.' >&2
		exit 2 ;;
esac
if [ ! -f "$paper.tex" ]; then
	echo "Missing $paper.tex" >&2
	exit 2
fi

typeset_paper() {
	lualatex -file-line-error -halt-on-error -interaction=nonstopmode \
		-jobname="$job" "$source"
}

build_edition() {
	job=$paper
	source="$paper.tex"
	if [ "$1" = accessible ]; then
		job="$paper-accessible"
		source="\input{tcs-accessible.tex}\input{$paper.tex}"
	fi
	typeset_paper
	biber "$job"
	typeset_paper
	typeset_paper
	typeset_paper
	if command -v pdffonts >/dev/null 2>&1; then
		pdffonts "$job.pdf"
	fi
}

case "$mode" in
	standard|accessible) build_edition "$mode" ;;
	both) build_edition standard; build_edition accessible ;;
	*) echo 'Usage: sh build.sh [paper] [standard|accessible|both]' >&2; exit 2 ;;
esac
