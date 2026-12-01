"""Genera reportes RUA sintéticos del caso demo "Bufete Ortega & Lane (demo)".
Dominio ficticio ortega-lane.test e IPs de rangos de documentación (RFC 5737). Nada real.
Uso: python scripts/seed_demo.py  -> data/rua/*.xml (+ un .gz y un .zip para probar el lector)"""
import gzip
import zipfile
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "data" / "rua"
DOMAIN = "ortega-lane.test"

# (ip, conteo, dkim_alineado, spf_alineado, dominio_dkim_que_pasa, dominio_spf_que_pasa)
SENDERS = [
    ("192.0.2.10", 1840, True, True, "ortega-lane.test google.com", "ortega-lane.test"),  # Google Workspace
    ("192.0.2.31", 620, False, False, "mcsv.net", "mcsv.net"),                                # Mailchimp mal configurado
    ("192.0.2.45", 410, False, False, "intuit.com", "intuit.com"),                            # QuickBooks mal configurado
    ("192.0.2.52", 380, True, False, "ortega-lane.test hubspotemail.net", "hubspotemail.net"),  # HubSpot ok por DKIM
    ("192.0.2.60", 140, True, False, "ortega-lane.test stripe.com", "stripe.com"),            # Stripe ok por DKIM
    ("192.0.2.77", 260, False, True, "sendgrid.net", "sendgrid.net"),                         # SendGrid: SPF alineado solo a veces
    ("192.0.2.88", 90, True, True, "ortega-lane.test amazonses.com", "ortega-lane.test"),     # Amazon SES
    ("203.0.113.66", 57, False, False, "", ""),                                               # suplantación
    ("198.51.100.23", 33, False, False, "", ""),                                              # suplantación
]

REPORTERS = [("google.com", "17331"), ("Outlook.com", "8812"), ("Yahoo", "5520")]


def record(ip, count, dkim_ok, spf_ok, dkim_domains, spf_domains):
    dkim_auth = "".join(f"<dkim><domain>{d}</domain><result>pass</result></dkim>" for d in dkim_domains.split())
    spf_auth = "".join(f"<spf><domain>{d}</domain><result>pass</result></spf>" for d in spf_domains.split()) or f"<spf><domain>{DOMAIN}</domain><result>fail</result></spf>"
    return (f"<record><row><source_ip>{ip}</source_ip><count>{count}</count><policy_evaluated>"
            f"<disposition>none</disposition><dkim>{'pass' if dkim_ok else 'fail'}</dkim><spf>{'pass' if spf_ok else 'fail'}</spf>"
            f"</policy_evaluated></row><identifiers><header_from>{DOMAIN}</header_from></identifiers>"
            f"<auth_results>{dkim_auth}{spf_auth}</auth_results></record>")


def report(org, rid, share, day):
    recs = "".join(record(ip, max(1, int(c * share)), d, s, dd, sd) for ip, c, d, s, dd, sd in SENDERS)
    begin = 1764547200 + day * 86400
    return (f'<?xml version="1.0" encoding="UTF-8"?><feedback><report_metadata><org_name>{org}</org_name>'
            f"<report_id>{rid}-{day}</report_id><date_range><begin>{begin}</begin><end>{begin + 86399}</end></date_range>"
            f"</report_metadata><policy_published><domain>{DOMAIN}</domain><p>none</p><pct>100</pct></policy_published>{recs}</feedback>")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.iterdir():
        old.unlink()
    shares = {"google.com": 0.55, "Outlook.com": 0.30, "Yahoo": 0.15}
    for day in range(7):
        for org, rid in REPORTERS:
            xml = report(org, rid, shares[org] / 7, day)
            name = f"{org.lower()}!{DOMAIN}!{day}.xml"
            if org == "Outlook.com" and day == 0:
                with gzip.open(OUT / (name + ".gz"), "wb") as fh:
                    fh.write(xml.encode())
            elif org == "Yahoo" and day == 0:
                with zipfile.ZipFile(OUT / name.replace(".xml", ".zip"), "w") as zf:
                    zf.writestr(name, xml)
            else:
                (OUT / name).write_text(xml, encoding="utf-8")
    print(f"ok: {len(list(OUT.iterdir()))} reportes en {OUT}")


if __name__ == "__main__":
    main()
