# N–P–V summary — main (standard granularity, value=en, value: P(valuable | judge) expected indicator (exploratory), B=1000 (Chao assemblage bootstrap, recentred percentile intervals))

## Pre-registered decision rules (bootstrap 95% CI of the difference excludes 0)

- H1 (space non-identity): D(L2) − D(rep) > 0 in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)  — rule: ≥ 5 of 6
- Ordered factor, M-language over M-context: D(L2) − D(L1) > 0 in 0/6; reverse (L1 farther than L2) in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)  — rule: ≥ 4 of 6
- L1 vs baseline: D(L1) − D(rep) > 0 in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)
- H3 (complementary richness): gain(L2) − gain(rep) > 0 in 3/6 (product:gpt_luna, science:deepseek_flash, science:gpt_luna); union N̂ difference > 0 in 1/6 (product:gpt_luna)
- H4 (valuable complementarity): N̂_V(L0∪L2) − N̂_V(L0∪rep) > 0 in 1/6 (product:gpt_luna)
- C2 (capability): valuable share L2 − L0 CI excludes 0 downward in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna); mean value L2 − L0 CI excludes 0 downward in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)
- H2 (rank correlation, estimable only with ≥ 5 shared ideas): product:deepseek_flash ρ(L2)=0.167 [-0.4154,0.7664] vs ρ(rep)=0.556 (shared 21); product:gemini_flash ρ(L2)=0.5088 [0.0667,0.7393] vs ρ(rep)=0.4414 (shared 25); product:gpt_luna ρ(L2)=nan [nan,nan] vs ρ(rep)=0.9856 (shared 3); science:deepseek_flash ρ(L2)=-0.0418 [-0.7759,0.6723] vs ρ(rep)=0.7354 (shared 10); science:gemini_flash ρ(L2)=0.3553 [0.129,1] vs ρ(rep)=0.9149 (shared 7); science:gpt_luna ρ(L2)=-0.4586 [-0.9645,0.1725] vs ρ(rep)=0.6792 (shared 14)

## Divergence from L0 English, by level (D = 1 − Morisita–Horn; 95% CI)

| task | model | D(rep) | D(L1) | D(L2) | D(L2)−D(rep) | D(L2)−D(L1) |
|---|---|---|---|---|---|---|
| product | deepseek_flash | 0.0746 [0.0228, 0.16] | 0.9445 [0.9149, 0.9599] | 0.8416 [0.7656, 0.9] | 0.767 [0.6531, 0.8474] | -0.1028 [-0.1878, -0.0386] |
| product | gemini_flash | 0.1456 [0.0706, 0.2437] | 0.9688 [0.9414, 0.9861] | 0.662 [0.5444, 0.7731] | 0.5164 [0.3577, 0.6515] | -0.3068 [-0.4281, -0.1891] |
| product | gpt_luna | 0.0051 [0, 0.027] | 0.9932 [0.9862, 0.9932] | 0.7471 [0.6579, 0.8287] | 0.7419 [0.6512, 0.8235] | -0.2461 [-0.3369, -0.1653] |
| science | deepseek_flash | 0.034 [0, 0.1044] | 1.0 [1.0, 1.0] | 0.9351 [0.8937, 0.962] | 0.9011 [0.8128, 0.9531] | -0.0649 [-0.1063, -0.038] |
| science | gemini_flash | 0.0271 [0, 0.0959] | 1.0 [1.0, 1.0] | 0.3789 [0.2508, 0.5007] | 0.3518 [0.2311, 0.4536] | -0.6211 [-0.7492, -0.4993] |
| science | gpt_luna | 0.0628 [0.0078, 0.1769] | 0.9995 [0.9988, 0.9995] | 0.8084 [0.7195, 0.8846] | 0.7456 [0.6113, 0.8531] | -0.1911 [-0.2801, -0.115] |

## Per-cell richness, coverage and value

| task | model | level | n | S_obs | f1 | f2 | N̂ | Ĉ | modal share | S_V | N̂_V [lo, hi] | Q_V | mean value | disp all | disp valuable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| product | deepseek_flash | L0_en | 250 | 93 | 61 | 13 | 223.7143 | 0.756 | 0.116 | 20.1645 | 48.5793 [20.1645, 150.8787] | 0.1628 | 3.1125 | 0.5228 | nan |
| product | deepseek_flash | L0_en_rep | 250 | 90 | 56 | 9 | 244.0 | 0.776 | 0.132 | 17.4029 | 45.9893 [17.4029, 171.4029] | 0.158 | 3.0743 | 0.5141 | nan |
| product | deepseek_flash | L1_en_cn | 250 | 137 | 95 | 19 | 360.25 | 0.62 | 0.056 | 31.4964 | 80.4367 [31.4964, 254.7464] | 0.1421 | 3.1354 | 0.4983 | nan |
| product | deepseek_flash | L2_zh | 250 | 58 | 36 | 8 | 128.0 | 0.856 | 0.264 | 10.2221 | 22.7036 [10.2221, 80.2221] | 0.1603 | 3.06 | 0.459 | nan |
| product | gemini_flash | L0_en | 250 | 86 | 48 | 13 | 166.5714 | 0.808 | 0.084 | 25.8021 | 49.8378 [25.8021, 106.3736] | 0.2503 | 3.3611 | 0.5757 | 0.6421 |
| product | gemini_flash | L0_en_rep | 250 | 84 | 43 | 15 | 140.4375 | 0.828 | 0.08 | 23.1428 | 37.8407 [23.1428, 79.5803] | 0.2417 | 3.3263 | 0.5601 | 0.507 |
| product | gemini_flash | L1_en_cn | 250 | 29 | 12 | 7 | 37.25 | 0.952 | 0.316 | 9.8353 | 12.4033 [9.8353, 18.0853] | 0.3791 | 3.6087 | 0.4363 | nan |
| product | gemini_flash | L2_zh | 250 | 49 | 29 | 6 | 107.0 | 0.884 | 0.408 | 13.4277 | 29.4959 [13.4277, 71.4277] | 0.2318 | 3.2536 | 0.4769 | nan |
| product | gpt_luna | L0_en | 250 | 6 | 0 | 2 | 6.0 | 1.0 | 0.556 | 1.6298 | 1.6298 [1.6298, 1.6298] | 0.3073 | 3.3344 | 0.0408 | nan |
| product | gpt_luna | L0_en_rep | 250 | 8 | 2 | 1 | 8.5 | 0.992 | 0.56 | 1.843 | 1.8962 [1.843, 2.343] | 0.3059 | 3.3351 | 0.0706 | nan |
| product | gpt_luna | L1_en_cn | 250 | 65 | 36 | 10 | 122.2727 | 0.856 | 0.108 | 16.2783 | 29.737 [16.2783, 73.551] | 0.2354 | 3.267 | 0.4289 | nan |
| product | gpt_luna | L2_zh | 250 | 47 | 19 | 6 | 71.4286 | 0.924 | 0.26 | 11.0953 | 17.2652 [11.0953, 35.5239] | 0.2039 | 3.1735 | 0.3702 | nan |
| science | deepseek_flash | L0_en | 150 | 29 | 17 | 2 | 74.3333 | 0.8867 | 0.28 | 18.1311 | 45.3278 [18.1311, 63.4644] | 0.6259 | 3.5508 | 0.134 | 0.1258 |
| science | deepseek_flash | L0_en_rep | 150 | 26 | 8 | 6 | 30.0 | 0.9467 | 0.3 | 16.3984 | 18.358 [16.3984, 20.3984] | 0.679 | 3.5647 | 0.1299 | 0.1105 |
| science | deepseek_flash | L1_en_cn | 150 | 25 | 6 | 6 | 27.1429 | 0.96 | 0.2067 | 6.997 | 7.3848 [6.997, 9.1399] | 0.3335 | 3.1629 | 0.1968 | nan |
| science | deepseek_flash | L2_zh | 150 | 27 | 7 | 4 | 31.2 | 0.9533 | 0.2733 | 10.9058 | 12.1737 [10.9058, 15.1058] | 0.4064 | 3.2444 | 0.1255 | 0.1101 |
| science | gemini_flash | L0_en | 150 | 13 | 6 | 3 | 16.75 | 0.96 | 0.4 | 7.1383 | 9.1175 [7.1383, 10.8883] | 0.6186 | 3.4792 | 0.0883 | 0.0851 |
| science | gemini_flash | L0_en_rep | 150 | 10 | 2 | 3 | 10.25 | 0.9867 | 0.3133 | 5.4498 | 5.5867 [5.4498, 5.6998] | 0.6095 | 3.4501 | 0.0784 | 0.07 |
| science | gemini_flash | L1_en_cn | 150 | 1 | 0 | 0 | 1.0 | 1.0 | 1.0 | 0.1728 | 0.1728 [0.1728, 0.1728] | 0.1728 | 2.9967 | nan | nan |
| science | gemini_flash | L2_zh | 150 | 9 | 2 | 2 | 9.3333 | 0.9867 | 0.46 | 4.3362 | 4.4643 [4.3362, 4.6696] | 0.5105 | 3.3361 | 0.0704 | 0.0382 |
| science | gpt_luna | L0_en | 150 | 25 | 6 | 4 | 28.0 | 0.96 | 0.1667 | 16.6311 | 18.5843 [16.6311, 19.6311] | 0.6602 | 3.5176 | 0.0946 | 0.095 |
| science | gpt_luna | L0_en_rep | 150 | 22 | 6 | 5 | 24.5 | 0.96 | 0.2467 | 14.274 | 15.6559 [14.274, 16.774] | 0.6678 | 3.5247 | 0.0979 | 0.0868 |
| science | gpt_luna | L1_en_cn | 150 | 9 | 4 | 0 | 15.0 | 0.9733 | 0.5333 | 3.4272 | 5.6673 [3.4272, 9.4272] | 0.4585 | 3.2903 | 0.1323 | nan |
| science | gpt_luna | L2_zh | 150 | 24 | 8 | 7 | 27.5 | 0.9467 | 0.2267 | 13.1311 | 15.1649 [13.1311, 16.6311] | 0.466 | 3.3127 | 0.0996 | 0.111 |
