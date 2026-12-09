"""Rebuild the portable model, predictions and temporal backtest from the private pack."""
import csv
import json
from datetime import date, timedelta
from sklearn.feature_extraction import DictVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from risk import ROOT, BREAK_EVEN, CALL_COST, CALL_EFFECT, RETURN_COST, features, vector, score, lookup_members

def read(name):
    with (ROOT/"data"/name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def fit(rows, catalog, members, membership):
    records = []
    for r in rows:
        v = features(r,catalog,members)
        if not membership:
            del v["shield_member"]
        records.append(vector(v))
    encoder = DictVectorizer(sparse=False)
    X = encoder.fit_transform(records)
    estimator = LogisticRegression(max_iter=1000, solver="lbfgs").fit(X,[int(r["returned"]) for r in rows])
    names = encoder.get_feature_names_out()
    return {"bias":float(estimator.intercept_[0]), "coef":dict(zip(names,estimator.coef_[0])),
            "mean":dict(zip(names,X.mean(axis=0)))}

def build(rows,catalog,members):
    return {"catalog":catalog,"primary":fit(rows,catalog,members,True),
            "fallback":fit(rows,catalog,members,False)}

def assess(rows,model,members):
    labels = [int(r["returned"]) for r in rows]
    results = [score(r,model,members) for r in rows]
    probs = [o["score"] for o in results]
    called = [i for i,o in enumerate(results) if o["action"].startswith("Offer")]
    hits = sum(labels[i] for i in called)
    returns = sum(labels)
    def group(flag):
        ids = [i for i,r in enumerate(rows) if members[r["customer_id"]] == flag]
        return [len(ids),sum(labels[i] for i in ids)]
    return dict(n=len(rows),returns=returns,ap=average_precision_score(labels,probs),
                auc=roc_auc_score(labels,probs),brier=brier_score_loss(labels,probs),
                base_brier=brier_score_loss(labels,[returns/len(rows)]*len(rows)),
                calls=len(called),hits=hits,shield=group("Y"),standard=group("N"),
                expected_net=hits*CALL_EFFECT*RETURN_COST-len(called)*CALL_COST,
                leaky_accuracy=sum((bool(r["pickup_scheduled_at"]) == bool(y)) for r,y in zip(rows,labels))/len(rows))

def main():
    raw = read("train.csv")
    unique = {}
    for r in sorted(raw,key=lambda r:r["source"] != "crm"):
        existing = unique.setdefault(r["order_id"],r)
        if existing["returned"] != r["returned"]:
            raise ValueError("Conflicting labels on duplicate order")
    rows = sorted(unique.values(),key=lambda r:r["order_placed_at"])
    catalog = {r["sku"]:r["family"] for r in read("products.csv")}
    members = lookup_members()
    reports = {}
    for start,end in [("2026-01-01","2026-04-01"),("2026-04-01","2026-07-01")]:
        cutoff = str(date.fromisoformat(start)-timedelta(days=30))
        training = [r for r in rows if r["order_placed_at"] < cutoff]
        valid = [r for r in rows if start <= r["order_placed_at"] < end]
        reports[start] = dict(training=len(training),cutoff=cutoff,**assess(valid,build(training,catalog,members),members))
    test = read("test_unlabelled.csv")
    cutoff = str(date.fromisoformat(min(r["order_placed_at"][:10] for r in test))-timedelta(days=30))
    mature = [r for r in rows if r["order_placed_at"] < cutoff]
    model = build(mature,catalog,members)
    (ROOT/"model.json").write_text(json.dumps(model,indent=2,sort_keys=True),encoding="utf-8")
    scores = {r["order_id"]:score(r,model,members)["score"] for r in test}
    sample = read("sample_submission.csv")
    ids = [r["order_id"] for r in sample]
    assert len(ids)==len(scores)==len(set(ids))==len(test) and set(ids)==set(scores)
    with (ROOT/"predictions.csv").open("w",encoding="utf-8",newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["order_id","score"])
        writer.writerows((i,format(scores[i],".10f")) for i in ids)
    print(json.dumps(dict(raw=len(raw),unique=len(rows),final_training=len(mature),predictions=len(ids),folds=reports),indent=2))

if __name__ == "__main__":
    main()

