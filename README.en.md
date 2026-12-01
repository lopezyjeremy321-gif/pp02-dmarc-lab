# DMARC Lab (PP02) · from p=none to p=reject without losing real email

Reads DMARC aggregate (RUA) reports, builds the sender inventory and generates a six-stage plan with the exact DNS TXT record for each stage, the rule to advance and a rollback plan.

Live demo (fictional data): https://pp02-dmarc-lab.vercel.app

- Hardened parser: defusedxml (no DTDs or external entities), 20 MB limit, zip with a single XML.
- Sender inventory by provider: aligned, needs fixing, spoofing.
- Stages: observe → fix → quarantine 25% → 100% → reject 25% → 100%.

Measured: 20/20 unit tests; Lighthouse mobile 100 performance, 100 accessibility, 100 SEO.

```
pip install defusedxml
python scripts/seed_demo.py
python scripts/build_site.py
python -m unittest discover -s tests -t .
```

Author: Jeremy López · Jeiperd Solutions · Español: [README.md](README.md) · MIT License
