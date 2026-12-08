"""python train.py [DATA_DIR]  -> service/model.joblib, evidence/*, predictions.csv"""
import sys, glob, json, joblib, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score, average_precision_score
from features import build, CAT, NUM
D = sys.argv[1] if len(sys.argv) > 1 else 'data'
g = lambda s: glob.glob(f'{D}/*{s}')[0]
tr = pd.read_csv(g('train.csv')).drop_duplicates('order_id')      # partner_feed re-imports are exact dupes
te = pd.read_csv(g('test_unlabelled.csv')); cu = pd.read_csv(g('customers.csv')); pr = pd.read_csv('reference/products.csv')
d = build(tr, pr_ := pr, cu).sort_values('t'); T = build(te, pr, cu)
def mk(): return make_pipeline(ColumnTransformer([('c', OneHotEncoder(handle_unknown='ignore'), CAT), ('n', StandardScaler(), NUM)]),
                               LogisticRegression(C=0.05, max_iter=3000))
res = []; R, CALL, PREV = 1150, 45, .35
for s, e in [('2025-10-01', '2026-01-01'), ('2026-01-01', '2026-04-01'), ('2026-04-01', '2026-07-01')]:
    a, b = d[d.t < s], d[(d.t >= s) & (d.t < e)]; p = mk().fit(a[CAT+NUM], a.returned).predict_proba(b[CAT+NUM])[:, 1]
    thr = np.quantile(p, .7); m = p >= thr
    res.append(dict(window=f'{s}..{e}', n=len(b), base_rate=round(b.returned.mean(), 4), auc=round(roc_auc_score(b.returned, p), 4),
                    pr_auc=round(average_precision_score(b.returned, p), 4), top30_precision=round(b.returned[m].mean(), 4),
                    top30_recall=round(b.returned[m].sum() / b.returned.sum(), 4),
                    accuracy_all_zero=round(1 - b.returned.mean(), 4),
                    call_top30_net_inr_per_700=round(((PREV*R*b.returned[m]).sum() - CALL*m.sum()) / len(b) * 700)))
json.dump(res, open('evidence/backtest.json', 'w'), indent=1); print(pd.DataFrame(res).T)
model = mk().fit(d[CAT+NUM], d.returned)
joblib.dump(dict(model=model, threshold_call=0.112, p_top30=float(np.quantile(model.predict_proba(d[CAT+NUM])[:, 1], .7))), 'service/model.joblib')
sub = pd.DataFrame(dict(order_id=T.order_id, score=model.predict_proba(T[CAT+NUM])[:, 1].round(6)))
sub.to_csv('predictions.csv', index=False); print(sub.score.describe())
