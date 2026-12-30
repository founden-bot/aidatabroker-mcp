# Q1 2027 Upfront-Verified Commercial AI Training Data Supply

AI labs and enterprise model teams can inspect and subscribe to AIData.Broker's anonymized commercial private-dataset supply tracks directly via standard machine-readable endpoints or the remote MCP server.

## Upfront verification standard

Before any private-dataset lot reaches a buyer as a blind profile, AIData.Broker verifies:

1. **Corporate registry and signatory check**: confirming active incorporation and named officers against public registries.
2. **Operating footprint and history check**: verifying the live domain, product footprint, operating history, and team size.
3. **Ownership, terms, and rights clearance**: reviewing commercial AI training rights, contributor IP, and excluding regulated minor or unauthorized third-party data.
4. **Provenance and anti-inflation screen**: filtering out parked domains, synthetic dumps, public-repo reuploads, and unverified volume claims.
5. **Jurisdiction and commercial scope gate**: excluding clinical/patient medical records and barred jurisdictions.

## Machine-readable endpoints (no authentication required for anonymized supply metadata)

- **Verified supply catalog page**: https://aidata.broker/acquire/verified
- **MLCommons Croissant 1.0 JSON-LD**: https://aidata.broker/acquire/croissant.json
- **Atom 1.0 subscribable supply feed**: https://aidata.broker/acquire/feed.xml
- **Structured supply catalog JSON**: https://aidata.broker/acquire/catalog.json
- **RFC 9727 API catalog**: https://aidata.broker/.well-known/api-catalog
- **Remote MCP server**: https://aidata.broker/mcp (`browse_pipeline_supply`)

## Quick CLI check

```bash
python3 tools/buyer-supply-watch.py
python3 tools/buyer-supply-watch.py --vertical cad-engineering
python3 tools/buyer-supply-watch.py --croissant > aidatabroker-supply-croissant.json
```

## Buyer terms

Posting a sourcing brief at https://aidata.broker/acquire#request and reviewing anonymous blind profiles and written datasheets is free to buyers. Every commercial licence is negotiated directly with the data holder under mutual NDA.
