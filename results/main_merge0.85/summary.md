# N–P–V summary — main (standard granularity, value=en, value: isotonic-calibrated, B=1000 (Chao assemblage bootstrap, recentred percentile intervals), merge cosine>=0.85)

## Pre-registered decision rules (bootstrap 95% CI of the difference excludes 0)

- H1 (space non-identity): D(L2) − D(rep) > 0 in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)  — rule: ≥ 5 of 6
- Ordered factor, M-language over M-context: D(L2) − D(L1) > 0 in 0/6; reverse (L1 farther than L2) in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)  — rule: ≥ 4 of 6
- L1 vs baseline: D(L1) − D(rep) > 0 in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)
- H3 (complementary richness): gain(L2) − gain(rep) > 0 in 1/6 (product:gpt_luna); union N̂ difference > 0 in 1/6 (product:gpt_luna)
- H4 (valuable complementarity): N̂_V(L0∪L2) − N̂_V(L0∪rep) > 0 in 0/6
- C2 (capability): valuable share L2 − L0 CI excludes 0 downward in 1/6 (science:deepseek_flash); mean value L2 − L0 CI excludes 0 downward in 6/6 (product:deepseek_flash, product:gemini_flash, product:gpt_luna, science:deepseek_flash, science:gemini_flash, science:gpt_luna)
- H2 (rank correlation, estimable only with ≥ 5 shared ideas): product:deepseek_flash ρ(L2)=0.3307 [-0.2585,0.8785] vs ρ(rep)=0.6057 (shared 18); product:gemini_flash ρ(L2)=0.4903 [0.0981,0.7718] vs ρ(rep)=0.4109 (shared 25); product:gpt_luna ρ(L2)=nan [nan,nan] vs ρ(rep)=1.0 (shared 3); science:deepseek_flash ρ(L2)=0.666 [0.4444,0.8631] vs ρ(rep)=0.8245 (shared 7); science:gemini_flash ρ(L2)=nan [nan,nan] vs ρ(rep)=0.8208 (shared 3); science:gpt_luna ρ(L2)=-0.286 [-0.8409,0.41] vs ρ(rep)=0.7906 (shared 10)

## Divergence from L0 English, by level (D = 1 − Morisita–Horn; 95% CI)

| task | model | D(rep) | D(L1) | D(L2) | D(L2)−D(rep) | D(L2)−D(L1) |
|---|---|---|---|---|---|---|
| product | deepseek_flash | 0.0725 [0.0247, 0.1525] | 0.9213 [0.8827, 0.946] | 0.7686 [0.6818, 0.846] | 0.6961 [0.5867, 0.7808] | -0.1526 [-0.2364, -0.0746] |
| product | gemini_flash | 0.132 [0.0603, 0.2242] | 0.9691 [0.9422, 0.9863] | 0.6137 [0.4812, 0.7234] | 0.4817 [0.3152, 0.6021] | -0.3554 [-0.4907, -0.2419] |
| product | gpt_luna | 0.0055 [0, 0.0253] | 0.9932 [0.9858, 0.9932] | 0.7827 [0.7027, 0.8548] | 0.7772 [0.6925, 0.8514] | -0.2104 [-0.2914, -0.1373] |
| science | deepseek_flash | 0.031 [0, 0.0958] | 1.0 [1.0, 1.0] | 0.7531 [0.6397, 0.8473] | 0.7221 [0.5783, 0.8261] | -0.2469 [-0.3603, -0.1527] |
| science | gemini_flash | 0.0174 [0.0004, 0.073] | 1.0 [1.0, 1.0] | 0.2509 [0.1655, 0.3555] | 0.2335 [0.1503, 0.3186] | -0.7491 [-0.8345, -0.6445] |
| science | gpt_luna | 0.06 [0.0027, 0.1695] | 0.999 [0.9974, 0.999] | 0.7939 [0.6945, 0.879] | 0.7338 [0.5666, 0.8535] | -0.2051 [-0.3037, -0.12] |

## Per-cell richness, coverage and value

| task | model | level | n | S_obs | f1 | f2 | N̂ | Ĉ | modal share | S_V | N̂_V [lo, hi] | Q_V | mean value | disp all | disp valuable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| product | deepseek_flash | L0_en | 250 | 87 | 57 | 11 | 220.0 | 0.772 | 0.116 | 0 | 0.0 [0, 133.0] | 0.0 | 3.3614 | 0.5365 | nan |
| product | deepseek_flash | L0_en_rep | 250 | 84 | 52 | 8 | 231.3333 | 0.792 | 0.132 | 0 | 0.0 [0, 147.3333] | 0.0 | 3.3391 | 0.5305 | nan |
| product | deepseek_flash | L1_en_cn | 250 | 134 | 91 | 19 | 338.75 | 0.636 | 0.056 | 0 | 0.0 [0, 204.75] | 0.0 | 3.3641 | 0.5014 | nan |
| product | deepseek_flash | L2_zh | 250 | 49 | 31 | 8 | 100.6667 | 0.876 | 0.264 | 0 | 0.0 [0, 51.6667] | 0.0 | 3.3252 | 0.4856 | nan |
| product | gemini_flash | L0_en | 250 | 83 | 46 | 12 | 162.6154 | 0.816 | 0.088 | 0 | 0.0 [0, 79.6154] | 0.0 | 3.5081 | 0.5792 | nan |
| product | gemini_flash | L0_en_rep | 250 | 80 | 39 | 15 | 126.3125 | 0.844 | 0.08 | 0 | 0.0 [0, 46.3125] | 0.0 | 3.482 | 0.5648 | nan |
| product | gemini_flash | L1_en_cn | 250 | 29 | 12 | 7 | 37.25 | 0.952 | 0.316 | 0 | 0.0 [0, 8.25] | 0.0 | 3.6168 | 0.4422 | nan |
| product | gemini_flash | L2_zh | 250 | 46 | 27 | 5 | 104.5 | 0.892 | 0.44 | 0 | 0.0 [0, 58.5] | 0.0 | 3.4534 | 0.486 | nan |
| product | gpt_luna | L0_en | 250 | 5 | 0 | 1 | 5.0 | 1.0 | 0.556 | 0 | 0.0 [0, 0.0] | 0.0 | 3.5206 | 0.0374 | nan |
| product | gpt_luna | L0_en_rep | 250 | 7 | 2 | 1 | 7.5 | 0.992 | 0.56 | 0 | 0.0 [0, 0.5] | 0.0 | 3.5212 | 0.0729 | nan |
| product | gpt_luna | L1_en_cn | 250 | 63 | 35 | 8 | 129.1111 | 0.86 | 0.108 | 0 | 0.0 [0, 66.1111] | 0.0 | 3.4511 | 0.4299 | nan |
| product | gpt_luna | L2_zh | 250 | 33 | 15 | 4 | 54.0 | 0.94 | 0.388 | 0 | 0.0 [0, 21.0] | 0.0 | 3.3924 | 0.4068 | nan |
| science | deepseek_flash | L0_en | 150 | 24 | 13 | 3 | 43.5 | 0.9133 | 0.28 | 8 | 14.0 [8, 27.5] | 0.6272 | 3.9659 | 0.1392 | 0.0798 |
| science | deepseek_flash | L0_en_rep | 150 | 22 | 6 | 4 | 25.0 | 0.96 | 0.3 | 8 | 8.5 [8, 11.0] | 0.672 | 3.976 | 0.1377 | 0.0885 |
| science | deepseek_flash | L1_en_cn | 150 | 25 | 6 | 6 | 27.1429 | 0.96 | 0.2067 | 0 | 0.0 [0, 2.1429] | 0.0 | 3.5924 | 0.1968 | nan |
| science | deepseek_flash | L2_zh | 150 | 9 | 3 | 2 | 10.0 | 0.98 | 0.68 | 0 | 0.0 [0, 1.0] | 0.0 | 3.7689 | 0.1559 | nan |
| science | gemini_flash | L0_en | 150 | 8 | 3 | 2 | 9.0 | 0.98 | 0.52 | 4 | 4.3333 [4, 5.0] | 0.4443 | 3.8846 | 0.0937 | 0.075 |
| science | gemini_flash | L0_en_rep | 150 | 5 | 0 | 1 | 5.0 | 1.0 | 0.54 | 3 | 3.0 [3, 3.0] | 0.38 | 3.8538 | 0.0874 | 0.0879 |
| science | gemini_flash | L1_en_cn | 150 | 1 | 0 | 0 | 1.0 | 1.0 | 1.0 | 0 | 0.0 [0, 0.0] | 0.0 | 3.4008 | nan | nan |
| science | gemini_flash | L2_zh | 150 | 3 | 0 | 1 | 3.0 | 1.0 | 0.9467 | 1 | 1.0 [1, 1.0] | 0.0133 | 3.765 | 0.0549 | nan |
| science | gpt_luna | L0_en | 150 | 20 | 4 | 2 | 22.0 | 0.9733 | 0.1667 | 9 | 9.5 [9, 11.0] | 0.4023 | 3.9515 | 0.0948 | 0.0759 |
| science | gpt_luna | L0_en_rep | 150 | 18 | 3 | 4 | 18.6 | 0.98 | 0.2467 | 7 | 7.0 [7, 7.6] | 0.3985 | 3.9622 | 0.0993 | 0.0613 |
| science | gpt_luna | L1_en_cn | 150 | 9 | 4 | 0 | 15.0 | 0.9733 | 0.5333 | 0 | 0.0 [0, 6.0] | 0.0 | 3.7416 | 0.1324 | nan |
| science | gpt_luna | L2_zh | 150 | 11 | 3 | 5 | 11.5 | 0.98 | 0.7667 | 4 | 4.3333 [4, 4.5] | 0.0392 | 3.758 | 0.0946 | 0.0581 |
