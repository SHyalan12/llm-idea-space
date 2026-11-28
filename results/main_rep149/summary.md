# N–P–V summary — main (standard granularity, value=en, value: isotonic-calibrated, B=1000 (Chao assemblage bootstrap, recentred percentile intervals))

## Pre-registered decision rules (bootstrap 95% CI of the difference excludes 0)

- H1 (space non-identity): D(L2) − D(rep) > 0 in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)  — rule: ≥ 5 of 6
- Ordered factor, M-language over M-context: D(L2) − D(L1) > 0 in 0/6; reverse (L1 farther than L2) in 5/6 (product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)  — rule: ≥ 4 of 6
- L1 vs baseline: D(L1) − D(rep) > 0 in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)
- H3 (complementary richness): gain(L2) − gain(rep) > 0 in 3/6 (product:gpt_luna, science:deepseek_flash, science:gpt_luna); union N̂ difference > 0 in 1/6 (product:gpt_luna)
- H4 (valuable complementarity): N̂_V(L0∪L2) − N̂_V(L0∪rep) > 0 in 0/6
- C2 (capability): valuable share L2 − L0 CI excludes 0 downward in 3/6 (science:deepseek_flash, science:gemini_flash, science:gpt_luna); mean value L2 − L0 CI excludes 0 downward in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)
- H2 (rank correlation, estimable only with ≥ 5 shared ideas): product:deepseek_flash ρ(L2)=0.1912 [-0.1883,0.9992] vs ρ(rep)=0.4644 (shared 13); product:gemini_flash ρ(L2)=0.5397 [-0.2683,1] vs ρ(rep)=0.4951 (shared 19); product:gpt_luna ρ(L2)=nan [nan,nan] vs ρ(rep)=0.9856 (shared 3); science:deepseek_flash ρ(L2)=-0.0418 [-0.8069,0.6275] vs ρ(rep)=0.7354 (shared 10); science:gemini_flash ρ(L2)=0.3553 [0.1553,1] vs ρ(rep)=0.9149 (shared 7); science:gpt_luna ρ(L2)=-0.4586 [-0.9885,0.2112] vs ρ(rep)=0.6792 (shared 14)

## Divergence from L0 English, by level (D = 1 − Morisita–Horn; 95% CI)

| task | model | D(rep) | D(L1) | D(L2) | D(L2)−D(rep) | D(L2)−D(L1) |
|---|---|---|---|---|---|---|
| product | deepseek_flash | 0.1393 [0.0541, 0.2677] | 0.9344 [0.8889, 0.9541] | 0.8934 [0.8228, 0.9436] | 0.7541 [0.6163, 0.8567] | -0.041 [-0.1163, 0.0244] |
| product | gemini_flash | 0.1896 [0.0816, 0.3157] | 0.967 [0.9375, 0.9778] | 0.7685 [0.6335, 0.8764] | 0.5788 [0.4152, 0.7268] | -0.1985 [-0.3361, -0.0916] |
| product | gpt_luna | 0.0055 [0, 0.0419] | 0.9954 [0.9897, 0.9954] | 0.7741 [0.6581, 0.8777] | 0.7686 [0.651, 0.8752] | -0.2213 [-0.3388, -0.1192] |
| science | deepseek_flash | 0.034 [0.0011, 0.1029] | 1.0 [1.0, 1.0] | 0.9351 [0.8889, 0.9625] | 0.9011 [0.8145, 0.9505] | -0.0649 [-0.1111, -0.0375] |
| science | gemini_flash | 0.0271 [0, 0.0976] | 1.0 [1.0, 1.0] | 0.3789 [0.2608, 0.5078] | 0.3518 [0.2416, 0.4614] | -0.6211 [-0.7392, -0.4922] |
| science | gpt_luna | 0.0628 [0.0074, 0.1738] | 0.9995 [0.9986, 0.9995] | 0.8084 [0.7214, 0.8838] | 0.7456 [0.6046, 0.8538] | -0.1911 [-0.278, -0.1156] |

## Per-cell richness, coverage and value

| task | model | level | n | S_obs | f1 | f2 | N̂ | Ĉ | modal share | S_V | N̂_V [lo, hi] | Q_V | mean value | disp all | disp valuable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| product | deepseek_flash | L0_en | 150 | 63 | 41 | 8 | 154.1111 | 0.7267 | 0.12 | 0 | 0.0 [0, 91.1111] | 0.0 | 3.3934 | 0.5204 | nan |
| product | deepseek_flash | L0_en_rep | 150 | 67 | 43 | 10 | 149.0909 | 0.7133 | 0.1533 | 0 | 0.0 [0, 82.0909] | 0.0 | 3.3342 | 0.5205 | nan |
| product | deepseek_flash | L1_en_cn | 150 | 93 | 67 | 13 | 250.9286 | 0.5533 | 0.0667 | 0 | 0.0 [0, 157.9286] | 0.0 | 3.3715 | 0.4919 | nan |
| product | deepseek_flash | L2_zh | 150 | 38 | 23 | 4 | 88.6 | 0.8467 | 0.3133 | 0 | 0.0 [0, 50.6] | 0.0 | 3.3309 | 0.4284 | nan |
| product | gemini_flash | L0_en | 150 | 64 | 37 | 13 | 111.5714 | 0.7533 | 0.0867 | 0 | 0.0 [0, 47.5714] | 0.0 | 3.507 | 0.5611 | nan |
| product | gemini_flash | L0_en_rep | 150 | 63 | 35 | 12 | 108.7692 | 0.7667 | 0.0733 | 0 | 0.0 [0, 45.7692] | 0.0 | 3.4897 | 0.5413 | nan |
| product | gemini_flash | L1_en_cn | 150 | 22 | 10 | 2 | 37.0 | 0.9333 | 0.3 | 0 | 0.0 [0, 15.0] | 0.0 | 3.6024 | 0.4078 | nan |
| product | gemini_flash | L2_zh | 150 | 35 | 20 | 3 | 82.5 | 0.8667 | 0.4333 | 0 | 0.0 [0, 47.5] | 0.0 | 3.4655 | 0.4711 | nan |
| product | gpt_luna | L0_en | 150 | 6 | 2 | 0 | 7.0 | 0.9867 | 0.54 | 0 | 0.0 [0, 1.0] | 0.0 | 3.5244 | 0.0432 | nan |
| product | gpt_luna | L0_en_rep | 150 | 8 | 2 | 1 | 8.5 | 0.9867 | 0.5667 | 0 | 0.0 [0, 0.5] | 0.0 | 3.517 | 0.07 | nan |
| product | gpt_luna | L1_en_cn | 150 | 48 | 30 | 4 | 135.0 | 0.8 | 0.1333 | 0 | 0.0 [0, 87.0] | 0.0 | 3.4718 | 0.4371 | nan |
| product | gpt_luna | L2_zh | 150 | 36 | 16 | 4 | 60.0 | 0.8933 | 0.2667 | 0 | 0.0 [0, 24.0] | 0.0 | 3.4077 | 0.3416 | nan |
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
