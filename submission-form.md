# Task 1 · Kestrel Home returns risk

**What was built and what outcome does it move?** A local API and dispatch screen score orders before shipment. In the Apr–Jun backtest, 376 calls targeted 82 eventual returns. Applying Kestrel's pilot effect projects ₹16,085 net per quarter sample, about ₹5,296 per 700 orders. Dispatch stays on time.

**Expected hidden score.** About 0.40 average precision. Returns make up around one in nine recent orders, so average precision measures whether actionable returns rise to the top. Two non-overlapping forward quarters scored .391 and .418 with 30 days allowed for labels to mature.

**Evidence and errors.** The latest 2,126 unique orders included 245 returns. The call rule found 82 and missed 163, including 98 Shield returns intentionally outside the pilot. Of 376 calls, 294 targeted orders that were kept. Treating the call flag as a binary prediction gives 21.5% error.

**Change to the client's request.** At input review we found reverse-pickup booking alone appeared 98.5% accurate, but it happens after return approval. The dispatch snapshot has zero pickup timestamps. We switched the decision to a voluntary call above 11.18% estimated risk for standard members. Delays over 24 hours carry about 12% cancellation risk.

**Known limitations.** The 35% prevention effect comes from an earlier pilot with no raw experimental records. The current backtest measures targeting. It cannot prove savings. Reference membership is a snapshot, the model can drift, and cancellation margin is unknown. Many called customers would have kept their orders.

**Deliberately left out.** Automated holds, personal delivery notes, raw pincodes, post-sale events and October's mis-scaled order values. A local linear model supplies readable associations and avoids sending order data to a model vendor.

**Additional findings.** Shield represents 36% of historical returns despite its higher per-order return rate. The policy breaks even at 17.9% call effectiveness on the latest selected cohort. A membership-unknown fallback provides a score and preserves routine dispatch.

**AI use and recording.** OpenAI Codex (GPT-6) assisted with data inspection, implementation, evaluation, writing and the captioned recording. Logistic regression performs inference. No paid model API calls or generated-media purchases were used. Codex account/subscription cost is outside the project and unavailable to the implementation. We discarded post-outcome scoring and unnecessary third-party inference. [Watch the 46-second walkthrough on Google Drive](https://drive.google.com/file/d/1PGYjhpjyWbDhVgQk04ISQJpX0n6cc3O8/view).

**Monday handoff.** (1) Start the desk with `python server.py` and supply verified membership. (2) Preserve normal dispatch and randomize same-day calls among eligible standard orders. (3) Review mature return rates, call completion, actual net rupees and cancellations before expansion.

**Honest hours spent.** 18

**Repository.** [Public GitHub repository](https://github.com/shreyashkaushal42111-beep/kestrel-returns-risk). The [reviewer archive](predictions.csv.zip) contains the submitted predictions.csv at its root. Use the original test pack and the extraction instructions in the [README](README.md#retrieve-the-submitted-predictions).

**Inference cost.** ₹0 in metered API fees per score × 700 orders = ₹0 per month on the local implementation. Compute, electricity and operations still have costs; no hosting quote is assumed. The projected 124 completed calls cost roughly ₹5,580 per 700 orders, already included in the net estimate.

