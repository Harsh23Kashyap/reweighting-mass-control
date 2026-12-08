# Ideas

## Candidates

1. Mass-matched static control. Measure the median minority to majority per-example weight ratio the reweighted model assigns during training, then train with fixed class weights at that ratio. Tests whether the gain is class mass or per-example selection. Cost: one extra baseline-sized run per seed.
2. Validation set size sweep. Repeat the 99.5% setting with 2, 10 and 50 clean validation images to see how quickly the gain degrades. Cost: three reweighted runs per seed, each about 3 times a baseline step.
3. Lookahead step size. The released code takes the lookahead step with step size 1 while the paper writes alpha; compare both to check that normalisation (Eq. 9) makes the step size irrelevant, as Section 3 implies. Cost: one extra reweighted run per seed.

Only candidate 1 fits the quick-depth budget on a shared, loaded machine; 2 and 3 each need several reweighted runs.

## Novelty check

Not searched (quick depth). The closest paper already met in the reading is the reproduced paper itself: its Proportion baseline (Section 4.1, Figure 2) is a static class weighting, but at the inverse-frequency ratio, not at the ratio the learned method assigns. Meta-Weight-Net (Shu et al., NeurIPS 2019, arXiv 1902.07379) is the nearest later method known from general background; it was not read for this package.

## Chosen hypothesis

Candidate 1. Mechanism: Eq. 12 says an example's weight is the alignment of its gradient with the clean validation gradient. Under 200:1 imbalance almost every minority example is misclassified early, so its gradient aligns with the balanced validation batch and it gets large weight, while most majority examples get weight near zero. If that class-level shift is the whole effect, a fixed class weight at the same ratio reproduces it.

- H1 (selection matters): the reweighted model's test error is lower than the mass-matched static control's by more than the equivalence margin.
- H0 (class mass explains it): the two test errors are within the margin.
- The reverse (static control better by more than the margin) is reported as its own outcome.

The two outcomes give different paired differences in test error on the same 500 test images and splits, so they can be told apart if the margin exceeds the seed-to-seed noise estimated on the development slice.
