# Baseline fidelity

Sections Reported, Ours and Tolerance were written on 2026-12-05 before any baseline run through the runner.

## Reported

Ren et al., ICML 2018, arXiv 1803.09050v3, Section 4.1 and Figure 2 (page 6). MNIST 4 vs 9, 5,000 training images, 99.5% majority (class 9). Test error read off the plot image, approximate: plain Baseline near 18%, the reweighted model ("Ours") near 4%. The text says the reweighted model's error rises "around 2%" at 200:1. Figure 2 averages 10 runs; error bars are drawn but not readable as numbers. The authors release code but no outputs, logs or checkpoints, so there is nothing to replay; the baseline is a small fresh run.

## Ours

- PyTorch reimplementation (src/l2rw.py), not the released TensorFlow 1.10 code.
- Settings follow the released code where it differs from the paper text: SGD with momentum 0.9, learning rate 1e-3 halved after half the steps, batch 100, 8,000 steps for the baseline and 4,000 for the reweighted model, lookahead step size 1, the released split procedure (5,000 training images minus 10 balanced validation images, so 4,990 training images with 20 of class 4; a 500-image balanced test set), the released seed rule (trial * 123456789) mod 100000.
- Inputs are scaled to [0, 1]; the released code multiplies by 255 again before the model. This difference is kept and noted.
- Development slice: trials 100 and 101, which are outside the evaluation trials 0 to 6.
- Each development run reports test error on its own 500-image test set.

## Tolerance

Stated before running. On the mean of the two development trials:

- Ordering: baseline test error minus reweighted test error is at least 5 percentage points.
- Reweighted test error is at most 10%.
- Baseline test error is at least 8%.

All three hold: within tolerance. Ordering holds but a level is outside its band: discrepancy, recorded, and the protocol still runs because the primary endpoint is a within-implementation comparison. Ordering fails: the extension is not run as planned and an amendment is written.

## Verdict

Not reached in this stage. The development baseline was not run through the runner: the time box was 20 minutes and the machine was shared, with a 1-minute load average between 38 and 86 during this stage.

Timing probe (authored diagnostic, not the baseline, no receipt): one ad hoc command on 2026-12-05 at about 18:00 trained development trial 100 for 100 steps of each method on 4 threads. Wall time was 169 s for the baseline and 280 s for the reweighted model. After 100 steps the baseline's test error was 50.0% (250 of 500, it predicted the majority class for every image) and the reweighted model's was 14.8% (74 of 500). A second probe measured about 0.6 s per baseline step and about 1.6 s per reweighted step under load (forward-backward plus weight computation), so a full development pair (8,000 plus 4,000 steps) needs about 80 plus 107 minutes at that load.

Command to run the development baseline (unrun):

```
cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run.py --cohort dev
```

### Verdict, development run (2026-12-05, results/dev-run/)

Within tolerance. Run through the runner under prt heavy, 18:28 to 20:51 IST, exit 0, 4 receipts in results/dev-run/receipts/.

- Trial 100: baseline 28.2% test error (141 of 500), reweighted 4.2% (21 of 500).
- Trial 101: baseline 24.4% (122 of 500), reweighted 3.4% (17 of 500).
- Mean of the 2 trials: baseline 26.3%, reweighted 3.8%, ordering gap 22.5 points.
- Checks: gap at least 5 points, yes; reweighted at most 10%, yes; baseline at least 8%, yes.
- Reweighted level is near the paper's plotted 4%. The baseline is above the plotted 18% on both trials; that is inside the stated band (at least 8%), so it is not a discrepancy under the tolerance, but it is noted.
- Pooled minority to majority weight ratio r: 1,551 (trial 100) and 257 (trial 101), both well above 2.
- Wall time: reweighted 3,167 s and 2,363 s; baseline 1,988 s and 900 s.
