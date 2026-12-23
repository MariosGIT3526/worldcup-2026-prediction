# World Cup 2026 Prediction

Forecasting the 2026 FIFA World Cup for a DataCamp competition. All predictions had to be made before the first match.

**The forecast correctly picked Spain to win and Argentina as the other finalist**, along with 10 of 12 group winners and 3 of 4 semi-finalists.

The project has two parts:

1. **Full-bracket forecast:** a ratings-based model (Elo and FIFA rankings) that predicts all 104 matches, from the group stage to the final.
2. **Machine learning models:** logistic regression, XGBoost, and Poisson regression trained on about 32,000 international matches and tested on later ones.

## Forecast vs. Actual Results

How the submitted 104-match forecast did, compared with simply backing the teams with the highest Elo ratings:

| Measure | Forecast | Highest Elo |
|---|---|---|
| Champion | **Spain ✓** | Spain ✓ |
| Finalists | **2 of 2** | 2 of 2 |
| Semi-finalists | 3 of 4 | 4 of 4 |
| Quarter-finalists | **5 of 8** | 4 of 8 |
| Round of 16 teams | **11 of 16** | 9 of 16 |
| Round of 32 teams | 25 of 32 | 27 of 32 |
| Group winners | **10 of 12** | 9 of 12 |
| Group match results (win / draw / loss) | **46 of 72 (64%)** | 44 of 72 (61%) |
| Exact group scores | 7 of 72 | n/a |

The forecast was slightly ahead on most measures, but the gaps are small for a single tournament. Scores come from `src/score_forecast.py`. Competition standings are on the [DataCamp leaderboard](https://datacamp.github.io/competitions-content/).

## Machine Learning Results

Trained on matches from 1980–2021 and tested on 4,405 matches from January 2022 to March 2026.

| Outcome model (home win / draw / away win) | Test accuracy |
|---|---|
| Always predict a home win | 47.5% |
| Elo gap rule | 57.0% |
| XGBoost (12 features) | 59.6% |
| Logistic regression (12 features) | 59.7% |
| **Logistic regression (8 features, selected)** | **60.1%** |

| Goals model | Home RMSE | Away RMSE | Average |
|---|---|---|---|
| Poisson regression (8 features) | 1.357 | 1.136 | 1.246 |

## Key Findings

- **XGBoost did not beat logistic regression.** The two were effectively tied, so I kept the simpler model.
- **Draws are very hard to predict.** They were 23% of test matches, but the models caught only about 1% of them. Doubling the weight on draws raised that to 49%, but cut accuracy from 59.6% to 53.3%.
- **Chasing draws cost competition points.** Average points for picking the winner fell from 23.85 to 21.33 per match, so I left draws unweighted.
- **The Elo gap between teams was the strongest predictor** of both results and goals.

## Full-Bracket Forecast

The ratings-based model converts Elo gaps into win probabilities and team strength into scorelines. It then builds the group tables, assigns the third-place qualifiers, and plays out the knockout bracket.

**Predicted champion:** Spain, over Argentina on penalties.

The logistic regression model was also run on the 72 group-stage matches. The two approaches agreed on 9 of 12 group winners.

## Notebooks

| Notebook | Purpose |
|---|---|
| `01_eda.ipynb` | Explore match history, goals, draws, and home advantage |
| `02_feature_engineering.ipynb` | Build pre-match Elo ratings, recent form, and match context |
| `03_modeling.ipynb` | Compare baselines, logistic regression, XGBoost, and Poisson models |
| `04_predictions.ipynb` | Predict group-stage matches and compare the two approaches |
| `05_full_bracket_forecast.ipynb` | Forecast all 104 matches with the ratings-based model |

## Limitations

- The 8-feature model was chosen using the same test set reported above, so its 0.4-point gain over 12 features may not hold on new matches.
- The machine learning models were not used for the submitted forecast and have not been scored against the tournament.
- In `team_ratings.csv`, some ratings for lower-ranked teams are estimates.

## How to Run

```bash
conda create -n worldcup python=3.11
conda activate worldcup
pip install -r requirements.txt
```

Raw data is not included. Download the [international football results dataset](https://www.kaggle.com/datasets/martj42/international-football-results-1872-to-present), put `results.csv`, `shootouts.csv`, and `goalscorers.csv` in `data/raw/`, then run notebooks 01–03 in order.

To score the forecast, download the same dataset again (it now includes the tournament) and run `python src/score_forecast.py path/to/results.csv`.

Notebooks 04 and 05 also need fixture files provided by the DataCamp competition: `data/raw/group_fixtures.csv` for 04, and `notebooks/data/group_fixtures.csv` and `notebooks/data/knockout_slots.csv` for 05.
