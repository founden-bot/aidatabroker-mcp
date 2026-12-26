# Anonymized Commercial Dataset Data-Card Schemas (Q1 2027)

Standard, zero-PII JSON Schema specifications used by commercial dataset owners to prepare a clean pre-NDA inventory before pricing or licensing proprietary company data to AI developers.

No customer names, raw records, credentials, or confidential deal terms belong in a pre-NDA data card.

## Schemas

| File | Target Dataset | Local Zero-Upload Checker |
|---|---|---|
| [`vertical-saas-support-datacard.schema.json`](./vertical-saas-support-datacard.schema.json) | Zendesk, Intercom, Freshdesk, Help Scout, Jira & CRM ticket archives | [aidata.broker/tools/support-archive-check](https://aidata.broker/tools/support-archive-check) (`gem install aidatabroker` -> `aidatabroker support <folder>`) |
| [`b2b-telemetry-datacard.schema.json`](./b2b-telemetry-datacard.schema.json) | B2B SaaS workflow telemetry, action traces, industrial sensor & tabular operational datasets | [aidata.broker/tools/agent-session-check](https://aidata.broker/tools/agent-session-check) / [aidata.broker/records](https://aidata.broker/records) |
| [`domain-corpus-datacard.schema.json`](./domain-corpus-datacard.schema.json) | Private source code, CAD/BIM/PCB project bundles, non-patient R&D, finance/ops records & speech | [aidata.broker/tools](https://aidata.broker/tools) |

## Owner Workflow (Zero Upload Before NDA)

1. **Audit locally on your own machine** (zero network calls):
   - Ruby CLI: `gem install aidatabroker && aidatabroker support ./export-folder`
   - Standalone Python checker: `curl -sO https://aidata.broker/check/support-archive.py && python3 support-archive.py ./export-folder`
   - Browser-local de-identification with consistent speaker stand-ins: [aidata.broker/tools/de-identify](https://aidata.broker/tools/de-identify)
2. **Check public market comps and value your dataset free** (2 minutes, no upload):
   - Market records & estimator: [aidata.broker/records](https://aidata.broker/records)
   - Full valuation & free buyer introductions: [aidata.broker/value](https://aidata.broker/value)
3. **Outside our referral partners' programmes?**
   - Get the self-serve **$49 Buyer List** (matching buyers, direct contacts, published pricing and submission paths): [aidata.broker/buyer-list](https://aidata.broker/buyer-list)

Contact: `hello@aidata.broker`
