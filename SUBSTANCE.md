# Substance

## What an expert learns

At 99.5% imbalance on MNIST 4 vs 9, a fixed class weighting matched to the learned weights' own minority to majority ratio still had 5.89 points more test error than learned reweighting over 7 trials (95% interval 1.76 to 10.01), so class mass alone does not account for the gain in this setting.

## Strongest objection

The control is one fixed r per trial taken from the learned run, trained 8,000 steps; a class weight tuned directly on the clean validation set, or a schedule that changes r over training, might close the gap, and with 7 trials, one reversal (trial 2) and a sign test at p = 0.125, the evidence rests on the t interval.

## Auditor verdict

Accept. All 11 claims trace to results/primary-endpoint.json, the per-image run files, results/rerun.json or PROTOCOL.md, and their numbers recompute from those files. The finding is a measured negative for the class-mass explanation at one imbalance level, with its denominator (7 trials), its reversal (trial 2) and its weak sign test (p = 0.125) stated beside it; that is enough substance for a share-only first contact, not a general claim about class weighting.
