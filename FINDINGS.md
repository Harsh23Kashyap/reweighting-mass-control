# Findings: is the reweighting gain at 99.5% imbalance more than class mass?

Paper: Mengye Ren, Wenyuan Zeng, Bin Yang, Raquel Urtasun, "Learning to Reweight Examples for Robust Deep Learning", ICML 2018 (arXiv 1803.09050v3). Setting: MNIST 4 vs 9, 99.5% majority (class 9), 4,990 training images with 20 of class 4, a balanced 500-image test set per trial. PyTorch reimplementation, not the released TensorFlow code.

## Primary result

Label: actual local execution, checked by separately implemented local validation.

Over 7 of 7 evaluation trials, the mass-matched control had higher test error than the learned reweighting by a mean of 5.89 percentage points (95% t interval 1.76 to 10.01, 6 degrees of freedom). This meets the registered H1 target (mean above 2 points, lower bound above 0). The learned reweighting was better in 6 of 7 trials; the two-sided exact sign test gives p = 0.125, so the sign test alone does not reach 0.05.

The control: each minority example got r times the weight of a majority example in every batch, with r the pooled minority to majority weight ratio the learned model assigned in the same trial. The median r over the 7 trials was 854 (range 81 to 2,489), well above the registered floor of 2, so the comparison tests the mechanism.

Mean test error over the 7 trials:

- Learned reweighting: 5.3% (per trial 3.0, 2.2, 15.8, 2.8, 4.8, 3.8, 4.6).
- Mass-matched control: 11.2% (per trial 12.6, 8.4, 12.6, 13.4, 10.4, 10.4, 10.4).
- Plain baseline: 26.3% (per trial 26.4, 26.6, 26.2, 32.6, 23.2, 25.2, 24.2).

Discordant test images (one method right, the other wrong) summed to 458 over the 7 trials, against a floor of 20.

Fidelity: the learned reweighting beat the plain baseline in 7 of 7 trials, by a mean of 21.1 points, which is the paper's ordering. The learned model's level (5.3%) is near the roughly 4% read off the paper's Figure 2. The baseline (26.3%) is above the roughly 18% read off that figure; the development baseline (2 trials, 26.3%) was also above it and inside the registered band.

## What failed or went the other way

- Trial 2: the learned reweighting had 15.8% test error against 12.6% for the control, a difference of minus 3.2 points.
- The paired standard deviation was about 4.5 points, not the 2 points assumed when the protocol fixed 7 trials, so the interval is about twice as wide as planned.

## Limits

- One dataset, one imbalance level (99.5%), one architecture, the released hyperparameters. Nothing here tests the paper's noisy-label CIFAR experiments.
- The control ran 8,000 steps (the released count for fixed weightings) and the learned model 4,000 steps, as in the released code.
- The control takes r from the learned run of the same trial, so it uses the clean validation set only through one number. A control tuned over r directly was not run.
- The released code multiplies inputs by 255 before the model; this reimplementation scales inputs to [0, 1].
- Split indices were not saved, so the validator could not check the splits from outputs.
- Figure 2 values are read off a plot image and are approximate.

## Rerun

Label: clean rerun, partial. Trial 0 was rerun for all 3 methods (3 of 21 evaluation runs) in the same locked environment with empty caches. All 3 test errors matched the originals exactly (0.0 points apart), and the 500 per-image predictions were identical.

## Unrun

- Trials 1 to 6 of the clean rerun (18 of 21 runs, roughly 1.5 to 2 hours at the measured load):
  `cd <workspace>/toolkit && PYTHONDONTWRITEBYTECODE=1 XDG_CACHE_HOME=./results/rerun-cache TORCH_HOME=./results/rerun-cache python3 -m prt heavy -- ./environment/.venv/bin/python -B ./validate/rerun_trials.py --cohort eval --trials 1 2 3 4 5 6 --run-dir ./results/rerun-2`
- The cohort-mean rerun tolerance (1 point on the mean) is not checked, since it needs all 7 trials.
- Other imbalance levels, a control tuned over r, and the released TensorFlow code were not run.

## Evidence

results/primary-endpoint.json, results/eval-validation.json, results/rerun.json, results/eval-run/, BASELINE_FIDELITY.md, PROTOCOL.md, AMENDMENT-1.md.
