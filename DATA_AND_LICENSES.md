# Data and licenses

## Data

MNIST handwritten digits (Yann LeCun, Corinna Cortes, Christopher Burges), original page http://yann.lecun.com/exdb/mnist/ . Four idx gzip files, not included in this package. Expected sha256, checked by tests/test_l2rw.py:

- train-images-idx3-ubyte.gz 440fcabf73cc546fa21475e81ea370265605f56be210a4024d2ca8f203523609
- train-labels-idx1-ubyte.gz 3552534a0a558bbed6aed32b30c495cca23d567ec52cac8be1a0730e8010255c
- t10k-images-idx3-ubyte.gz 8d422c7b0a1c1c79245a5bcf07fe86e33eeafee792b84584aec276f5a2dbc4e6
- t10k-labels-idx1-ubyte.gz f7ae60f92e00ec6debd23a6088c31dbd2371eca3ffa0defaefb259924204aec6

The original page states no license, and the mirror the local copy came from was not recorded, so no license wording is claimed here. The results/ files hold per-image correctness (1 if right, 0 if wrong) for the 500 test images of each run, not image pixels or labels.

## Paper

Ren, Zeng, Yang, Urtasun, ICML 2018, arXiv 1803.09050v3. Cited, not redistributed.

## Code

- Our code (src/, scripts/, tests/, validate/, website/): MIT, see LICENSE.
- The authors' released TensorFlow code (github.com/uber-research/learning-to-reweight-examples, commit 0b616c99) is under the Uber Non-Commercial License with Apache 2.0 TensorFlow-derived files. It was read as a reference only; no file or line of it is included.
- Dependencies are installed, not vendored: see THIRD_PARTY_NOTICES.md.
