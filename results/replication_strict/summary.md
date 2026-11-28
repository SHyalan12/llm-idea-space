# N–P–V summary — replication (strict granularity, value=en, value: isotonic-calibrated, B=1000 (Chao assemblage bootstrap, recentred percentile intervals))

## Pre-registered decision rules (bootstrap 95% CI of the difference excludes 0)

- H1 (space non-identity): D(L2) − D(rep) > 0 in 2/2 (product:qwen_plus, science:qwen_plus)  — rule: ≥ 5 of 6
- Ordered factor, M-language over M-context: D(L2) − D(L1) > 0 in 0/2; reverse (L1 farther than L2) in 2/2 (product:qwen_plus, science:qwen_plus)  — rule: ≥ 4 of 6
- L1 vs baseline: D(L1) − D(rep) > 0 in 2/2 (product:qwen_plus, science:qwen_plus)
- H3 (complementary richness): gain(L2) − gain(rep) > 0 in 0/2; union N̂ difference > 0 in 0/2
- H4 (valuable complementarity): N̂_V(L0∪L2) − N̂_V(L0∪rep) > 0 in 0/2
- C2 (capability): valuable share L2 − L0 CI excludes 0 downward in 1/2 (science:qwen_plus); mean value L2 − L0 CI excludes 0 downward in 1/2 (science:qwen_plus)
- H2 (rank correlation, estimable only with ≥ 5 shared ideas): product:qwen_plus ρ(L2)=0.0979 [-0.5984,0.8307] vs ρ(rep)=0.7569 (shared 14); science:qwen_plus ρ(L2)=0.7103 [0.1549,1] vs ρ(rep)=0.7496 (shared 11)

## Divergence from L0 English, by level (D = 1 − Morisita–Horn; 95% CI)

| task | model | D(rep) | D(L1) | D(L2) | D(L2)−D(rep) | D(L2)−D(L1) |
|---|---|---|---|---|---|---|
| product | qwen_plus | 0.1692 [0.0724, 0.3016] | 0.9993 [0.9977, 0.9996] | 0.9099 [0.8617, 0.9422] | 0.7408 [0.5889, 0.86] | -0.0894 [-0.1372, -0.0572] |
| science | qwen_plus | 0.0718 [0.0159, 0.1761] | 0.9988 [0.9963, 0.9988] | 0.4792 [0.3415, 0.6168] | 0.4074 [0.2044, 0.5763] | -0.5196 [-0.6578, -0.3822] |

## Per-cell richness, coverage and value

| task | model | level | n | S_obs | f1 | f2 | N̂ | Ĉ | modal share | S_V | N̂_V [lo, hi] | Q_V | mean value | disp all | disp valuable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| product | qwen_plus | L0_en | 150 | 55 | 29 | 8 | 100.1111 | 0.8067 | 0.0933 | 0 | 0.0 [0, 45.1111] | 0.0 | 3.142 | 0.4691 | nan |
| product | qwen_plus | L0_en_rep | 150 | 50 | 28 | 8 | 92.0 | 0.8133 | 0.1133 | 0 | 0.0 [0, 42.0] | 0.0 | 3.15 | 0.4741 | nan |
| product | qwen_plus | L1_en_cn | 150 | 7 | 1 | 1 | 7.0 | 0.9933 | 0.6733 | 0 | 0.0 [0, 0.0] | 0.0 | 3.6472 | 0.1941 | nan |
| product | qwen_plus | L2_zh | 150 | 44 | 21 | 8 | 67.3333 | 0.86 | 0.3467 | 0 | 0.0 [0, 23.3333] | 0.0 | 3.4874 | 0.5037 | nan |
| science | qwen_plus | L0_en | 150 | 17 | 1 | 4 | 17.0 | 0.9933 | 0.24 | 2 | 2.0 [2, 2.0] | 0.0331 | 3.7505 | 0.1081 | 0.2715 |
| science | qwen_plus | L0_en_rep | 150 | 18 | 3 | 3 | 18.75 | 0.98 | 0.3267 | 2 | 2.0 [2, 2.75] | 0.0261 | 3.784 | 0.0987 | 0.2715 |
| science | qwen_plus | L1_en_cn | 150 | 19 | 7 | 1 | 29.5 | 0.9533 | 0.2667 | 0 | 0.0 [0, 10.5] | 0.0 | 3.4779 | 0.1868 | nan |
| science | qwen_plus | L2_zh | 150 | 13 | 4 | 3 | 14.5 | 0.9733 | 0.46 | 0 | 0.0 [0, 1.5] | 0.0 | 3.5937 | 0.1001 | nan |
