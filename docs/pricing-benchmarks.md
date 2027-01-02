# 2027 AI Training Data Pricing & Valuation Benchmarks

AIData.Broker tracks **1,879 sourced AI training data price observations**, **149 disclosed licensing deals**, SEC purchase-price allocation data valuations, and **700+ company dataset valuations** with primary source URLs and verbatim quotes.

## Live Keyless Market Rate Summary

Fetch aggregate market rates directly as JSON with zero API key:

```bash
curl -s https://aidata.broker/rates/summary.json | head -c 1000
```

Or via the Python CLI (`pip install aidata-broker`):

```bash
aidata-broker rates --kind company-records
aidata-broker rates --kind video
aidata-broker buyers --kind source-code
```

## Public Pages & Comparables

- **Published rates by data type:** [aidata.broker/rates](https://aidata.broker/rates)
- **Disclosed licensing deals:** [aidata.broker/deals](https://aidata.broker/deals)
- **Expert & litigation licensing comparables (with valuation date cutoff):** [aidata.broker/comparables](https://aidata.broker/comparables)
- **SEC acquired-data purchase price allocations:** [aidata.broker/comparables/acquisitions](https://aidata.broker/comparables/acquisitions)
- **Company valuation findings & size bands:** [aidata.broker/valuation-findings](https://aidata.broker/valuation-findings)

## Licensing All 20 Tables Self-Serve

Every full table (row-level observations, verbatim source quotes, archive links, and incremental `?since=YYYY-MM-DD` API sync) is licensed under one organisation **Market Data Licence** ($490/month or $4,900/year, instant Stripe Checkout or AWS Marketplace):

- Verify exact CSV/JSON schemas and download free samples first: [aidata.broker/datasets/verify](https://aidata.broker/datasets/verify)
- Subscribe instantly: [aidata.broker/datasets](https://aidata.broker/datasets)
