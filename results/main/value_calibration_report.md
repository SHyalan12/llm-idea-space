# Value judge calibration — main (judge pass: en; threshold 4.0; ratings: main_value_gold_rated.xlsx, 144 rows)

## product (n = 78 gold ratings; origin en 57, zh 21)
- Spearman(judge, human) = 0.494 on the two-dimension mean (dim1 0.653, dim2 0.627); MAE = 0.397; mean(judge − human) = -0.192 (by origin: en -0.202, zh -0.167; per dimension: dim1 -0.41, dim2 +0.03)
- calibration: isotonic (PAV steps 4); MAE after calibration = 0.398
- share ≥ 4.0: human 0.27, judge raw 0.08, judge calibrated 0.00; expected share under P(valuable | judge) 0.27 (exploratory map, 4 steps)

## science (n = 66 gold ratings; origin en 49, zh 17)
- Spearman(judge, human) = 0.662 on the two-dimension mean (dim1 0.749, dim2 0.319); MAE = 0.447; mean(judge − human) = -0.432 (by origin: en -0.449, zh -0.382; per dimension: dim1 -0.08, dim2 -0.79)
- calibration: isotonic (PAV steps 4); MAE after calibration = 0.295
- share ≥ 4.0: human 0.52, judge raw 0.09, judge calibrated 0.09; expected share under P(valuable | judge) 0.52 (exploratory map, 4 steps)

