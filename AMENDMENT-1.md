# Amendment 1: analysis script for the primary endpoint

Written 2026-12-05 at about 18:40, before any evaluation-cohort run started and before the development baseline finished. No evaluation outcome had been seen (results/exposure-ledger.md).

## What changes

PROTOCOL.md said the analysis script was not written. This amendment adds scripts/analyze.py, which implements the Analysis plan as written and changes no rule:

- Per trial: test error difference, massmatch minus ours, in percentage points.
- Mean over complete trials, 95% t interval with n minus 1 degrees of freedom, two-sided exact sign test.
- Discordant pairs: test images one method gets right and the other wrong, summed over trials; under 20 means not resolved.
- Labels: H1 target met (mean above 2 and lower bound above 0), tie (whole interval inside minus 2 to plus 2), control better by more than 2, otherwise inconclusive.
- Median r over trials; at most 2 means the mechanism is not tested.
- A trial missing either run is listed as missing and left out.

## What does not change

The sealed files (PROTOCOL.md, runners, src/l2rw.py, tests, environment) are not edited. The evaluation cohort, endpoint, margin and tolerances are as sealed.
