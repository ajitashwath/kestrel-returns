# Kestrel Home — returns risk (Variant A)

Predicts which orders will be returned and recommends a **pre-dispatch confirmation call** (not a hold). No paid API, no keys, no network.

## Run (clean machine, Python 3.10+)
```
pip install -r requirements.txt
python service/app.py          # open http://localhost:8000
```
`service/model.joblib` is committed, so no training is needed. Endpoint: `POST /predict` with one order as JSON
(required: sku, sales_channel, payment_mode, discount_pct, qty, order_value_inr, promised_delivery_days,
customer_prior_orders, customer_prior_returns; optional: shield_member, is_gift, delivery_pincode). Bad input returns a 400 with a plain message.

```
curl -s localhost:8000/predict -H 'Content-Type: application/json' -d '{"sku":"KH-RV-03","sales_channel":"marketplace","payment_mode":"cod","discount_pct":25,"qty":1,"order_value_inr":22000,"promised_delivery_days":9,"customer_prior_orders":4,"customer_prior_returns":2,"shield_member":"Y"}'
```

## Retrain / regenerate predictions
Kestrel data is confidential (ops policy §10) and is **not** in this repo (`data/` is git-ignored). Put the CSVs in `data/` and run
`python train.py data` (writes `predictions.csv`, `evidence/backtest.json`, `service/model.joblib`).

## Decisions
1. **Leakage removed.** `last_service_event_type` and `pickup_scheduled_at` are written only after a return is approved (policy §7): REVERSE_PICKUP = 100% returned, pickup booked = 94%. With them AUC is 0.96; at dispatch they are unavailable (test has only NONE / INSTALL_BOOKED, and INSTALL_BOOKED never appears in train). Dropped.
2. **Duplicates:** 651 partner_feed rows are exact repeats of crm rows; de-duplicated. `source` not used.
3. **October 2025 order values are ×100** (gateway stored paise): detected by ratio to list price and corrected.
4. **Time-based validation** (train on the past, test on later months), since the test file is the most recent 3 months.
5. **Logistic regression** beat gradient boosting in backtests (AUC ~0.78 vs ~0.75) and gives readable reasons. SKU, state, hour, notes, tenure dropped: no lift.
6. **95% accuracy is not achievable and is the wrong metric**: predicting "no return" for everything already scores ~88.5%. Scores are ranked probabilities.
7. **Hold vs call:** a call pays for itself; a hold is break-even or negative (12% cancel rate). The service recommends calls.

## Known limits
- Trained on ~15 months; re-check monthly for drift.
- Call benefit uses the policy's 35% "prevented" rate from a spring pilot; hold cost needs Finance's margin per order (assumed Rs 500–1,500).
- Reasons are the model's largest contributions (association, not causation).
- Legacy-Zoho UTC timestamps only affect resolution events, which are not used.
