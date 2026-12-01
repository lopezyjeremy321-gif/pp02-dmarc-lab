# DMARC Lab

Takes a domain from `p=none` to `p=reject` without losing legitimate email.

- Reads DMARC aggregate (RUA) reports in `.xml`, `.gz` or `.zip`, with a hardened parser (defusedxml, no DTDs, 20 MB limit).
- Builds a sender inventory (aligned / needs fixing / spoofing) by provider.
- Generates a six-stage plan with the exact DNS TXT record for each stage, the rule to advance and a rollback plan.

The published page is a **demo with fictional data** (`ortega-lane.test`, RFC 5737 IPs).

```
python scripts/seed_demo.py
python scripts/build_site.py
python -m unittest discover -s tests -t .
```

Author: Jeremy López · Jeiperd Solutions. Español: [README.es.md](README.es.md).
