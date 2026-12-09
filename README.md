# Kestrel Home · Dispatch desk

A pre-dispatch return score and a confirmation-call pilot for Kestrel Home Appliances. The service runs locally, uses a bundled logistic model and reads no external API keys.

## Run the desk

Install Python 3.11 or later. From the repository directory run:

```sh
python server.py
```

Open http://127.0.0.1:8000. Select a synthetic example and choose **Score order**. The page sends exactly one JSON record to `POST /predict`. The server uses only Python’s standard library. The public-facing demo inputs contain no customer notes or addresses.

## Score an order from code

```python
import json
from urllib.request import Request, urlopen

record = dict(sku="KH-RV-01", sales_channel="web", payment_mode="cod",
              discount_pct=22, promised_delivery_days=8, is_gift="N",
              customer_prior_orders=3, customer_prior_returns=1, shield_member="N")
req = Request("http://127.0.0.1:8000/predict", data=json.dumps(record).encode(),
              headers={"Content-Type": "application/json"})
print(json.load(urlopen(req)))
```

The response includes a probability, a dispatch action, three model-based reasons and expected net rupees per completed call. Each reason describes an association relative to the training average. The action always preserves dispatch. A new SKU or unknown membership defaults to normal dispatch. If checked-out customer records lack an explicit `shield_member`, the private service resolves `customer_id` from `data/customers.csv` at startup. Without that lookup a separately trained model omits membership. Supply point-in-time Shield status when available. Invalid inputs return HTTP 400.

## Reproduce the evaluation and CSV

For training use Python 3.11+ in a virtual environment. Put the eight original pack files in the ignored `data/` directory with their original unprefixed names. Run:

```sh
python -m pip install -r requirements-train.txt
python train.py
```

Training prints the chronological evaluation, rewrites `model.json` and writes `predictions.csv` in the supplied sample order. Restart the service to reload. The prebuilt model needs no training dependencies. For batch/service parity on raw pack rows, restart with the matching customer lookup in place.

## Review the deliverables

- [Evaluation](evidence.md) with the chronological split, baselines, mistakes and cost sensitivity.
- [Memo for Ritu](memo.pdf) with the decision and first-week experiment.
- [Submission answers](submission-form.md) and [walkthrough](walkthrough.mp4).
- [Aggregate backtest](backtest.json) and reproducible scoring code. Evaluators can regenerate the order scores using the original pack.

## Handling and handoff

Operations policy v4.1 §10 restricts publication of customer and operational data. Keep the original pack and the order-level predictions inside the engagement. The assignment asks for predictions in the repository root, so use the private local submission copy for those scores. A public code-only export must exclude the predictions from every commit in its history. The local server is a loopback demonstration. Measure call completion, cancellations, margin and customer experience before automating decisions.

