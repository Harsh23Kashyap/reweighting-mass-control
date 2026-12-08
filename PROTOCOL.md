# Protocol: is the reweighting gain at 99.5% imbalance more than class mass?

## Status at registration

UNRUN; locally frozen on 2026-12-05. The development baseline has not run either (BASELINE_FIDELITY.md, Verdict). No evaluation outcome has been seen (results/exposure-ledger.md).

## Question

On MNIST 4 vs 9 at a 99.5% majority proportion, does learning-to-reweight (Ren et al., ICML 2018, Algorithm 1) reach lower test error than a fixed class weighting that gives minority examples the same average weight relative to majority examples as the learned weights did?

## Hypothesis

Eq. 12 of the paper makes an example's weight the alignment of its gradient with the clean validation gradient, which under 200:1 imbalance mostly moves weight onto the minority class. H1: the per-example choice adds to that, so the reweighted model's test error is lower than the mass-matched control's by more than 2 percentage points. H0: the difference is within 2 points (class mass explains the gain). The control beating the reweighted model by more than 2 points is reported as a third outcome.

## Data

MNIST idx files (sha256 in FEASIBILITY.md and src/l2rw.py), digits 4 (label 0, minority) and 9 (label 1, majority). Per trial, the released split procedure: 4,990 training images (20 of class 4), a balanced clean validation set of 10 images taken from the training pool, and a balanced 500-image test set.

## Evaluation cohort

Trials 0 to 6 (7 trials), seeds (trial * 123456789) mod 100000. The rule is fixed now. The development slice is trials 100 and 101 and is the only data usable before the seal. Seven is the smallest count whose 95% interval half-width on the mean paired difference is at most 2 points if the paired-difference standard deviation is 2 points (scripts/power.py). That standard deviation is an assumption, not a measurement, because the development slice has not run.

## Methods

Reweighted model ("ours"): Algorithm 1 as in src/l2rw.py, 4,000 steps, batch 100, SGD momentum 0.9, learning rate 1e-3 halved after half the steps, lookahead step size 1. It records the pooled minority to majority weight ratio r: the mean weight per minority example over all steps divided by the mean weight per majority example.

Mechanism check: r is reported per trial. The class-mass explanation needs r well above 1; if the median r over the 7 trials is at most 2, the mass-matched control is close to plain training and the comparison does not test the mechanism (see Failure handling).

## Control

Mass-matched static weighting ("massmatch"): in every batch each minority example gets r times the weight of a majority example, normalised to sum 1, with r taken from the reweighted run of the same trial. Same model, optimiser, split, seed, 8,000 steps (the released step count for non-learned weightings). It uses the same clean validation information only through r, which is the strongest class-level control available from the same inputs. The plain baseline (uniform weights, 8,000 steps) is also run as the fidelity reference.

## Primary endpoint

Paired difference in test error, massmatch minus ours, averaged over the 7 trials, in percentage points. Numerical target for H1: mean difference above 2 points with the 95% interval lower bound above 0.

## Analysis plan

- Independent unit: the trial (one split and seed). The 500 test images within a trial are not independent units across methods and are not pooled across trials.
- Clustering: none beyond the trial; each trial contributes one paired difference.
- Minimum detectable effect and sample size: with 7 trials and an assumed paired standard deviation of 2 points, the 95% interval half-width is about 1.85 points (t with 6 degrees of freedom, 2.447); a true difference of about 2 points is the smallest resolvable one.
- Discordant-pair floor: per trial, count test images that one method gets right and the other wrong. If the total over 7 trials is under 20, the endpoint is reported as not resolved.
- Equivalence margin for a tie: 2 percentage points. Tie when the whole 95% interval lies within minus 2 to plus 2.
- Method: mean paired difference with a t interval (6 degrees of freedom); a two-sided exact sign test over the 7 trials as a check.
- Seeds: fixed by the trial rule above; torch seed equals the trial seed.
- Inconclusive: the interval crosses plus or minus 2 without lying inside the margin, or the discordant-pair floor is not met.

## Secondary measures

- Baseline minus ours paired difference (fidelity: the paper's ordering).
- r per trial and its median.
- Training accuracy per method.
- Wall time per run.

## Costs

Measured under load on 2026-12-05 (1-minute load average 38 to 86 on 14 cores): about 0.6 s per baseline step and 1.6 s per reweighted step. Per trial: 4,000 reweighted steps plus two runs of 8,000 static steps, about 107 plus 160 minutes, so about 31 hours for 7 trials at that load. Cost on an idle machine is not measured.

## Rerun tolerance

A clean rerun of the same trials should give the same per-trial test errors to within 1 point (CPU float nondeterminism) and the same sign of the primary endpoint; a mean paired difference that moves by more than 1 point is recorded as a rerun discrepancy.

## Failure handling

- A failed run keeps its receipt and progress line; the runner stops. A fix is an AMENDMENT-n.md and a new run directory; no result file is overwritten.
- If the development baseline fails the ordering tolerance in BASELINE_FIDELITY.md, the evaluation cohort is not run and an amendment is written.
- If the median r is at most 2, the primary endpoint is still reported but labelled as not testing the mechanism.
- If r is undefined for a trial (no majority weight at all), that trial's massmatch run is not run and the trial is reported as missing.

## Validation scope

One imbalance level (99.5%), one dataset, one architecture, the released hyperparameters. The result says nothing about the paper's noisy-label CIFAR experiments or other imbalance levels.

## Unrun

- Development baseline: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run.py --cohort dev`
- Evaluation cohort (extension): `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run.py --cohort eval`
- Analysis script for the primary endpoint: not written yet; it must follow the Analysis plan above.
