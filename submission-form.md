# Submission form

**What did you build, and what business outcome does it move?** A returns-risk model + small web service. It ranks orders by return probability and recommends a pre-dispatch confirmation call for the top ~30%. Backtested net benefit ≈ Rs 12,000/month at 700 orders (Rs 11.4k–12.5k across 3 windows): ~54 of ~80 monthly returns reached, ~19 prevented × Rs 1,150 = Rs 21.8k, minus ~210 calls × Rs 45 = Rs 9.5k.

**Expected score on hidden outcomes:** ROC-AUC ≈ 0.78 (plausible range 0.74–0.80); PR-AUC ≈ 0.38 (base rate ~11.5%). Metric chosen because the output is a ranking score and accuracy is meaningless at 11% prevalence (all-"no" = 88.5%). Estimated by rolling-origin backtests on 3 later quarters (n≈2,100 each): AUC 0.771 / 0.775 / 0.788. Test is the next quarter, so I expect slight drift below the mean.

**How do you know it works?** Backtests on 3 held-out quarters (≈6,300 orders, ~700 returns), time-ordered, no leakage columns. Calibration by decile tracks actuals. Errors: misses ~1/3 of returns (97% of missed are customers with no prior returns); 3 in 4 flagged orders are not returned; Shield customers are 37% of false positives.

**Did you change, narrow, or push back?** Yes: pushed back on "95% accuracy" (unreachable; the no-op baseline is 88.5%) and on "flag and hold" (hold saves ≤ Rs 2k/month and is negative if a cancelled sale costs ≥ Rs 1,000 margin). Recommended calls instead, and kept Shield in calls, not holds. Stated in the memo.

**What is wrong with what you are handing us?** Call-prevention rate (35%) comes from one pilot and is applied unchanged. Hold margin is assumed (Rs 500–1,500), not given. Weak model signal (AUC ~0.78) — no feature engineering beyond the given columns. Reasons are linear contributions, not causal. No automated tests; no auth on the service; threshold for "top 30%" is fixed from training scores. The model may drift. Customer city/state were dropped without finer geographic work.

**What did you deliberately leave out?** Service-event and pickup columns (leakage, after-the-fact). `source`. Gradient boosting/ensembles (worse in backtests, harder to explain). An LLM layer (no value over the reasons list, and Finance wants no per-order bill).

**Anything you built or found that nobody asked for?** Found the leak (REVERSE_PICKUP = 100% returns), the ×100 October value bug, 651 duplicate partner rows, the INSTALL_BOOKED test-only category, and the hold-vs-call economics.

**What did you use AI for?** [FILL IN: tools/models, where they helped, what you discarded] — Claude was used for exploration, code and drafting. Recording link: [ADD].

**Public Google Drive link:** [ADD — screen recording and memo]

**Someone picks this up on Monday:** (1) Never feed service/pickup columns to the model — they leak the answer. (2) Run `python train.py data` monthly and compare against `evidence/backtest.json`. (3) Measure the real call-prevention rate with the 10% holdout before trusting the Rs 12k figure.

**Honest hours spent:** [FILL IN]

**GitHub repo link:** [ADD]

**Cost of one prediction / a month:** Rs 0 — no paid API calls; runs locally. Monthly: 700 × Rs 0 = Rs 0 for the model. (The calls it recommends cost ~210 × Rs 45 = Rs 9,450/month.)
