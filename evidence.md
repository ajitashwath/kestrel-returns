# Evidence
Backtests (train on past, score later months; see evidence/backtest.json):
| Window | n | base rate | AUC | PR-AUC | top-30% precision | top-30% recall | net of calling top 30% (Rs / 700 orders) |
|---|---|---|---|---|---|---|---|
| Oct–Dec 2025 | 2,082 | 10.8% | 0.771 | 0.343 | 24.6% | 68.4% | 11,384 |
| Jan–Mar 2026 | 2,126 | 11.6% | 0.775 | 0.393 | 25.2% | 65.2% | 11,884 |
| Apr–Jun 2026 | 2,126 (245 returns) | 11.5% | 0.788 | 0.419 | 26.0% | 67.8% | 12,546 |
Calibration (Apr–Jun): predicted 1.6% → actual 0.9% in lowest decile; 41.6% → 43.2% in highest. Reasonable.
Error: ~32% of returns missed (97% of missed are first-time returners); 3 of 4 flagged orders are not returned; Shield customers are 37% of false positives.
Leak check: adding service event raises AUC 0.75→0.96 on train history, but is unavailable at dispatch.
Accuracy: flagging top 30% scores ~80%; only thresholds above ~0.4 (flagging <4%) match the all-"no" baseline of ~88.5%. Nothing gets near 95%.
