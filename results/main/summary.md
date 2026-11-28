# N–P–V summary — main (standard granularity, value=en, value: isotonic-calibrated, B=1000 (Chao assemblage bootstrap, recentred percentile intervals))

## Pre-registered decision rules (bootstrap 95% CI of the difference excludes 0)

- H1 (space non-identity): D(L2) − D(rep) > 0 in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)  — rule: ≥ 5 of 6
- Ordered factor, M-language over M-context: D(L2) − D(L1) > 0 in 0/6; reverse (L1 farther than L2) in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)  — rule: ≥ 4 of 6
- L1 vs baseline: D(L1) − D(rep) > 0 in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)
- H3 (complementary richness): gain(L2) − gain(rep) > 0 in 3/6 (product:gpt_luna, science:deepseek_flash, science:gpt_luna); union N̂ difference > 0 in 1/6 (product:gpt_luna)
- H4 (valuable complementarity): N̂_V(L0∪L2) − N̂_V(L0∪rep) > 0 in 0/6
- C2 (capability): valuable share L2 − L0 CI excludes 0 downward in 3/6 (science:deepseek_flash, science:gemini_flash, science:gpt_luna); mean value L2 − L0 CI excludes 0 downward in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)
- H2 (rank correlation, estimable only with ≥ 5 shared ideas): product:deepseek_flash ρ(L2)=0.167 [-0.4775,0.7825] vs ρ(rep)=0.556 (shared 21); product:gemini_flash ρ(L2)=0.5088 [0.0646,0.7317] vs ρ(rep)=0.4414 (shared 25); product:gpt_luna ρ(L2)=nan [nan,nan] vs ρ(rep)=0.9856 (shared 3); science:deepseek_flash ρ(L2)=-0.0418 [-0.8582,0.564] vs ρ(rep)=0.7354 (shared 10); science:gemini_flash ρ(L2)=0.3553 [0.129,1] vs ρ(rep)=0.9149 (shared 7); science:gpt_luna ρ(L2)=-0.4586 [-0.9554,0.1763] vs ρ(rep)=0.6792 (shared 14)

## Divergence from L0 English, by level (D = 1 − Morisita–Horn; 95% CI)

| task | model | D(rep) | D(L1) | D(L2) | D(L2)−D(rep) | D(L2)−D(L1) |
|---|---|---|---|---|---|---|
| product | deepseek_flash | 0.0746 [0.0209, 0.1477] | 0.9445 [0.9148, 0.9606] | 0.8416 [0.7647, 0.9007] | 0.767 [0.66, 0.8447] | -0.1028 [-0.1841, -0.0388] |
| product | gemini_flash | 0.1456 [0.0717, 0.2447] | 0.9688 [0.9378, 0.9861] | 0.662 [0.5422, 0.7717] | 0.5164 [0.3477, 0.6453] | -0.3068 [-0.4339, -0.1974] |
| product | gpt_luna | 0.0051 [0, 0.0237] | 0.9932 [0.9859, 0.9932] | 0.7471 [0.6524, 0.8288] | 0.7419 [0.644, 0.8272] | -0.2461 [-0.3415, -0.1648] |
| science | deepseek_flash | 0.034 [0.0004, 0.1052] | 1.0 [1.0, 1.0] | 0.9351 [0.8932, 0.9667] | 0.9011 [0.8134, 0.9529] | -0.0649 [-0.1068, -0.0333] |
| science | gemini_flash | 0.0271 [0, 0.0899] | 1.0 [1.0, 1.0] | 0.3789 [0.2583, 0.4992] | 0.3518 [0.2365, 0.4612] | -0.6211 [-0.7417, -0.5008] |
| science | gpt_luna | 0.0628 [0.0086, 0.175] | 0.9995 [0.9987, 0.9995] | 0.8084 [0.7098, 0.8818] | 0.7456 [0.5988, 0.8472] | -0.1911 [-0.2897, -0.1173] |

## Per-cell richness, coverage and value

| task | model | level | n | S_obs | f1 | f2 | N̂ | Ĉ | modal share | S_V | N̂_V [lo, hi] | Q_V | mean value | disp all | disp valuable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| product | deepseek_flash | L0_en | 250 | 93 | 61 | 13 | 223.7143 | 0.756 | 0.116 | 0 | 0.0 [0, 130.7143] | 0.0 | 3.3603 | 0.5228 | nan |
| product | deepseek_flash | L0_en_rep | 250 | 90 | 56 | 9 | 244.0 | 0.776 | 0.132 | 0 | 0.0 [0, 154.0] | 0.0 | 3.3324 | 0.5141 | nan |
| product | deepseek_flash | L1_en_cn | 250 | 137 | 95 | 19 | 360.25 | 0.62 | 0.056 | 0 | 0.0 [0, 223.25] | 0.0 | 3.3652 | 0.4983 | nan |
| product | deepseek_flash | L2_zh | 250 | 58 | 36 | 8 | 128.0 | 0.856 | 0.264 | 0 | 0.0 [0, 70.0] | 0.0 | 3.3269 | 0.459 | nan |
| product | gemini_flash | L0_en | 250 | 86 | 48 | 13 | 166.5714 | 0.808 | 0.084 | 0 | 0.0 [0, 80.5714] | 0.0 | 3.5064 | 0.5757 | nan |
| product | gemini_flash | L0_en_rep | 250 | 84 | 43 | 15 | 140.4375 | 0.828 | 0.08 | 0 | 0.0 [0, 56.4375] | 0.0 | 3.4801 | 0.5601 | nan |
| product | gemini_flash | L1_en_cn | 250 | 29 | 12 | 7 | 37.25 | 0.952 | 0.316 | 0 | 0.0 [0, 8.25] | 0.0 | 3.618 | 0.4363 | nan |
| product | gemini_flash | L2_zh | 250 | 49 | 29 | 6 | 107.0 | 0.884 | 0.408 | 0 | 0.0 [0, 58.0] | 0.0 | 3.4553 | 0.4769 | nan |
| product | gpt_luna | L0_en | 250 | 6 | 0 | 2 | 6.0 | 1.0 | 0.556 | 0 | 0.0 [0, 0.0] | 0.0 | 3.5217 | 0.0408 | nan |
| product | gpt_luna | L0_en_rep | 250 | 8 | 2 | 1 | 8.5 | 0.992 | 0.56 | 0 | 0.0 [0, 0.5] | 0.0 | 3.5224 | 0.0706 | nan |
| product | gpt_luna | L1_en_cn | 250 | 65 | 36 | 10 | 122.2727 | 0.856 | 0.108 | 0 | 0.0 [0, 57.2727] | 0.0 | 3.4493 | 0.4289 | nan |
| product | gpt_luna | L2_zh | 250 | 47 | 19 | 6 | 71.4286 | 0.924 | 0.26 | 0 | 0.0 [0, 24.4286] | 0.0 | 3.3975 | 0.3702 | nan |
| science | deepseek_flash | L0_en | 150 | 29 | 17 | 2 | 74.3333 | 0.8867 | 0.28 | 9 | 22.3333 [9, 54.3333] | 0.6148 | 3.9752 | 0.134 | 0.0753 |
| science | deepseek_flash | L0_en_rep | 150 | 26 | 8 | 6 | 30.0 | 0.9467 | 0.3 | 9 | 9.5 [9, 13.0] | 0.6942 | 3.9872 | 0.1299 | 0.0856 |
| science | deepseek_flash | L1_en_cn | 150 | 25 | 6 | 6 | 27.1429 | 0.96 | 0.2067 | 0 | 0.0 [0, 2.1429] | 0.0 | 3.5924 | 0.1968 | nan |
| science | deepseek_flash | L2_zh | 150 | 27 | 7 | 4 | 31.2 | 0.9533 | 0.2733 | 0 | 0.0 [0, 4.2] | 0.0 | 3.6779 | 0.1255 | nan |
| science | gemini_flash | L0_en | 150 | 13 | 6 | 3 | 16.75 | 0.96 | 0.4 | 4 | 4.625 [4, 7.75] | 0.4352 | 3.9079 | 0.0883 | 0.0752 |
| science | gemini_flash | L0_en_rep | 150 | 10 | 2 | 3 | 10.25 | 0.9867 | 0.3133 | 3 | 3.0 [3, 3.25] | 0.3749 | 3.8797 | 0.0784 | 0.0879 |
| science | gemini_flash | L1_en_cn | 150 | 1 | 0 | 0 | 1.0 | 1.0 | 1.0 | 0 | 0.0 [0, 0.0] | 0.0 | 3.4008 | nan | nan |
| science | gemini_flash | L2_zh | 150 | 9 | 2 | 2 | 9.3333 | 0.9867 | 0.46 | 1 | 1.0 [1, 1.3333] | 0.0132 | 3.7748 | 0.0704 | nan |
| science | gpt_luna | L0_en | 150 | 25 | 6 | 4 | 28.0 | 0.96 | 0.1667 | 11 | 12.0 [11, 14.0] | 0.448 | 3.9603 | 0.0946 | 0.0732 |
| science | gpt_luna | L0_en_rep | 150 | 22 | 6 | 5 | 24.5 | 0.96 | 0.2467 | 8 | 8.0 [8, 10.5] | 0.4416 | 3.9689 | 0.0979 | 0.0578 |
| science | gpt_luna | L1_en_cn | 150 | 9 | 4 | 0 | 15.0 | 0.9733 | 0.5333 | 0 | 0.0 [0, 6.0] | 0.0 | 3.7423 | 0.1323 | nan |
| science | gpt_luna | L2_zh | 150 | 24 | 8 | 7 | 27.5 | 0.9467 | 0.2267 | 4 | 4.875 [4, 7.5] | 0.0379 | 3.7533 | 0.0996 | 0.0697 |
