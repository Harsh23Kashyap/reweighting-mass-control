# Exposure ledger

Which data and outcomes were seen before the seal.

- 2026-12-05, timing probe: development trial 100 only. Saw test error after 100 steps for the baseline (50.0%) and the reweighted model (14.8%), and the reweighted model's per-batch weight ratio. No evaluation trial outcome seen.
- 2026-12-05, unit tests: evaluation trial 0 split was built to check class counts (4,990 training images, 20 of class 4; 10 validation; 500 test). No model was trained on it; no error was seen.
- 2026-12-05, discriminating-power check (scripts/power.py): uses only numbers read off Figure 2 of the paper and an assumed standard deviation; no run outcome.
- Evaluation trials 0 to 6: no model outcome seen.
- 2026-12-05, development baseline run (results/dev-run/): development trials 100 and 101 only; test errors seen for baseline and reweighted. No evaluation trial outcome seen. Evaluation cohort started after this at about 20:53 IST.
- 2026-12-05, evaluation cohort (results/eval-run/): trials 0 to 6 run 20:52 to 23:18 IST; outcomes seen after the analysis script (AMENDMENT-1.md) was written.
