"""Dispatch-only features shared by training, the batch export and the API."""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RETURN_COST = 1150
CALL_COST = 45
CALL_EFFECT = 0.35
BREAK_EVEN = CALL_COST / (RETURN_COST * CALL_EFFECT)
CATEGORIES = {
    "payment_mode": ["prepaid_upi", "prepaid_card", "cod", "emi"],
    "sales_channel": ["web", "marketplace", "partner_outlet", "app"],
    "is_gift": ["N", "Y"],
}
NUMBERS = {"discount_pct": (0, 100), "promised_delivery_days": (0, 365),
           "customer_prior_returns": (0, 100000), "customer_prior_orders": (0, 100000)}
LABELS = {"payment_mode": "Payment method", "sales_channel": "Order channel",
          "family": "Appliance family", "is_gift": "Gift order", "discount_pct": "Discount (%)",
          "promised_delivery_days": "Promised days", "customer_prior_returns": "Previous returns",
          "customer_prior_orders": "Previous orders", "shield_member": "Shield membership"}

def lookup_members():
    path = ROOT / "data/customers.csv"
    if not path.is_file():
        return {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        return {r["customer_id"]: r["shield_member"] for r in csv.DictReader(f)}

def features(row, catalog, members):
    if not isinstance(row, dict):
        raise ValueError("Send one order as a JSON object.")
    values = {}
    for key, options in CATEGORIES.items():
        if row.get(key) not in options:
            raise ValueError(f"{key} must be one of {', '.join(options)}.")
        values[key] = row[key]
    for key, (lo, hi) in NUMBERS.items():
        try:
            n = float(str(row.get(key)))
        except (ValueError, TypeError):
            raise ValueError(f"Supply a number for {key}.") from None
        if not math.isfinite(n) or not lo <= n <= hi or (key != "discount_pct" and not n.is_integer()):
            raise ValueError(f"Invalid {key}.")
        values[key] = n
    if values["customer_prior_returns"] > values["customer_prior_orders"]:
        raise ValueError("Previous returns exceed previous orders.")
    if not isinstance(row.get("sku"), str) or not row["sku"].strip():
        raise ValueError("Supply a product SKU.")
    values["family"] = catalog.get(row["sku"], "Unlisted")
    member = row.get("shield_member", members.get(str(row.get("customer_id")), "unknown"))
    if member not in ("Y", "N", "unknown"):
        raise ValueError("shield_member must be Y, N or unknown.")
    values["shield_member"] = member
    return values

def vector(values):
    return {(k if isinstance(v, float) else f"{k}={v}"): (v if isinstance(v, float) else 1.0)
            for k, v in values.items()}

def score(row, model, members):
    v = features(row, model["catalog"], members)
    fit = model["fallback"] if v["shield_member"] == "unknown" else model["primary"]
    x = vector(v)
    logit = fit["bias"] + sum(coef*x.get(k,0) for k,coef in fit["coef"].items())
    p = 1 / (1 + math.exp(-max(-700,min(700,logit))))
    impacts = {}
    for key, coef in fit["coef"].items():
        group = key.split("=")[0]
        impacts[group] = impacts.get(group, 0) + coef*(x.get(key,0)-fit["mean"][key])
    reasons = []
    for k in sorted(impacts, key=lambda g: abs(impacts[g]), reverse=True)[:3]:
        direction = "raises" if impacts[k] > 0 else "lowers"
        reasons.append(f"{LABELS[k]} ({v[k]}) {direction} the score relative to the training average.")
    if v["family"] == "Unlisted":
        reasons.append("Unlisted SKU. The model has no learned effect for this family.")
    eligible = v["shield_member"] == "N" and v["family"] != "Unlisted"
    action = "Offer confirmation call" if eligible and p > BREAK_EVEN else "Dispatch normally"
    if v["shield_member"] != "N":
        reasons.append("Shield and unverified memberships stay outside the call pilot.")
    return {"score": p, "action": action, "reasons": reasons,
            "estimated_call_net_inr": round(p*RETURN_COST*CALL_EFFECT-CALL_COST,2),
            "hold_dispatch": False}

def load_model():
    return json.loads((ROOT/"model.json").read_text(encoding="utf-8"))

