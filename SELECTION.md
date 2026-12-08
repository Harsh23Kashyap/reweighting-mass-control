# Paper selection

Speed-first shortlist of 2 candidates, checked in order; the first that passes the feasibility gate is taken. Checked 2026-12-05.

## Candidate 1: Learning to Reweight Examples for Robust Deep Learning

- Venue and year: ICML 2018 (PMLR 80); arXiv 1803.09050v3 (5 May 2019)
- Authors: Mengye Ren, Wenyuan Zeng, Bin Yang, Raquel Urtasun. Ren is first author. Affiliations on the paper: Uber Advanced Technologies Group, Toronto, and Department of Computer Science, University of Toronto (all four authors). Authorship verified from the arXiv API record and page 1 of the PDF.
- Open-access URL: https://arxiv.org/abs/1803.09050
- Code: https://github.com/uber-research/learning-to-reweight-examples, commit 0b616c99ecf8a1c99925322167694272a966ed00. LICENSE file read: a custom Uber non-commercial license ("You may use this Work for any non-commercial purpose"), which requires keeping notices, including a verbatim copy of the license with derived source, marking modified files with the change date, and giving a link and license notice on public use of outputs. NOTICE file: parts of datasets/base are derived from TensorFlow under Apache 2.0. The code targets TensorFlow 1.10, which has no wheel for this laptop, so the plan is a separate PyTorch implementation of the mechanism (pip: torch, numpy); the upstream code stays in private/ as a reference.
- Data: MNIST digits 4 and 9 (public). The original MNIST page states no license; the license of the mirror used will be recorded at download time.
- Feasibility gate:
  - Authorship: pass (first author).
  - Access: pass (arXiv PDF, 13 pages).
  - Artifact: pass with a caveat. Licensed code exists but needs TF 1.x; reimplementation in PyTorch is required.
  - Data: pass (MNIST, about 11 MB compressed).
  - Compute fit: pass (estimate, not measured). LeNet with 16, 32 and 64 conv channels on 5,000 images of 28 by 28, batch 100. Upstream runs 8,000 steps for baselines and 4,000 for the reweighted model, about 3 times the per-step cost. Estimated 1 to 2 minutes per run on CPU.
  - Scale: pass. The paper's own experiment is MNIST-scale. The effect is largest at the 99.5% majority setting (Figure 2: baseline near 18% test error, reweighting near 4%), so one imbalance ratio with baseline and reweighting at 3 seeds should show it in about 15 minutes, and the clean rerun repeats it.
- Substance scores: scientific value 24/30, centrality 23/25 (his first-author paper that started his example-reweighting line), headroom 14/20, scale invariance 14/15, application and fit 8/10. Total 83/100.
- Gate result: PASS.

## Candidate 2: Scaling Forward Gradient With Local Losses

- Venue and year: ICLR 2023; arXiv 2210.03310v3 (31 pages)
- Authors: Mengye Ren, Simon Kornblith, Renjie Liao, Geoffrey Hinton. Ren is first author. Affiliations were not checked, because candidate 1 passed first.
- Open-access URL: https://arxiv.org/abs/2210.03310
- Code: not verified. The guessed path google-research/local_forward_gradient returned HTTP 404; the google-research repository is Apache 2.0, but no code location was confirmed.
- Data: MNIST, CIFAR-10, ImageNet (from the abstract).
- Feasibility gate: not completed (code unverified; the main claims include ImageNet). Not needed once candidate 1 passed.
- Substance scores: not scored.

## Chosen paper

Winner: Learning to Reweight Examples for Robust Deep Learning (ICML 2018, arXiv 1803.09050v3). It passed every gate item, its primary experiment (MNIST 4 vs 9 class imbalance, Figure 2) is CPU-sized at the paper's own scale, and it needs only pip-installable PyTorch and public MNIST. The reproduced result is the Figure 2 gap between the baseline and the reweighted model at a 99.5% majority-class proportion.
