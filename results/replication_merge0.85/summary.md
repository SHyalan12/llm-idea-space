# N–P–V summary — replication (standard granularity, value=en, value: isotonic-calibrated, B=1000 (Chao assemblage bootstrap, recentred percentile intervals), merge cosine>=0.85)

## Pre-registered decision rules (bootstrap 95% CI of the difference excludes 0)

- H1 (space non-identity): D(L2) − D(rep) > 0 in 2/2 (product:qwen_plus, science:qwen_plus)  — rule: ≥ 5 of 6
- Ordered factor, M-language over M-context: D(L2) − D(L1) > 0 in 0/2; reverse (L1 farther than L2) in 2/2 (product:qwen_plus, science:qwen_plus)  — rule: ≥ 4 of 6
- L1 vs baseline: D(L1) − D(rep) > 0 in 2/2 (product:qwen_plus, science:qwen_plus)
- H3 (complementary richness): gain(L2) − gain(rep) > 0 in 0/2; union N̂ difference > 0 in 0/2
- H4 (valuable complementarity): N̂_V(L0∪L2) − N̂_V(L0∪rep) > 0 in 0/2
- C2 (capability): valuable share L2 − L0 CI excludes 0 downward in 0/2; mean value L2 − L0 CI excludes 0 downward in 1/2 (science:qwen_plus)
- H2 (rank correlation, estimable only with ≥ 5 shared ideas): product:qwen_plus ρ(L2)=0.3605 [-0.2994,0.7824] vs ρ(rep)=0.8297 (shared 11); science:qwen_plus ρ(L2)=0.7683 [0.1112,1] vs ρ(rep)=0.8372 (shared 8)

## Divergence from L0 English, by level (D = 1 − Morisita–Horn; 95% CI)

| task | model | D(rep) | D(L1) | D(L2) | D(L2)−D(rep) | D(L2)−D(L1) |
|---|---|---|---|---|---|---|
| product | qwen_plus | 0.1357 [0.0456, 0.2644] | 0.9995 [0.9984, 0.9996] | 0.8727 [0.7951, 0.9225] | 0.737 [0.6022, 0.8408] | -0.1268 [-0.2047, -0.0775] |
| science | qwen_plus | 0.0465 [0.0005, 0.1353] | 0.9961 [0.9922, 0.9961] | 0.5128 [0.3783, 0.6383] | 0.4663 [0.2858, 0.6128] | -0.4833 [-0.6179, -0.3573] |

## Per-cell richness, coverage and value

| task | model | level | n | S_obs | f1 | f2 | N̂ | Ĉ | modal share | S_V | N̂_V [lo, hi] | Q_V | mean value | disp all | disp valuable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| product | qwen_plus | L0_en | 150 | 52 | 29 | 6 | 110.0 | 0.8067 | 0.0933 | 0 | 0.0 [0, 58.0] | 0.0 | 3.1435 | 0.4779 | nan |
| product | qwen_plus | L0_en_rep | 150 | 48 | 28 | 7 | 95.25 | 0.8133 | 0.1267 | 0 | 0.0 [0, 47.25] | 0.0 | 3.1515 | 0.4847 | nan |
| product | qwen_plus | L1_en_cn | 150 | 5 | 1 | 1 | 5.0 | 0.9933 | 0.8133 | 0 | 0.0 [0, 0.0] | 0.0 | 3.6627 | 0.2028 | nan |
| product | qwen_plus | L2_zh | 150 | 31 | 15 | 4 | 52.0 | 0.9 | 0.4267 | 0 | 0.0 [0, 21.0] | 0.0 | 3.469 | 0.5097 | nan |
| science | qwen_plus | L0_en | 150 | 11 | 0 | 3 | 11.0 | 1.0 | 0.2867 | 1 | 1.0 [1, 1.0] | 0.0133 | 3.7381 | 0.1001 | nan |
| science | qwen_plus | L0_en_rep | 150 | 10 | 0 | 3 | 10.0 | 1.0 | 0.4067 | 1 | 1.0 [1, 1.0] | 0.0133 | 3.7544 | 0.0854 | nan |
| science | qwen_plus | L1_en_cn | 150 | 8 | 3 | 0 | 11.0 | 0.98 | 0.4533 | 0 | 0.0 [0, 3.0] | 0.0 | 3.4773 | 0.207 | nan |
| science | qwen_plus | L2_zh | 150 | 8 | 2 | 0 | 9.0 | 0.9867 | 0.6933 | 0 | 0.0 [0, 1.0] | 0.0 | 3.6364 | 0.0845 | nan |
