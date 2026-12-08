# Gap

## Demonstrated

Ren, Zeng, Yang and Urtasun (ICML 2018, arXiv 1803.09050v3) weight each training example in a mini-batch by the rectified, normalised negative gradient of a clean validation loss taken after one lookahead SGD step (Algorithm 1, Eq. 7 to 9). Section 4.1 and Figure 2 test it on MNIST 4 vs 9 with 5,000 training images, a balanced clean validation set of 10 images taken out of the training set, a LeNet, and majority proportions from 90% to 99.5%. At 99.5% (about 200:1) the plot shows plain training near 18% test error and the reweighted model near 4%; the text says the method shows "a small increase of error rate around 2%". Inverse-frequency weighting (Proportion) and class-balanced resampling sit near 9 to 10%. These values are read off the plot image and are approximate. Each point averages 10 runs with random splits.

The paper assumes a small clean, unbiased validation set exists and that one lookahead step is a good enough proxy for the effect of an example on the clean loss.

## Reproducible here

The MNIST experiment is CPU-sized: 5,000 images of 28 by 28 and a three-convolution LeNet. The released code needs TensorFlow 1.10, which has no wheel for this laptop, so a fresh PyTorch implementation (src/l2rw.py) follows the paper and the released configuration. One imbalance level (99.5%), baseline and reweighted model, a few seeds. The machine is shared with other jobs, so wall-clock time per run is the binding limit, not memory.

## Weakness

The paper does not separate two things the per-example weights do at once. Under 200:1 imbalance a batch of 100 holds on average 0.5 minority images. Any weighting that gives those images far more weight than majority images will move the decision boundary. Learned weights could help because they pick which examples matter (per-example selection), or only because they raise the total weight of the minority class (class mass). The Proportion baseline fixes the minority to majority weight ratio at the inverse class frequency, about 199, which is a different ratio from whatever the learned weights produce, so Figure 2 does not tell the two explanations apart.

## Prior work

Within the paper: the Proportion and Resample baselines are static class-mass corrections at the inverse-frequency ratio, and the Random baseline (rectified Gaussian weights, Eq. 16) tests unstructured weights. None of them uses the ratio the learned method itself assigns. Later work in this line (for example Meta-Weight-Net, Shu et al., NeurIPS 2019, arXiv 1902.07379) learns a weighting function of the loss instead of per-example gradients; it was not read for this package, so whether it runs this ablation is unknown. No literature search was run at quick depth.

## Outcomes

- Useful: the learned weights beat a static class weighting set to the learned method's own median minority to majority weight ratio, by more than the stated margin. That supports per-example selection as the source of the gain.
- Tie: the two are within the equivalence margin. Then the gain at this imbalance level is explained by class mass, and the meta-gradient is a costly way to find a class weight.
- Failure of the setup: the baseline fails to show the paper's ordering (plain training clearly worse than the reweighted model) on the development slice, in which case the comparison is not run as planned and the protocol records why.
