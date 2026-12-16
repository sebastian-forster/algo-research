# Minimum-Cost Flow by Adjusting Prices

Working paper, December 16, 2026.

## Building the paper

Use a recent LuaLaTeX with LaTeX tagging support, LuaMML, Biber, and the fonts and packages required by the bundled TCS template. From this directory, run `sh build.sh main both`. The two editions use the same manuscript and pseudocode.

* `sh build.sh main standard` produces `main.pdf`, the compact edition.
* `sh build.sh main accessible` produces `main-accessible.pdf`, a tagged PDF 2.0 reading copy with MathML, text alternatives for the drawings, and explicit endings for algorithm blocks. Its pagination and algorithm line numbers can differ. The tagged edition has not been certified for PDF/UA conformance.

The archive includes `diagrams.pdf`. To change a drawing, edit its TikZ source in `diagrams.tex`, run `lualatex diagrams.tex` twice and rebuild the paper. Keep the page order and check the corresponding text alternative in the manuscript. The diagrams file is an input to the paper. Its numbered pages are drawings without the surrounding captions.

## Reading the source

* `main.tex` sets the title and input order. Section 1 states the scope of each resource bound.
* Section 2 derives the price method. `identity.tex` gives the price certificate, `hek.tex` distinguishes the comparator in exponential weights from the oracle that generates affine losses, and `learner.tex` and `projected.tex` specialize the method to flows. Equation (10) measures the exact cost of a move.
* `scaling.tex` and `weights.tex` develop the split graph and the scaling argument. Section 2.6 relates a price change to the finite multiplicative update of Arora, Hazan and Kale. The deterministic tree implementation runs from `descent.tex` through `implementation.tex`. The randomized variant is in `randomized.tex`.
* Section 3 in `dense.tex` proves Theorem 1.1 using the deterministic cut construction in `densecuts.tex` and the optimizer in `denseopt.tex`. Lemma 3.9 detects universal bounds directly from the final trial amounts.
* Section 4 in `wide.tex`, `batch.tex`, `select.tex` and `cycles.tex` gives the general PRAM algorithms. Sections 5 and 6 in `planar.tex` and `comm.tex` give the planar and two-party proofs.
* Section 7 in `net.tex` includes `poly.tex` as Section 7.5. Algorithm 33 chooses deterministic delays for the rounding passes. The accompanying proof also bounds local bit computation.
* Section 8 in `optface.tex` proves Corollary 1.7 for all five models. Figure 19 and Algorithm 34 describe the reduction. Section 9 in `conclusion.tex` discusses open problems.
* Appendix A in `precision.tex` covers arithmetic, comparisons and certification and points to the bit analyses in the model-specific proofs.
* Appendix B in `primal.tex` reconstructs batches of primal steps from the accepted divisions of Section 6. Appendix C in `cutgame.tex` proves the conditional implication from a deterministic cut player.

The separate companion *Two Notes on Price Adjustment* contains the examples limiting simultaneous price changes and an alternative arithmetic implementation of the projected algorithm using dynamic cuts. Its source bundle includes the diagnostic scripts for those examples.

## Component checks

These scripts require Python 3 and its standard library.

* `python3 checks.py` compares signed path contraction with exhaustive enumeration.
* `python3 check_pruning.py` enumerates all minimum sink sides of small pruning instances and checks internal routability by cut inequalities.
* `python3 checks_projected.py` compares the projected method with exhaustive optimization on small instances, using floating-point search and exact rounding.
* `python3 check_transfers.py` checks side selection, compares the optimal-face construction with enumeration on the complete directed unit triangle and tests price rounding on a signed rational grid.

These are component tests. They do not verify the full algorithms or asymptotic bounds.

The technical results are working proofs. The source and figures are AI-generated as described in the paper. No independent human review, priority determination or machine-checked formalization is asserted.
