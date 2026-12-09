# Does a dispatch-time score help?

## Evaluation design

The label is any recorded return. We collapsed 11,155 export rows to 10,504 distinct orders, preferring the CRM record over the partner re-import. No duplicate had a conflicting outcome. We trained a regularized logistic regression on checkout fields, used one-hot encoding for categories and fitted a separate model for missing membership. The fitted coefficients are portable JSON. Prior order and return counts are the supplied pre-order counts. Membership is assumed to reflect checkout status; the pack lacks membership history to verify that assumption.

Each test period follows its training period. We left a 30-day gap for returns to mature (policy gives Shield a 30-day window). Other label delays are unknown. The final fit used 9,805 orders before 1 June 2026 to score 2,096 unique July–September orders. No hidden labels were available for model selection.

| Chronological holdout | Training orders | Orders / returns | Average precision | No-skill AP | ROC AUC | Brier / constant-rate baseline¹ |
|---|---:|---:|---:|---:|---:|---:|
| Jan–Mar 2026 | 5,594 | 2,126 / 247 | .391 | .116 | .774 | .087 / .103 |
| Apr–Jun 2026 | 7,670 | 2,126 / 245 | .418 | .115 | .788 | .084 / .102 |

¹Constant prediction equals the evaluation-period prevalence, an optimistic constant comparator. Lower Brier is better. Average precision measures how well returns concentrate near the top of the ranking. Expect **about .40 average precision** on hidden outcomes, based on both forward periods. Their .391–.418 spread describes observed variation, not a confidence interval.

## What was discarded

- Predicting a return whenever a reverse pickup had been booked achieved **98.5% accuracy** in Apr–Jun. Operations writes that field only after approval. All 2,096 dispatch-snapshot pickup timestamps are blank. The service-event distribution also changes from completed visits/pickups to NONE or INSTALL_BOOKED. Both columns are excluded.
- Across 700 October 2025 orders the recorded payment amount is approximately 100 times list price × quantity × (1 − discount). Raw order value is excluded. Family and checkout discount are usable without guessing currency units.
- The default pincode 000000 means missing address on walk-ins. All pincodes, identifiers, notes, source and timestamps are excluded from the model. Notes can contain gate codes or other private text. Customer ID and SKU are used only for lookups.
- Always predicting “kept” achieves 88.5% accuracy in the latest quarter while finding zero returns. The requested 95% would say little about the cost of making a dispatch decision.

## From a score to a decision

A completed call breaks even at a return probability of 45 / (1,150 × .35) = **11.18%**. Rank all orders, call only above break-even for verified non-Shield orders with a known product. Shield carries free returns and high lifetime value. Its 433 returns out of 2,327 orders are a higher rate (18.6%) than the 767 out of 8,177 standard orders (9.4%). Shield accounts for 36.1% of all recorded returns. Hold all shipments to their normal dispatch schedule.

| Outcome at the call rule | Jan–Mar | Apr–Jun |
|---|---:|---:|
| Calls proposed | 443 | 376 |
| Returned among proposed calls | 100 | 82 |
| Kept among proposed calls | 343 | 294 |
| Returns outside call list | 147 | 163 |
| Simulated net at pilot effect | ₹20,315 | ₹16,085 |

Latest-quarter precision for the action is 82/376 = 21.8%. It reaches 82/245 = 33.5% of all returns, or 82/147 = 55.8% of eligible standard-member returns. Of 163 missed returns, 98 are Shield orders deliberately excluded from calls. Misclassifications if the call flag were used as a return label total (294 + 163)/2,126 = 21.5%. A false alarm costs a call; it must never stop dispatch.

The 376 proposed calls cost ₹16,920. At the reported pilot effect, 82 × .35 × ₹1,150 = ₹33,005 gross avoided cost. Net is ₹16,085, or ₹5,296 per 700 orders at this mix. The effect would need to exceed **17.9%** to cover calls in this cohort. At 15% prevention the quarter loses ₹2,775. With no effect it loses ₹16,920. These figures assume all selected calls complete, the pilot effect transfers and no extra service or churn costs arise.

A hold exceeding 24 hours has about 12% cancellation risk. Holding 376 orders that long implies about 45 cancellations. Lost contribution per cancellation and the benefit of holding are unmeasured. Gross order value cannot establish lost margin. Keep holds disabled. Randomize eligible orders between a same-day call and routine dispatch to measure incremental results and safety.

