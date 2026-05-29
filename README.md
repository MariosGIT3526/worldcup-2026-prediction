# World Cup 2026 Prediction

Predicting FIFA World Cup 2026 match outcomes (results, goals, penalties) using
historical international match data and machine learning.

## Dataset

International football results from 1872 to present — ~48,000 international
matches with scores, tournament, and venue.

**Note:** Raw data is not included. Download from
https://www.kaggle.com/datasets/martj42/international-football-results-1872-to-present
and place `results.csv`, `shootouts.csv`, `goalscorers.csv` in `data/raw/`.

## Project Structure

worldcup-2026-prediction/
├── data/raw/
├── data/processed/
├── notebooks/
├── models/
├── submissions/
└── src/

## Setup

conda create -n worldcup python=3.11
conda activate worldcup
pip install -r requirements.txt

## Results

| Model | Val Accuracy | Goals RMSE |
|-------|-------------|------------|
| Elo baseline | TBD | TBD |
| Logistic Regression | TBD | TBD |
| XGBoost | TBD | TBD |