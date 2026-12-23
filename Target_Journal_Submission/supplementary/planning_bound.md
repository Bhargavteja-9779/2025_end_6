# Supplementary note S1: planning bounds for the number of reference analyses

Setting: an in-control exceedance probability ≤ p0, a post-change probability p1 > p0, uniform sampling with probability b,
and a monitor whose false-alarm probability is at most α.

**Lower bound for any valid monitor.** Per sample, the observed data are S_t ~ Bernoulli(b), independent of the
sample, and E_t when S_t = 1. The Kullback–Leibler divergence per sample between the post-change and the boundary
in-control laws is b·KL(p1‖p0), with KL(p1‖p0) = p1 ln(p1/p0) + (1 − p1) ln[(1 − p1)/(1 − p0)]. By Wald's argument
and Lorden's (1971) lower bound for change detection, the expected number of post-change samples to an alarm of any
procedure with false-alarm probability ≤ α is at least ln(1/α)/(b·KL(p1‖p0))·(1 + o(1)) as α → 0. Multiplying by b gives
the number of reference analyses: ln(1/α)/KL(p1‖p0).

**Growth rate of the IPW betting e-process.** The IPW increment Z_t = S_t E_t / b depends on the data only through the
binary variable X_t = S_t E_t, which is Bernoulli(b p) when the exceedance probability is p. The wealth factor
1 + κ(X_t/b − p0) equals the likelihood ratio of Bernoulli(b p1) against Bernoulli(b p0) when
κ* = b(p1 − p0)/(p0(1 − b p0)), which is admissible (κ* ≤ 1/p0). So the best constant bet grows at
KL(Bernoulli(b p1) ‖ Bernoulli(b p0)) per sample, and no predictable bet does better asymptotically. For small b,
KL(Bernoulli(b p1) ‖ Bernoulli(b p0)) = b[p1 ln(p1/p0) − p1 + p0] + O(b²). The number of reference analyses to reach
wealth 1/α is therefore about ln(1/α)/[p1 ln(p1/p0) − p1 + p0]. This exceeds the bound for any valid monitor, because
p1 ln(p1/p0) − p1 + p0 < KL(p1‖p0) for p1 > p0. The difference is the information in "referenced and within the limit",
which the IPW increment treats like "not referenced".

**Referenced-subsequence bet.** With uniform sampling, betting only at referenced samples with the factor
1 + κ(E_t − p0) attains the likelihood ratio of Bernoulli(p1) against Bernoulli(p0) at κ = (p1 − p0)/(p0(1 − p0)).
Its growth rate per reference is KL(p1‖p0), the rate of the lower bound.

Both bounds ignore the cost of learning the bet. The discounted aGRAPA rule needs several references to estimate
the post-change rate, so the observed counts (Exp-X4; results/exp_x_planning.csv) are 1.7–4.4 times the bound for
0.2 ≤ p1 ≤ 0.8.
