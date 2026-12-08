# scripts

- run.py: runs a cohort (dev trials 100 and 101, or eval trials 0 to 6), checks the seal first for eval, keeps a gzip receipt per run, never overwrites. Sealed.
- train_one.py: one method, one trial, one output file. Sealed.
- power.py: the analytic power estimate used to fix 7 trials. Sealed.
- analyze.py: the primary endpoint from a run directory (added under AMENDMENT-1.md before the eval cohort).
