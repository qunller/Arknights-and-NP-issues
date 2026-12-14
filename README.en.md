# The Complexity of Clearing Generalized Arknights with Few Operators

**ChatGPT and qunller** · Independent research preprint · 13 December 2026

[English PDF](paper-en.pdf) · [English XeLaTeX](paper-en.tex) · [中文论文](paper.pdf) · [中文说明](README.md) · [Lean proof](lean/ArknightsNP.lean)

**Can one operator make a stage easy to solve?** With explicit revisitable paths, even a single operator on a fixed 3-by-4 map can encode 3-SAT. A surviving enemy records an as-yet-unsatisfied clause. If the number of simultaneous enemies is also bounded, the paper's fixed-attribute model admits polynomial-time reachability. The results concern an abstract family of stages, not the released client or any individual stage.

## Reproduce

Run `python verify_release.py` for an isolated check of 13 tests and nine artifacts plus the recorded Lean source hash. This does not invoke Lean. Python 3.10+ and the standard library are sufficient. Run from the repository root without -O. The scripts regenerate tracked results under experiments. Run in a fresh copy to preserve local edits.

~~~sh
python -m unittest -v
python check_cover.py
python check_examples.py
python run_experiments.py
python run_parallel.py
python small_stage.py
python run_fixed.py
~~~

The last command compares 510 formulas against an independent strategy search, checks 3,060 assignment replays and writes [the results](experiments/fixed.csv). See [the stage generator](simulator/fixed.py), [the replay engine](simulator/engine.py) and [example solutions](experiments/fixed_examples.json). Sparse command keys are frames. A value contains an operator ID and a zero-based tile, or null in the second field for retreat.

For each manuscript run the corresponding command twice with XeLaTeX, TikZ, TeX Gyre Pagella, ctex and Fandol available (tested with TeX Live 2025).

~~~sh
xelatex -halt-on-error paper-en.tex
xelatex -halt-on-error paper.tex
~~~

## Verification scope and credit

The Lean file proves an equivalence between SAT and abstract block traces. It also contains cooldown lemmas and arithmetic bounds. Geometry, the global DP schedule, polynomial encoding, and the complexity classification are proved on paper. [Verification log](lean/verification.txt). Lean 4 WebAssembly accepted the source and rejected a deliberately invalid proof. Native Lake was not tested. The stable toolchain tag is not a pinned reproduction of the WebAssembly build.

The requested byline identifies ChatGPT as an AI system. Early project notes were developed with DeepSeek. No affiliation with the game publisher is claimed. The paper has not undergone peer review. See [publication notes](PUBLICATION.md) for the existing licensing statement and its limits.

