# Back-translation control — main (n = 100 English originals, en→zh→en, criteria v3)

## product (n = 50)
- embedding cosine original vs back-translation: median 0.987, min 0.907; share below the candidate cutoff 0.55: 0.000
- dedup judge on adjudicated pairs: judged DIFFERENT (false split) standard 0.000, strict 0.000
- **false-split floor (filter or judge), standard granularity: 0.000**
- value judge, back-translation − original (two-dimension mean): -0.020 [-0.080, +0.040]; |diff| ≥ 1: 0.00

## science (n = 50)
- embedding cosine original vs back-translation: median 0.987, min 0.919; share below the candidate cutoff 0.55: 0.000
- dedup judge on adjudicated pairs: judged DIFFERENT (false split) standard 0.000, strict 0.000
- **false-split floor (filter or judge), standard granularity: 0.000**
- value judge, back-translation − original (two-dimension mean): -0.020 [-0.070, +0.030]; |diff| ≥ 1: 0.00

## Divergence the floor can produce (L0_en vs L0_en_rep with a fraction s of rep samples split into unique ideas; 200 draws)
| task | model | s | D(rep) observed | D(rep, s split) mean [2.5%, 97.5%] | D(L2) observed |
|---|---|---|---|---|---|
| product | deepseek_flash | 0.000 | 0.075 | 0.075 [0.075, 0.075] | 0.842 |
| product | gemini_flash | 0.000 | 0.146 | 0.146 [0.146, 0.146] | 0.662 |
| product | gpt_luna | 0.000 | 0.005 | 0.005 [0.005, 0.005] | 0.747 |
| science | deepseek_flash | 0.000 | 0.034 | 0.034 [0.034, 0.034] | 0.935 |
| science | gemini_flash | 0.000 | 0.027 | 0.027 [0.027, 0.027] | 0.379 |
| science | gpt_luna | 0.000 | 0.063 | 0.063 [0.063, 0.063] | 0.808 |
