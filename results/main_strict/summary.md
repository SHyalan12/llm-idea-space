# N–P–V summary — main (strict granularity, value=en, value: isotonic-calibrated, B=1000 (Chao assemblage bootstrap, recentred percentile intervals))

## Pre-registered decision rules (bootstrap 95% CI of the difference excludes 0)

- H1 (space non-identity): D(L2) − D(rep) > 0 in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)  — rule: ≥ 5 of 6
- Ordered factor, M-language over M-context: D(L2) − D(L1) > 0 in 0/6; reverse (L1 farther than L2) in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)  — rule: ≥ 4 of 6
- L1 vs baseline: D(L1) − D(rep) > 0 in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)
- H3 (complementary richness): gain(L2) − gain(rep) > 0 in 3/6 (product:gpt_luna, science:deepseek_flash, science:gpt_luna); union N̂ difference > 0 in 1/6 (product:gpt_luna)
- H4 (valuable complementarity): N̂_V(L0∪L2) − N̂_V(L0∪rep) > 0 in 0/6
- C2 (capability): valuable share L2 − L0 CI excludes 0 downward in 2/6 (science:deepseek_flash, science:gpt_luna); mean value L2 − L0 CI excludes 0 downward in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)
- H2 (rank correlation, estimable only with ≥ 5 shared ideas): product:deepseek_flash ρ(L2)=0.2249 [-0.2214,0.7826] vs ρ(rep)=0.4655 (shared 20); product:gemini_flash ρ(L2)=0.459 [0.1036,0.658] vs ρ(rep)=0.4598 (shared 24); product:gpt_luna ρ(L2)=nan [nan,nan] vs ρ(rep)=0.9429 (shared 4); science:deepseek_flash ρ(L2)=-0.4835 [-1,0.5073] vs ρ(rep)=0.7631 (shared 12); science:gemini_flash ρ(L2)=0.4104 [0.2039,0.6859] vs ρ(rep)=0.9747 (shared 5); science:gpt_luna ρ(L2)=-0.2116 [-0.6374,0.3758] vs ρ(rep)=0.87 (shared 14)

## Divergence from L0 English, by level (D = 1 − Morisita–Horn; 95% CI)

| task | model | D(rep) | D(L1) | D(L2) | D(L2)−D(rep) | D(L2)−D(L1) |
|---|---|---|---|---|---|---|
| product | deepseek_flash | 0.0665 [0.0192, 0.1555] | 0.93 [0.8669, 0.9577] | 0.6236 [0.5039, 0.7276] | 0.5571 [0.4041, 0.6779] | -0.3064 [-0.4324, -0.1958] |
| product | gemini_flash | 0.1453 [0.0675, 0.2405] | 0.997 [0.9921, 0.9985] | 0.6545 [0.5369, 0.7702] | 0.5092 [0.3349, 0.6487] | -0.3425 [-0.4608, -0.2282] |
| product | gpt_luna | 0.0049 [0, 0.0247] | 0.9969 [0.9929, 0.9969] | 0.7388 [0.6421, 0.817] | 0.7339 [0.6371, 0.8175] | -0.2582 [-0.3532, -0.1802] |
| science | deepseek_flash | 0.011 [0, 0.0408] | 1.0 [1.0, 1.0] | 0.9552 [0.9211, 0.9684] | 0.9442 [0.8952, 0.9681] | -0.0448 [-0.0789, -0.0316] |
| science | gemini_flash | 0.0373 [0.0057, 0.1095] | 1.0 [1.0, 1.0] | 0.4099 [0.2903, 0.531] | 0.3726 [0.2615, 0.48] | -0.5901 [-0.7097, -0.469] |
| science | gpt_luna | 0.0669 [0.0048, 0.1846] | 1.0 [1.0, 1.0] | 0.8393 [0.7532, 0.9059] | 0.7725 [0.6264, 0.871] | -0.1607 [-0.2468, -0.0941] |

## Per-cell richness, coverage and value

| task | model | level | n | S_obs | f1 | f2 | N̂ | Ĉ | modal share | S_V | N̂_V [lo, hi] | Q_V | mean value | disp all | disp valuable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| product | deepseek_flash | L0_en | 250 | 97 | 67 | 11 | 281.25 | 0.732 | 0.164 | 0 | 0.0 [0, 184.25] | 0.0 | 3.3672 | 0.5281 | nan |
| product | deepseek_flash | L0_en_rep | 250 | 91 | 55 | 14 | 190.0 | 0.78 | 0.136 | 0 | 0.0 [0, 99.0] | 0.0 | 3.3369 | 0.528 | nan |
| product | deepseek_flash | L1_en_cn | 250 | 140 | 98 | 21 | 356.0455 | 0.608 | 0.056 | 0 | 0.0 [0, 216.0455] | 0.0 | 3.3582 | 0.4953 | nan |
| product | deepseek_flash | L2_zh | 250 | 57 | 36 | 7 | 135.75 | 0.856 | 0.256 | 0 | 0.0 [0, 78.75] | 0.0 | 3.3208 | 0.4692 | nan |
| product | gemini_flash | L0_en | 250 | 82 | 43 | 13 | 146.5 | 0.828 | 0.076 | 0 | 0.0 [0, 64.5] | 0.0 | 3.5069 | 0.5764 | nan |
| product | gemini_flash | L0_en_rep | 250 | 89 | 50 | 15 | 165.5625 | 0.8 | 0.08 | 0 | 0.0 [0, 76.5625] | 0.0 | 3.4808 | 0.5582 | nan |
| product | gemini_flash | L1_en_cn | 250 | 31 | 15 | 2 | 66.0 | 0.94 | 0.316 | 0 | 0.0 [0, 35.0] | 0.0 | 3.6158 | 0.437 | nan |
| product | gemini_flash | L2_zh | 250 | 49 | 29 | 5 | 116.6667 | 0.884 | 0.416 | 0 | 0.0 [0, 67.6667] | 0.0 | 3.458 | 0.4846 | nan |
| product | gpt_luna | L0_en | 250 | 6 | 0 | 1 | 6.0 | 1.0 | 0.544 | 0 | 0.0 [0, 0.0] | 0.0 | 3.5204 | 0.0418 | nan |
| product | gpt_luna | L0_en_rep | 250 | 8 | 1 | 1 | 8.0 | 0.996 | 0.544 | 0 | 0.0 [0, 0.0] | 0.0 | 3.5204 | 0.0651 | nan |
| product | gpt_luna | L1_en_cn | 250 | 67 | 36 | 10 | 124.2727 | 0.856 | 0.124 | 0 | 0.0 [0, 57.2727] | 0.0 | 3.45 | 0.4241 | nan |
| product | gpt_luna | L2_zh | 250 | 49 | 21 | 7 | 75.25 | 0.916 | 0.264 | 0 | 0.0 [0, 26.25] | 0.0 | 3.4 | 0.3684 | nan |
| science | deepseek_flash | L0_en | 150 | 25 | 14 | 1 | 70.5 | 0.9067 | 0.5333 | 4 | 10.5 [4, 49.5] | 0.544 | 3.9804 | 0.1509 | 0.1382 |
| science | deepseek_flash | L0_en_rep | 150 | 26 | 11 | 5 | 35.1667 | 0.9267 | 0.56 | 7 | 9.5 [7, 16.1667] | 0.624 | 4.005 | 0.1323 | 0.126 |
| science | deepseek_flash | L1_en_cn | 150 | 48 | 18 | 14 | 58.2 | 0.88 | 0.1467 | 0 | 0.0 [0, 10.2] | 0.0 | 3.5356 | 0.2124 | nan |
| science | deepseek_flash | L2_zh | 150 | 32 | 11 | 6 | 39.8571 | 0.9267 | 0.28 | 1 | 1.7143 [1, 8.8571] | 0.0062 | 3.677 | 0.134 | nan |
| science | gemini_flash | L0_en | 150 | 8 | 3 | 1 | 9.5 | 0.98 | 0.4 | 1 | 1.0 [1, 2.5] | 0.392 | 3.9198 | 0.0872 | nan |
| science | gemini_flash | L0_en_rep | 150 | 9 | 2 | 1 | 9.5 | 0.9867 | 0.32 | 2 | 2.0 [2, 2.5] | 0.342 | 3.8877 | 0.086 | 0.0451 |
| science | gemini_flash | L1_en_cn | 150 | 3 | 0 | 0 | 3.0 | 1.0 | 0.48 | 0 | 0.0 [0, 0.0] | 0.0 | 3.4008 | 0.0181 | nan |
| science | gemini_flash | L2_zh | 150 | 9 | 3 | 0 | 12.0 | 0.98 | 0.5 | 1 | 1.0 [1, 4.0] | 0.0327 | 3.7532 | 0.0701 | nan |
| science | gpt_luna | L0_en | 150 | 27 | 7 | 6 | 30.0 | 0.9533 | 0.16 | 8 | 8.4286 [8, 11.0] | 0.2542 | 3.9508 | 0.0962 | 0.0753 |
| science | gpt_luna | L0_en_rep | 150 | 23 | 5 | 7 | 24.25 | 0.9667 | 0.24 | 7 | 7.0 [7, 8.25] | 0.2707 | 3.9666 | 0.0851 | 0.0708 |
| science | gpt_luna | L1_en_cn | 150 | 19 | 7 | 1 | 29.5 | 0.9533 | 0.24 | 0 | 0.0 [0, 10.5] | 0.0 | 3.7995 | 0.1236 | nan |
| science | gpt_luna | L2_zh | 150 | 24 | 5 | 8 | 25.1111 | 0.9667 | 0.28 | 4 | 4.4444 [4, 5.1111] | 0.0451 | 3.7443 | 0.0894 | 0.0947 |
