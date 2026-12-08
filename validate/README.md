# validate

Written separately from src/ and scripts/ and imports neither.

- validate_eval.py: recomputes every test error from the 500 saved predictions per run, the paired differences, interval, sign test and outcome, checks receipts and the seal, and runs 6 corruption tests. Usage: `python3 -B validate/validate_eval.py results/eval-run <out.json>`.
- rerun_trials.py: scripts/run.py plus a --trials filter.
- compare_partial_rerun.py: compares rerun trials with results/eval-run by the protocol's tolerances; RERUN_OUT sets the output file.
- compare_rerun.py: the same for a full 21-run rerun.
