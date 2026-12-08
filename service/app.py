"""Kestrel returns-risk service. `python service/app.py` -> http://localhost:8000  (no API keys, no network)."""
import os, sys, joblib, numpy as np, pandas as pd
from flask import Flask, request, jsonify, send_from_directory
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
from features import build, CAT, NUM
M = joblib.load(os.path.join(HERE, 'model.joblib')); PIPE = M['model']
PRODUCTS = pd.read_csv(os.path.join(HERE, '..', 'reference', 'products.csv'))
R, CALL, PREV = 1150, 45, .35
REQ = ['sku', 'sales_channel', 'payment_mode', 'discount_pct', 'qty', 'order_value_inr', 'promised_delivery_days',
       'customer_prior_orders', 'customer_prior_returns']
DEF = dict(delivery_pincode=100000, is_gift='N', shield_member='N', order_placed_at='2026-07-01 12:00')
LABEL = dict(payment_mode='Payment mode', sales_channel='Sales channel', is_gift='Gift order', family='Product type',
             shield_member='Shield member', discount_pct='Discount %', qty='Quantity', value_per_unit='Price per unit',
             value_ratio='Price vs list price', promised_delivery_days='Promised delivery days', pin_default='No delivery address',
             customer_prior_orders='Customer past orders', customer_prior_returns='Customer past returns',
             prior_return_rate='Customer past return rate', list_price_inr='List price', warranty_months='Warranty',
             product_age_days='Product age', is_cod='Cash on delivery')
app = Flask(__name__, static_folder=os.path.join(HERE, 'static'))

def reasons(X, top=4):
    ct, lr = PIPE.steps[0][1], PIPE.steps[1][1]
    Z = ct.transform(X); Z = Z.toarray() if hasattr(Z, 'toarray') else Z
    contrib = np.asarray(Z)[0] * lr.coef_[0]
    names = ct.get_feature_names_out(); out = {}
    for n, c in zip(names, contrib):
        base = n.split('__', 1)[1]; col = next((k for k in CAT if base.startswith(k + '_')), base)
        out[col] = out.get(col, 0) + c
    items = sorted(out.items(), key=lambda kv: -abs(kv[1]))[:top]
    def val(k):
        v = X.iloc[0][k]; return f'{v:.2f}' if isinstance(v, float) else str(v)
    return [dict(factor=LABEL.get(k, k), value=val(k), effect='raises risk' if c > 0 else 'lowers risk', weight=round(float(c), 2))
            for k, c in items if abs(c) > 0.05]

@app.post('/predict')
def predict():
    rec = request.get_json(silent=True)
    if not isinstance(rec, dict): return jsonify(error='Send one order as a JSON object.'), 400
    miss = [k for k in REQ if k not in rec or rec[k] in (None, '')]
    if miss: return jsonify(error='Missing fields: ' + ', '.join(miss)), 400
    if rec['sku'] not in set(PRODUCTS.sku): return jsonify(error=f"Unknown sku {rec['sku']}"), 400
    try:
        df = pd.DataFrame([{**DEF, **rec, 'customer_id': 'x'}])
        for c in ['discount_pct', 'qty', 'order_value_inr', 'promised_delivery_days', 'customer_prior_orders', 'customer_prior_returns']:
            df[c] = pd.to_numeric(df[c])
        X = build(df, PRODUCTS)
        p = float(PIPE.predict_proba(X[CAT + NUM])[:, 1][0])
    except Exception as e:
        return jsonify(error=f'Could not score this record: {e}'), 400
    call_gain = PREV * R * p - CALL
    action = 'CALL_BEFORE_DISPATCH' if p >= M['p_top30'] else 'DISPATCH'
    return jsonify(return_probability=round(p, 4), risk_band='high' if p >= .3 else 'elevated' if p >= M['p_top30'] else 'normal',
        recommended_action=action, expected_gain_of_call_inr=round(call_gain),
        reasons=reasons(X[CAT + NUM]),
        note='Probability, not a verdict: even at the highest band about half of flagged orders are NOT returned. '
             'Shield members are shown a higher risk but should be called, not held.' if rec.get('shield_member') == 'Y' else
             'Probability, not a verdict. Recommended action is a confirmation call, not a hold.')

@app.get('/products')
def products(): return jsonify(PRODUCTS[['sku', 'model_name']].to_dict('records'))
@app.get('/')
def index(): return send_from_directory(app.static_folder, 'index.html')
if __name__ == '__main__': app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8000)))
