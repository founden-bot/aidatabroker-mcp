# Robotics, Multimodal & RL Environments Licensing Benchmarks (2027)

Verified commercial AI training data pricing, audited licence clearance, and self-serve procurement paths for robotics, Vision-Language-Action (VLA), multimodal video/audio, and RL post-training engineering teams.

Data as of `2027-01-02` (`1,879` published price observations across `1,267` primary sources, `785` audited dataset cards, `47` audited robotics datasets of which `33` are cleared for commercial training, `52` tracked commercial buyers).

## 2027 Verified Pricing Benchmarks

| Modality | Tier / Scope | 2027 Verified Benchmark | Canonical Surface |
| --- | --- | --- | --- |
| **Robotics** | Bulk recording | $0.79 to $3 / hour | [aidata.broker/licensable-datasets/robotics](https://aidata.broker/licensable-datasets/robotics) |
| **Robotics** | Spec-matched recording | $6 to $21 / hour | [aidata.broker/licensable-datasets/robotics](https://aidata.broker/licensable-datasets/robotics) |
| **Robotics** | Teleoperation (bimanual / task) | $31 to $62 / hour | [aidata.broker/licensable-datasets/robotics](https://aidata.broker/licensable-datasets/robotics) |
| **Video (Multimodal)** | Commercial licence median | $33 / hour ($95/hr creator; $32/hr commissioned) | [aidata.broker/prices](https://aidata.broker/prices) |
| **Audio / Speech** | Commercial licence median | $73 / hour ($2.81 to $21/hr call-centre IQR) | [aidata.broker/prices](https://aidata.broker/prices) |
| **Source Code** | Private repo offer median | $2,121 / repository ($158K / company) | [aidata.broker/prices](https://aidata.broker/prices) |
| **Company Records** | Enterprise offer median | $300K / company ($120K licence median) | [aidata.broker/comparables/acquisitions](https://aidata.broker/comparables/acquisitions) |

## Automated Commercial Licence Check (Keyless API)

Before ingesting a Hugging Face robotics or multimodal repository into a commercial training run, verify its licence clearance and California AB 2013 posture directly:

```python
import urllib.request, urllib.parse, json

url = "https://aidata.broker/api/datasets/verify?repo=" + urllib.parse.quote("lerobot/pusht")
audit = json.loads(urllib.request.urlopen(url, timeout=15).read().decode())
print(audit["verdictLabel"], audit["verdictHeadline"])
```

- Interactive Web Verifier: [https://aidata.broker/datasets/verify](https://aidata.broker/datasets/verify)
- RL Environments & Agent Trajectories: [https://aidata.broker/licensable-datasets/agents](https://aidata.broker/licensable-datasets/agents)
- 2027 RL Environments Market Map (91 builders): [https://aidata.broker/best/rl-environments-market-map](https://aidata.broker/best/rl-environments-market-map)

## Self-Serve Institutional Access & Buyer Briefs

1. **Market Data Licence ($490/month or $4,900/year per organisation):** All 20 primary-sourced tables (`1,879` price observations, `147` disclosed deals, `785` dataset licence audits, `52` buyer profiles) via CSV, JSON, and live API at [https://aidata.broker/datasets#licence](https://aidata.broker/datasets#licence).
2. **Post a Custom Buyer Sourcing Brief (Free for Buyers):** Specify modality, volume, teleop/video/RL spec, and licence scope at [https://aidata.broker/open-requests](https://aidata.broker/open-requests).
