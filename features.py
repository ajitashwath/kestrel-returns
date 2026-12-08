"""Shared feature code. Only fields known at dispatch are used."""
import numpy as np, pandas as pd

# Deliberately NOT used: last_service_event_type, pickup_scheduled_at (written AFTER a return is
# approved -> target leakage), source (import artefact), state/sku/hour/dow/note/tenure (no lift in backtests).
CAT = ['sales_channel', 'payment_mode', 'is_gift', 'family', 'shield_member']
NUM = ['discount_pct', 'qty', 'value_per_unit', 'value_ratio', 'promised_delivery_days', 'pin_default',
       'customer_prior_orders', 'customer_prior_returns', 'prior_return_rate', 'list_price_inr',
       'warranty_months', 'product_age_days', 'is_cod']

def build(df, products, customers=None):
    d = df.copy()
    if customers is not None:
        d = d.merge(customers[['customer_id', 'shield_member']], on='customer_id', how='left')
    d = d.merge(products, on='sku', how='left')
    d['shield_member'] = d['shield_member'].fillna('N')
    t = pd.to_datetime(d['order_placed_at'])
    d['t'] = t
    exp = d.list_price_inr * d.qty * (1 - d.discount_pct / 100)
    ratio = d.order_value_inr / exp
    # Oct-2025 payment-gateway bug: values stored x100 (paise). Detect by ratio to list price, fix.
    d['order_value_fixed'] = np.where(ratio > 50, d.order_value_inr / 100, d.order_value_inr)
    d['value_ratio'] = d.order_value_fixed / exp
    d['value_per_unit'] = d.order_value_fixed / d.qty
    d['pin_default'] = (d.delivery_pincode.astype(str).str.zfill(6) == '000000').astype(int)
    d['prior_return_rate'] = d.customer_prior_returns / d.customer_prior_orders.clip(lower=1)
    d['product_age_days'] = (t - pd.to_datetime(d.launch_date)).dt.days
    d['is_cod'] = (d.payment_mode == 'cod').astype(int)
    return d
