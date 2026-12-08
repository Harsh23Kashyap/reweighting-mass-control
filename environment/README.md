# Environment

Python 3.12 with torch 2.5.1, numpy 2.1.3 and pytest 8.3.4, pinned in pyproject.toml and locked in uv.lock (uv 0.11.31).

Setup on a fresh machine:

```
cd environment
uv sync --frozen
```

This creates environment/.venv. Run code with environment/.venv/bin/python from the package root.

Data: MNIST in the original idx gzip format, four files. Set L2RW_MNIST_DIR to the folder holding them (default is the shared cache path in src/l2rw.py). src/l2rw.py lists the expected sha256 of each file; the test suite checks them before any run.

No GPU, no credentials and no network access are needed after the wheels and the four data files are present.
