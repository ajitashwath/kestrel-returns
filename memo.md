# Memo to Ritu Deshpande — Returns

**The decision.** Don't hold orders. Call the riskiest ~30% of orders before dispatch instead. The model ranks orders well enough to point the calls, but not well enough to stop shipments.

**The number.** 95% accuracy can't be met by any model on this data, and it isn't the right bar: saying "no order will be returned" is already ~88.5% accurate. Our model, tested on months it had not seen, picks out the 30% of orders that contain about two-thirds of the returns (about 26% of those orders do come back, against 11.5% overall). Ranking quality (AUC) is about 0.78 on a 0.5–1.0 scale. At the same time, roughly three in four flagged orders would not have been returned, so a hold would block many good orders.

**The rupees** (about 700 orders a month, Rs 1,150 per return per Finance, Rs 45 per call, 35% of returns on called orders prevented per your spring pilot).
- Today: ~80 returns a month ≈ Rs 92,000.
- Calling the top 30% (~210 calls = Rs 9,500) reaches ~54 of those returns and prevents ~19, worth ~Rs 21,800. **Net ≈ Rs 12,000 a month** (Rs 11,000–12,500 across three test windows).
- Holding the same orders: 12% cancel. That saves at most Rs 0–2,000 a month and turns **negative** if a lost sale costs us Rs 1,000 or more in margin. Farhan should confirm this figure; I assumed Rs 500–1,500.
- No per-order model bill: the model runs locally at zero cost.

**Next week.**
1. Restart the confirmation calls, aimed at the model's top 30% (scores in predictions / the screen), for four weeks, with a random 10% of flagged orders left uncalled so we can measure the real prevention rate.
2. Keep Shield members in the calls, not the holds: they make up ~22% of orders but ~41% of flagged ones (their returns are free). A call is a courtesy; a hold would hurt your best customers.
3. Re-set the board message from "95% accuracy" to "Rs ~12,000 a month saved, measured". Ask Finance for margin per order so we can re-check the hold question, and ask Tanmay to stop service/pickup data reaching the model view.

**Caveats.** The call benefit rests on one pilot. Roughly a third of returns will be missed, mostly first-time customers with no warning signs. Re-check the model monthly.
