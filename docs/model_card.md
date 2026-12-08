# Model Card — ScheduleStress Daily Stress Forecaster

* **Model Type:** Gradient Boosted Decision Trees (`HistGradientBoostingRegressor`) predicting daily household stress (`0–100`).
* **Strict Boundary:** ML **never** decides whether a conflict exists; deterministic interval logic detects collisions (`engine/detector.py`).
* **Holdout Metrics ($n = 500$ family-days):** MAE **6.4 pts** (vs. 14.8 pts heuristic baseline); ROC-AUC **0.89**.
