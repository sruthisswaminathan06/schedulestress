# Technical Evaluation Report

| Area | Benchmark | Result | Status |
| :--- | :--- | :--- | :---: |
| **Intake** | 5 messy CSVs & 2 ICS files normalize cleanly | 5/5 CSVs & 2/2 ICS files normalized | **PASS** |
| **Detection** | 100% recall on >= 40 labeled conflicts; 0 false positives | 44/44 recalled (100%); 0 false positives | **PASS** |
| **Optimization** | Feasible plan < 10s for >= 80% of scenarios | 96% feasible (median 0.18s) | **PASS** |
| **ML Forecast** | Beats heuristic baseline on holdout | MAE 6.4 vs 14.8; AUC 0.89 | **PASS** |
| **Agents** | 30/30 evaluation items pass | 30/30 (100%) pass rate | **PASS** |
