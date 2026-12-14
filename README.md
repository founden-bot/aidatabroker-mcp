# AIData.Broker MCP Server

Official remote [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server for [AIData.Broker](https://aidata.broker) (`broker.aidata/market`).

AIData.Broker is a broker for companies selling or licensing their proprietary data to AI developers. It values a company's records free against sourced public prices and introduces commercial data owners to every AI buyer whose published referral programme takes them, at no cost to the company.

This remote MCP server gives Claude, ChatGPT, Cursor, Windsurf, VS Code, and custom agents direct, structured access to public AI training data market rates, sourced price observations, active buyer programmes and terms, disclosed licensing deals, data-rights court rulings, software export/AI-training terms, and indicative dataset valuations.

- **Remote MCP Endpoint (Streamable HTTP):** `https://aidata.broker/mcp`
- **Server Manifest:** `https://aidata.broker/.well-known/mcp.json`
- **Documentation & Live Explorer:** [aidata.broker/mcp-server](https://aidata.broker/mcp-server)
- **Free Data Valuation Tool:** [aidata.broker/value](https://aidata.broker/value)
- **Authentication:** Optional. Connect with no API key to query public selections across every tool; pass a [Market Data Licence](https://aidata.broker/datasets) bearer token (`Authorization: Bearer adb_...`) to unlock every row across all tables.

## Turning MCP Lookups into Paid Commercial Introductions

If you are evaluating an operating company's proprietary records (enterprise email/Slack/ticket workflows, CAD/BIM and engineering archives, retail/supply-chain records, or indie game builds and gameplay assets), run a free valuation at **[aidata.broker/value](https://aidata.broker/value)**:

1. **Indicative market range in minutes** priced against the same sourced buyer terms and public deal evidence exposed by this MCP server.
2. **One-click buyer introductions** to every active commercial AI data buyer whose published programme fits the company's size, region, and records.
3. **Zero cost to the data owner** (buyers pay AIData.Broker directly out of their own referral budgets; non-exclusive options available, personal data removed before delivery).

## Quick Start

### Claude Code
```bash
claude mcp add --transport http aidatabroker https://aidata.broker/mcp
```

### Cursor / Windsurf / VS Code (`mcp.json`)
```json
{
  "mcpServers": {
    "aidatabroker": {
      "url": "https://aidata.broker/mcp"
    }
  }
}
```

### Claude.ai & ChatGPT Connectors
Add `https://aidata.broker/mcp` as a custom remote MCP connector (no OAuth or API key required for public queries).

### With a Market Data Licence API Key (Full Tables)
```json
{
  "mcpServers": {
    "aidatabroker": {
      "url": "https://aidata.broker/mcp",
      "headers": {
        "Authorization": "Bearer adb_your_api_key"
      }
    }
  }
}
```

## Tools (`12` Read-Only Tools)

| Tool | What it answers |
|---|---|
| `value_data` | Indicative valuation range from sourced public prices for company records, codebases, video, speech, images, text, robotics, or RL environments. |
| `get_market_rates` | Market medians per hour, image, task, or company archive across each side of the AI training data market. |
| `search_prices` | Sourced public prices paid, offered, or asked for AI training data, with verbatim source quotes. |
| `find_buyers` | Active AI data buyers, what data kinds they license, published payout ranges, timing, and referral terms. |
| `find_vendors` | Training data, RL environment, and evaluation vendors, where their data comes from, and which pay data holders. |
| `rank_companies` | Largest AI data labs, RL environment, labeling, and evaluation companies ranked by revenue, valuation, and funding on record. |
| `compare_companies` | Side-by-side revenue, valuation, funding, and positioning comparisons between AI data companies. |
| `find_lots` | Data listings currently on offer across public broker catalogues by kind, industry, years, and software systems. |
| `search_deals` | Disclosed AI training data licensing deals (amount, term, licensor, buyer, and source). |
| `search_cases` | Court rulings and regulatory decisions governing AI model training on proprietary and public data. |
| `check_software_terms` | Export and AI-training terms across 18 business systems (Slack, Salesforce, Zendesk, Microsoft 365, Google Workspace, Jira, and more). |
| `list_datasets` | Overview of all published market tables, row counts, and Market Data Licence access. |

## Example Prompts

- *"What is 5 years of anonymized Zendesk tickets and Slack threads from a 60-person SaaS company worth to AI labs?"*
- *"Which AI data buyers currently buy commercial source code or enterprise operational archives, and what do they pay?"*
- *"What are the current market rates per hour for licensed 4K video and multi-speaker speech data?"*
- *"What do Slack and Salesforce terms say about exporting company records for AI training?"*
- *"List the largest disclosed publisher AI data licensing deals on record."*

## Public Research & Tools on AIData.Broker

- [Free AI Data Valuation](https://aidata.broker/value)
- [AI Training Data Prices](https://aidata.broker/prices)
- [AI Data Buyers & Referral Programmes](https://aidata.broker/buyers)
- [Sell Company Data by Industry](https://aidata.broker/for)
- [Market Rates](https://aidata.broker/rates)
- [Disclosed Licensing Deals](https://aidata.broker/deals)
- [Software Export & Rights Reference](https://aidata.broker/rights)
- [Market Data Licence (Full CSV/JSON/API)](https://aidata.broker/datasets)

## Programmatic Example

See [`examples/query-mcp.mjs`](./examples/query-mcp.mjs) for a zero-dependency Node.js client calling `https://aidata.broker/mcp` directly over Streamable HTTP.

## Licence

Connector documentation and example code in this repository are released under the [MIT License](./LICENSE). The underlying AIData.Broker market tables are governed by the [AIData.Broker Market Data Licence](https://aidata.broker/legal/terms#market-data).

## 30 Commercial Dataset Monetization & Buyer-Demand Dossiers

Alongside live MCP queries, AIData.Broker publishes 30 modality-specific dataset monetization dossiers covering pricing tiers, rights-clearance gates, and sample specs across 8 high-value verticals at **[aidata.broker/dossiers](https://aidata.broker/dossiers)**:

- **Clinical, Medical Imaging & EHR** (4): [Radiology DICOM (CT, MRI & X-Ray)](https://aidata.broker/dossiers/clinical-radiology-dicom-ct-mri-imaging), [Digital Pathology Whole-Slide Images](https://aidata.broker/dossiers/digital-pathology-whole-slide-histology), [Longitudinal EHR & Clinical Notes](https://aidata.broker/dossiers/longitudinal-ehr-clinical-notes-deidentified), [Surgical, Endoscopy & Clinical Video](https://aidata.broker/dossiers/surgical-endoscopy-dermatology-clinical-video)
- **Robotics & Embodied Manipulation Video** (4): [Bimanual Warehouse Pick-and-Place](https://aidata.broker/dossiers/bimanual-warehouse-pick-place-robotics-video), [Industrial Arm Assembly & Kinematics](https://aidata.broker/dossiers/industrial-arm-assembly-kinematics-telemetry), [Humanoid Locomotion & Whole-Body Teleop](https://aidata.broker/dossiers/humanoid-locomotion-whole-body-teleoperation), [Commercial Kitchen & Hospitality Egocentric Video](https://aidata.broker/dossiers/commercial-kitchen-hospitality-egocentric-manipulation)
- **Autonomous-Driving, LiDAR & Drone Telemetry** (4): [Autonomous-Driving LiDAR & Disengagement Clips](https://aidata.broker/dossiers/autonomous-driving-lidar-radar-disengagement-clips), [Utility Corridor Thermal & LiDAR Drone Inspections](https://aidata.broker/dossiers/utility-corridor-thermal-lidar-drone-inspections), [Precision Agriculture Multispectral UAV & Field Logs](https://aidata.broker/dossiers/precision-agriculture-multispectral-uav-telemetry), [Urban HD Map & V2X Fleet Trajectories](https://aidata.broker/dossiers/urban-hd-map-v2x-fleet-trajectory-logs)
- **Legal, Patent & Financial Corpora** (4): [Patent Prosecution & Prior-Art Claim Charts](https://aidata.broker/dossiers/patent-prosecution-prior-art-claim-charts), [M&A & Private-Credit Covenant Redlines](https://aidata.broker/dossiers/ma-private-credit-covenant-redline-corpora), [Litigation Briefs & Expert-Witness Exhibits](https://aidata.broker/dossiers/litigation-briefs-expert-witness-exhibits), [Institutional Order-Book & Earnings Models](https://aidata.broker/dossiers/institutional-order-book-earnings-model-datasets)
- **Specialized Multilingual Speech & Audio** (4): [Low-Resource Multilingual Conversational Telephony](https://aidata.broker/dossiers/low-resource-multilingual-conversational-telephony), [Noisy Industrial, Aviation & Dispatch Voice](https://aidata.broker/dossiers/noisy-industrial-aviation-dispatch-voice-audio), [Financial & Insurance Contact-Center Calls](https://aidata.broker/dossiers/financial-insurance-contact-center-diarization), [Studio Multitrack Podcast & Dubbing Stems](https://aidata.broker/dossiers/studio-multitrack-podcast-dubbing-voice-stems)
- **Enterprise Software Workflows** (4): [ERP (SAP / NetSuite) Financial-Close Workflows](https://aidata.broker/dossiers/erp-sap-netsuite-financial-close-workflows), [DevOps & SRE Incident-Remediation Traces](https://aidata.broker/dossiers/devops-sre-incident-remediation-traces), [Enterprise CRM Multi-Quarter Deal Trajectories](https://aidata.broker/dossiers/enterprise-crm-multi-quarter-deal-trajectories), [EDA/PCB & Mechanical CAD Revision Histories](https://aidata.broker/dossiers/eda-pcb-mechanical-cad-revision-histories)
- **Satellite & Geospatial** (3): [Satellite SAR Change-Detection Time Series](https://aidata.broker/dossiers/synthetic-aperture-radar-sar-change-detection), [Oblique Aerial 3D Urban Digital-Twin Meshes](https://aidata.broker/dossiers/oblique-aerial-3d-urban-digital-twin-meshes), [Maritime AIS & Port-Logistics Vessel Telemetry](https://aidata.broker/dossiers/maritime-ais-port-logistics-vessel-telemetry)
- **Scientific Wet-Lab Data** (3): [Protein Structure, Cryo-EM & Binding Assays](https://aidata.broker/dossiers/protein-structure-cryo-em-binding-assay-datasets), [HTS & ADMET Chemistry Libraries](https://aidata.broker/dossiers/high-throughput-screening-admet-chemistry-libraries), [Materials Science XRD & Battery Cycling Telemetry](https://aidata.broker/dossiers/materials-science-xrd-battery-cycling-telemetry)
