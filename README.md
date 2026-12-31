# Learned reweighting vs a mass-matched fixed weighting on MNIST 4 vs 9

[Open the interactive study](https://harsh23kashyap.github.io/reweighting-mass-control/)

A check of one experiment from "Learning to Reweight Examples for Robust Deep Learning" (Mengye Ren, Wenyuan Zeng, Bin Yang, Raquel Urtasun, ICML 2018, arXiv 1803.09050v3), with one added control.

## Question

At 99.5% class imbalance the learned weights mostly push up the rare class. Is the gain over plain training only class mass, or does learned per-example weighting add something a fixed class weight at the same ratio does not?

## Finding

Label: actual local execution, checked by separately implemented local validation.

The control gives each minority example r times a majority example's weight in every batch, where r is the pooled minority to majority weight ratio the learned model assigned in the same trial (median 854, range 81 to 2,489). Over 7 of 7 evaluation trials, the control had 5.89 points more test error than learned reweighting (95% t interval 1.76 to 10.01). Mean test error was 5.3% for learned reweighting, 11.2% for the control and 26.3% for the plain baseline.

Learned reweighting beat the control in 6 of 7 trials (sign test p = 0.125). Trial 2 went the other way: 15.8% against 12.6%.

## What was done

- Reproduced: the paper's MNIST 4 vs 9 setting at 99.5% majority (4,990 training images, 20 of class 4, a balanced 500-image test set per trial), as a PyTorch reimplementation with the released hyperparameters. Learned reweighting beat the baseline in 7 of 7 trials, the paper's ordering.
- Extended and measured: the mass-matched fixed-weight control, under a protocol sealed before the evaluation trials ran (PROTOCOL.md, AMENDMENT-1.md).
- Application: a static site (website/) to pick any of the 7 trials, inspect all 500 test images as a tally sheet for the 3 methods, play through trials, and export a trial as JSON with a checker.

## Install and run

Python 3.12 environment, locked with uv:

```
cd environment && uv sync --frozen && cd ..
export L2RW_MNIST_DIR=<folder with the four MNIST idx gzip files>
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
```

The test suite checks the sha256 of each MNIST file (listed in src/l2rw.py and DATA_AND_LICENSES.md).

- Evaluation cohort (21 runs; 2 h 26 min measured on a loaded laptop CPU): `environment/.venv/bin/python -B scripts/run.py --cohort eval --run-dir results/<new-dir>`
- Primary endpoint: `python3 -B scripts/analyze.py results/eval-run <out.json>`
- Validator (imports nothing from src/ or scripts/): `python3 -B validate/validate_eval.py results/eval-run <out.json>`
- Rerun of chosen trials: `environment/.venv/bin/python -B validate/rerun_trials.py --cohort eval --trials 1 2 3 4 5 6 --run-dir results/<new-dir>`, then `python3 -B validate/compare_partial_rerun.py results/<new-dir> 1 2 3 4 5 6`

scripts/run.py refuses to start the evaluation cohort if any sealed file changed, and no runner overwrites an existing output.

Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1).

## Evidence labels

- actual local execution: the development baseline, the 21 evaluation runs.
- separately implemented local validation: validate/validate_eval.py (15 of 15 checks, 6 of 6 corruption tests rejected).
- clean rerun, partial: trial 0, 3 of 21 runs, exact match. Trials 1 to 6: unrun.
- locally QA checked: the site, 39 of 39 checks.
- awaiting deployment: the hosted site.

## Limits

- One dataset, one imbalance level, one architecture. The paper's noisy-label CIFAR experiments are not tested.
- The baseline (26.3%) is above the roughly 18% read off the paper's Figure 2; inputs are scaled to [0, 1], while the released code multiplies them by 255.
- The control trained 8,000 steps (the released count for fixed weightings), the learned model 4,000.
- r comes from the learned run of the same trial; a class weight tuned on the clean validation set was not run.
- The paired standard deviation (about 4.5 points) was above the 2 points the protocol assumed, so the interval is wider than planned.
- Split indices were not saved.

Full detail: FINDINGS.md, CLAIMS.md, BASELINE_FIDELITY.md.

## Licenses and credits

Our code: MIT (LICENSE). Data and third-party terms: DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md. The released TensorFlow code (Uber Non-Commercial License) was read as a reference and is not included.

Written with AI assistance and checked by the author. Not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
