"""Discriminating-power check for the sealed design (one calculation, quick depth).

Two parts:
1. Ordering: can a 500-image test set resolve the paper's baseline vs reweighted gap
   (about 18% vs 4% at 99.5%, read off Figure 2) in one trial?
2. Primary endpoint: smallest number of paired trials whose 95% confidence interval
   half-width on the mean paired difference stays at or under the 2-point margin,
   for an assumed standard deviation of the paired difference.
"""
import math

T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262,
        10: 2.228, 11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131, 19: 2.093}
NTEST, MARGIN = 500, 0.02


def binom_se(p, n=NTEST):
    return math.sqrt(p * (1 - p) / n)


def smallest_n(sd, margin=MARGIN):
    for n in range(2, 21):
        if n - 1 in T975 and T975[n - 1] * sd / math.sqrt(n) <= margin:
            return n
    return None


def main():
    gap = 0.18 - 0.04
    se = math.hypot(binom_se(0.18), binom_se(0.04))
    print(f"ordering: gap {gap:.3f}, one-trial binomial SE {se:.4f}, z {gap / se:.1f}")
    for sd in (0.015, 0.02, 0.025, 0.03):
        print(f"paired-difference sd {sd:.3f}: smallest n for half-width <= {MARGIN} is {smallest_n(sd)}")


if __name__ == "__main__":
    main()
