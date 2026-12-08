# Feasibility

## Tools

- Python 3.12, uv 0.11.31 (Homebrew, aarch64-apple-darwin).
- torch 2.5.1, numpy 2.1.3, pytest 8.3.4. Lockfile: environment/uv.lock (lock format version 1, revision 3). Install command: `cd environment && uv sync --frozen`.
- The released TensorFlow 1.10 code is not run (no wheel for this laptop). The mechanism is reimplemented in src/l2rw.py.

## Inputs

- Paper PDF, arXiv 1803.09050v3, sha256 55976d603d1ef3620a1b0289f27a5f51abfb60fa0a00f1a2f12364bc146cd88b.
- Reference code, github.com/uber-research/learning-to-reweight-examples at 0b616c99ecf8a1c99925322167694272a966ed00 (Uber Non-Commercial License; kept in private/, not copied).
- MNIST, four idx gzip files in the shared cache. sha256 checked on 2026-12-05:
  - train-images-idx3-ubyte.gz 440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609
  - train-labels-idx1-ubyte.gz 3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c
  - t10k-images-idx3-ubyte.gz 8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6
  - t10k-labels-idx1-ubyte.gz f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6
  - The files were already in the shared cache; the mirror they came from was not recorded with them, so the mirror and its license wording are unknown. The original MNIST page (http://yann.lecun.com/exdb/mnist/) states no license.

## Preflight

- The four sha256 values above match the values pinned in src/l2rw.py.
- Machine load on 2026-12-05 at 18:02 was a 1-minute load average of 86 (other packages' jobs). A 100-step timing probe of baseline and reweighted training was started then; its outcome and the per-step cost are recorded in BASELINE_FIDELITY.md.
- Disk: package working data is under 1 GB (the venv plus 11 MB of data in the shared cache).
