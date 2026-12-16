# Minimum-Cost Flow by Adjusting Prices

Working paper, December 16, 2026.

Run `sh build.sh` in this directory with LuaLaTeX, Biber, and the fonts and packages used by the included TCS template. The result is `main.pdf`. The paper does not need the research notes or any graphics files outside this directory.

## Reading the source

* `main.tex` sets the title and input order. The introduction states the scope of each resource bound.
* `scaling.tex` and `identity.tex` give the certificate, initialization and recovery. The input files of `weights.tex` develop the first time bound. The proof using the regret theorem is in `ahk.tex`.
* The deterministic tree implementation runs from `descent.tex` through `implementation.tex`. The randomized variant is in `randomized.tex`.
* `dense.tex` proves Theorem 1.1. It calls the deterministic construction in `densecuts.tex` and the fixed-coordinate optimizer in `denseopt.tex`.
* `wide.tex`, `batch.tex`, `select.tex` and `cycles.tex` give the general PRAM algorithms. `span.tex` describes two examples for fixed normalization.
* `comm.tex`, `planar.tex` and `net.tex` contain the two-party, planar and network proofs. The polynomial local computation bound for scheduling is in `poly.tex`.
* `precision.tex` describes the arithmetic assumptions and cross-references the bit analyses in the model-specific proofs. The simplified sequential randomized algorithm has an arithmetic time bound.

## Component checks

Run `python3 checks.py` and `python3 check_pruning.py` with the standard library. The checks compare path contraction with exhaustive enumeration and evaluate the two examples of Appendix C on selected parameter families. The second script enumerates all minimum sink sides of small pruning instances and checks internal routability by cut inequalities. These tests neither implement the full algorithms nor verify asymptotic bounds.

The technical results are working proofs. The source and figures are AI-generated as described in the paper. No independent human review, priority determination or machine-checked formalization is asserted.
