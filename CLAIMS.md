# Claims

Every sentence and number that may appear on the site or in the email. Evidence paths are relative to the package root.

## C1

Over 7 of 7 evaluation trials, the mass-matched control had higher test error than the learned reweighting by a mean of 5.89 percentage points (95% interval 1.76 to 10.01).

- Label: separately implemented local validation
- Evidence: results/primary-endpoint.json#/mean_diff_pp, results/primary-endpoint.json#/ci95, results/eval-validation.json
- Display values: 7, 7, 5.89, 95, 1.76, 10.01

## C2

The learned reweighting was better in 6 of 7 trials; the two-sided sign test gives p = 0.125.

- Label: actual local execution
- Evidence: results/primary-endpoint.json#/per_trial, results/primary-endpoint.json#/sign_test_p
- Display values: 6, 7, 0.125

## C3

Mean test error over the 7 trials: learned reweighting 5.3%, mass-matched control 11.2%, plain baseline 26.3%.

- Label: actual local execution
- Evidence: results/primary-endpoint.json#/per_trial
- Display values: 7, 5.3, 11.2, 26.3

## C4

The control gave each minority example r times a majority example's weight, with r taken from the learned run of the same trial; the median r was 854 (range 81 to 2,489).

- Label: actual local execution
- Evidence: results/primary-endpoint.json#/median_ratio_r, results/primary-endpoint.json#/per_trial
- Display values: 854, 81, 2,489, 2489

## C5

Trial 2 went the other way: 15.8% test error for the learned reweighting against 12.6% for the control.

- Label: actual local execution
- Evidence: results/primary-endpoint.json#/per_trial/2
- Display values: 2, 15.8, 12.6

## C6

The learned reweighting beat the plain baseline in 7 of 7 trials by a mean of 21.1 points, the paper's ordering; the baseline's 26.3% is above the roughly 18% read off the paper's Figure 2.

- Label: actual local execution
- Evidence: results/primary-endpoint.json#/per_trial, BASELINE_FIDELITY.md
- Display values: 7, 7, 21.1, 26.3, 18, 2

## C7

The paired standard deviation was about 4.5 points, against 2 points assumed when 7 trials were fixed.

- Label: actual local execution
- Evidence: results/primary-endpoint.json#/per_trial, PROTOCOL.md
- Display values: 4.5, 2, 7

## C8

A clean rerun of trial 0 (3 of 21 runs) matched the original test errors exactly; trials 1 to 6 were not rerun.

- Label: clean rerun
- Evidence: results/rerun.json#/compared, results/rerun.json#/unrun_trials
- Display values: 0, 3, 21, 1, 6

## C9

Setting: MNIST 4 vs 9 at a 99.5% majority, 4,990 training images with 20 of class 4, a balanced 500-image test set per trial.

- Label: actual local execution
- Evidence: PROTOCOL.md
- Display values: 4, 9, 99.5, 4,990, 20, 500

## C10

Per-trial test error in %, learned reweighting / mass-matched control / plain baseline: trial 0: 3.0 / 12.6 / 26.4; trial 1: 2.2 / 8.4 / 26.6; trial 2: 15.8 / 12.6 / 26.2; trial 3: 2.8 / 13.4 / 32.6; trial 4: 4.8 / 10.4 / 23.2; trial 5: 3.8 / 10.4 / 25.2; trial 6: 4.6 / 10.4 / 24.2.

- Label: actual local execution
- Evidence: results/primary-endpoint.json#/per_trial
- Display values: 0, 1, 2, 3, 4, 5, 6, 3.0, 12.6, 26.4, 2.2, 8.4, 26.6, 15.8, 26.2, 2.8, 13.4, 32.6, 4.8, 10.4, 23.2, 3.8, 25.2, 4.6, 24.2

## C11

Of each trial's 500 test images, the number only the learned reweighting got right and the number only the control got right: trial 0: 58 and 10; trial 1: 41 and 10; trial 2: 60 and 76; trial 3: 60 and 7; trial 4: 29 and 1; trial 5: 42 and 9; trial 6: 42 and 13; 458 in total.

- Label: actual local execution
- Evidence: results/eval-run/ours-trial0.json#/test_pred_correct, results/eval-run/massmatch-trial0.json#/test_pred_correct, results/primary-endpoint.json#/per_trial
- Display values: 500, 58, 10, 41, 60, 76, 7, 29, 1, 42, 9, 13, 458
