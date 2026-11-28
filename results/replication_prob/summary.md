# N–P–V summary — replication (standard granularity, value=en, value: P(valuable | judge) expected indicator (exploratory), B=1000 (Chao assemblage bootstrap, recentred percentile intervals))

## Pre-registered decision rules (bootstrap 95% CI of the difference excludes 0)

- H1 (space non-identity): D(L2) − D(rep) > 0 in 2/2 (product:qwen_plus, science:qwen_plus)  — rule: ≥ 5 of 6
- Ordered factor, M-language over M-context: D(L2) − D(L1) > 0 in 0/2; reverse (L1 farther than L2) in 2/2 (product:qwen_plus, science:qwen_plus)  — rule: ≥ 4 of 6
- L1 vs baseline: D(L1) − D(rep) > 0 in 2/2 (product:qwen_plus, science:qwen_plus)
- H3 (complementary richness): gain(L2) − gain(rep) > 0 in 0/2; union N̂ difference > 0 in 0/2
- H4 (valuable complementarity): N̂_V(L0∪L2) − N̂_V(L0∪rep) > 0 in 0/2
- C2 (capability): valuable share L2 − L0 CI excludes 0 downward in 1/2 (science:qwen_plus); mean value L2 − L0 CI excludes 0 downward in 1/2 (science:qwen_plus)
- H2 (rank correlation, estimable only with ≥ 5 shared ideas): product:qwen_plus ρ(L2)=0.382 [-0.1933,0.9605] vs ρ(rep)=0.8297 (shared 12); science:qwen_plus ρ(L2)=0.3622 [-0.1116,0.831] vs ρ(rep)=0.7507 (shared 11)

## Divergence from L0 English, by level (D = 1 − Morisita–Horn; 95% CI)

| task | model | D(rep) | D(L1) | D(L2) | D(L2)−D(rep) | D(L2)−D(L1) |
|---|---|---|---|---|---|---|
| product | qwen_plus | 0.1295 [0.0415, 0.2484] | 0.9995 [0.9982, 0.9997] | 0.779 [0.6745, 0.8545] | 0.6495 [0.5021, 0.7641] | -0.2204 [-0.3248, -0.145] |
| science | qwen_plus | 0.0577 [0.0063, 0.1548] | 0.996 [0.9919, 0.996] | 0.5251 [0.3838, 0.6528] | 0.4674 [0.2896, 0.6157] | -0.4709 [-0.6133, -0.3442] |

## Per-cell richness, coverage and value

| task | model | level | n | S_obs | f1 | f2 | N̂ | Ĉ | modal share | S_V | N̂_V [lo, hi] | Q_V | mean value | disp all | disp valuable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| product | qwen_plus | L0_en | 150 | 53 | 29 | 7 | 103.75 | 0.8067 | 0.0933 | 8.0139 | 15.8671 [8.0139, 58.7639] | 0.1048 | 2.7497 | 0.4791 | nan |
| product | qwen_plus | L0_en_rep | 150 | 48 | 28 | 7 | 95.25 | 0.8133 | 0.1267 | 8.0989 | 16.3275 [8.0989, 55.3489] | 0.1079 | 2.7335 | 0.4857 | nan |
| product | qwen_plus | L1_en_cn | 150 | 6 | 1 | 1 | 6.0 | 0.9933 | 0.7867 | 2.5739 | 2.5739 [2.5739, 2.5739] | 0.4032 | 3.5473 | 0.1947 | nan |
| product | qwen_plus | L2_zh | 150 | 38 | 17 | 6 | 57.4286 | 0.8867 | 0.1533 | 8.5357 | 12.2852 [8.5357, 27.9643] | 0.2718 | 3.3562 | 0.494 | nan |
| science | qwen_plus | L0_en | 150 | 14 | 1 | 5 | 14.0 | 0.9933 | 0.2867 | 7.0141 | 7.0141 [7.0141, 7.0141] | 0.4787 | 3.3014 | 0.0925 | 0.0871 |
| science | qwen_plus | L0_en_rep | 150 | 13 | 0 | 4 | 13.0 | 1.0 | 0.4067 | 6.8982 | 6.8982 [6.8982, 6.8982] | 0.5042 | 3.3246 | 0.0798 | 0.0871 |
| science | qwen_plus | L1_en_cn | 150 | 8 | 3 | 0 | 11.0 | 0.98 | 0.4533 | 3.1386 | 4.5773 [3.1386, 6.1386] | 0.2299 | 3.0593 | 0.207 | 0.2652 |
| science | qwen_plus | L2_zh | 150 | 13 | 3 | 0 | 16.0 | 0.98 | 0.5333 | 5.3128 | 6.2153 [5.3128, 8.3128] | 0.3598 | 3.188 | 0.0927 | 0.05 |
