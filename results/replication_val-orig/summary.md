# N–P–V summary — replication (standard granularity, value=orig, value: isotonic-calibrated, B=1000 (Chao assemblage bootstrap, recentred percentile intervals))

## Pre-registered decision rules (bootstrap 95% CI of the difference excludes 0)

- H1 (space non-identity): D(L2) − D(rep) > 0 in 2/2 (product:qwen_plus, science:qwen_plus)  — rule: ≥ 5 of 6
- Ordered factor, M-language over M-context: D(L2) − D(L1) > 0 in 0/2; reverse (L1 farther than L2) in 2/2 (product:qwen_plus, science:qwen_plus)  — rule: ≥ 4 of 6
- L1 vs baseline: D(L1) − D(rep) > 0 in 2/2 (product:qwen_plus, science:qwen_plus)
- H3 (complementary richness): gain(L2) − gain(rep) > 0 in 0/2; union N̂ difference > 0 in 0/2
- H4 (valuable complementarity): N̂_V(L0∪L2) − N̂_V(L0∪rep) > 0 in 0/2
- C2 (capability): valuable share L2 − L0 CI excludes 0 downward in 0/2; mean value L2 − L0 CI excludes 0 downward in 1/2 (science:qwen_plus)
- H2 (rank correlation, estimable only with ≥ 5 shared ideas): product:qwen_plus ρ(L2)=0.382 [-0.1761,0.945] vs ρ(rep)=0.8297 (shared 12); science:qwen_plus ρ(L2)=0.3622 [-0.0924,0.8369] vs ρ(rep)=0.7507 (shared 11)

## Divergence from L0 English, by level (D = 1 − Morisita–Horn; 95% CI)

| task | model | D(rep) | D(L1) | D(L2) | D(L2)−D(rep) | D(L2)−D(L1) |
|---|---|---|---|---|---|---|
| product | qwen_plus | 0.1295 [0.051, 0.2557] | 0.9995 [0.9984, 0.9997] | 0.779 [0.6639, 0.8543] | 0.6495 [0.4899, 0.7608] | -0.2204 [-0.3353, -0.1451] |
| science | qwen_plus | 0.0577 [0.0083, 0.1693] | 0.996 [0.9918, 0.996] | 0.5251 [0.3932, 0.653] | 0.4674 [0.2755, 0.6224] | -0.4709 [-0.6031, -0.3434] |

## Per-cell richness, coverage and value

| task | model | level | n | S_obs | f1 | f2 | N̂ | Ĉ | modal share | S_V | N̂_V [lo, hi] | Q_V | mean value | disp all | disp valuable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| product | qwen_plus | L0_en | 150 | 53 | 29 | 7 | 103.75 | 0.8067 | 0.0933 | 0 | 0.0 [0, 50.75] | 0.0 | 3.1684 | 0.4791 | nan |
| product | qwen_plus | L0_en_rep | 150 | 48 | 28 | 7 | 95.25 | 0.8133 | 0.1267 | 0 | 0.0 [0, 47.25] | 0.0 | 3.1709 | 0.4857 | nan |
| product | qwen_plus | L1_en_cn | 150 | 6 | 1 | 1 | 6.0 | 0.9933 | 0.7867 | 0 | 0.0 [0, 0.0] | 0.0 | 3.6553 | 0.1947 | nan |
| product | qwen_plus | L2_zh | 150 | 38 | 17 | 6 | 57.4286 | 0.8867 | 0.1533 | 0 | 0.0 [0, 19.4286] | 0.0 | 3.496 | 0.494 | nan |
| science | qwen_plus | L0_en | 150 | 14 | 1 | 5 | 14.0 | 0.9933 | 0.2867 | 1 | 1.0 [1, 1.0] | 0.0132 | 3.7541 | 0.0925 | nan |
| science | qwen_plus | L0_en_rep | 150 | 13 | 0 | 4 | 13.0 | 1.0 | 0.4067 | 1 | 1.0 [1, 1.0] | 0.0133 | 3.7735 | 0.0798 | nan |
| science | qwen_plus | L1_en_cn | 150 | 8 | 3 | 0 | 11.0 | 0.98 | 0.4533 | 0 | 0.0 [0, 3.0] | 0.0 | 3.4537 | 0.207 | nan |
| science | qwen_plus | L2_zh | 150 | 13 | 3 | 0 | 16.0 | 0.98 | 0.5333 | 0 | 0.0 [0, 3.0] | 0.0 | 3.634 | 0.0927 | nan |
