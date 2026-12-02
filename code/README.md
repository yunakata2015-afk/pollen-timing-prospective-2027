# Code — reference implementation

These files are the reference implementation that defines the frozen model
mathematics for the 2027 prospective validation (see
`protocol/prospective-protocol-2027.md`).

- `poolrun.py` — pooled cumulative-temperature rule and climatology
  predictions (structures A/B, coverage exclusion), as used for the
  2007–2021 training and the 2024–2026 time-split test.
- `calib.py` — Platt (logistic) calibration fitted on leave-one-year-out
  training predictions; produces the frozen maps in
  `protocol/calibration_maps.json`.
- `requirements.txt` — pinned environment used for the pool run
  (Python, Google Colab / local venv).

The daily prospective runner (JMA forecast collection, daily probability
computation, Drive save, daily push) is added at the December 2026 freeze.
Staged 2026-11-20; pushed with the freeze commit.
