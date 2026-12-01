"""Inventario de remitentes y plan por etapas hacia p=reject."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field

from .rua import Report

# Proveedor identificado por los dominios que firman (DKIM) o que pasan SPF.
PROVIDERS = {
    "google.com": "Google Workspace",
    "googlemail.com": "Google Workspace",
    "outlook.com": "Microsoft 365",
    "protection.outlook.com": "Microsoft 365",
    "zoho.com": "Zoho Mail",
    "zohomail.com": "Zoho Mail",
    "mcsv.net": "Mailchimp",
    "mailchimpapp.net": "Mailchimp",
    "sendgrid.net": "SendGrid",
    "amazonses.com": "Amazon SES",
    "hubspotemail.net": "HubSpot",
    "intuit.com": "QuickBooks",
    "stripe.com": "Stripe",
    "mailgun.org": "Mailgun",
}


def identify(domains: list[str]) -> str | None:
    for d in domains:
        for known, name in PROVIDERS.items():
            if d == known or d.endswith("." + known):
                return name
    return None


@dataclass
class Sender:
    key: str
    provider: str | None
    ips: set[str] = field(default_factory=set)
    volume: int = 0
    aligned: int = 0

    @property
    def aligned_ratio(self) -> float:
        return self.aligned / self.volume if self.volume else 0.0

    @property
    def status(self) -> str:
        if self.provider is None and self.aligned == 0:
            return "sospechoso"
        if self.aligned_ratio >= 0.98:
            return "alineado"
        return "mal configurado"


def build_inventory(reports: list[Report]) -> list[Sender]:
    senders: dict[str, Sender] = {}
    for rep in reports:
        for rec in rep.records:
            provider = identify(rec.dkim_domains + rec.spf_domains)
            key = provider or f"desconocido {rec.source_ip}"
            s = senders.setdefault(key, Sender(key=key, provider=provider))
            s.ips.add(rec.source_ip)
            s.volume += rec.count
            if rec.dmarc_pass:
                s.aligned += rec.count
    return sorted(senders.values(), key=lambda s: (-s.volume, s.key))


def summary(reports: list[Report], senders: list[Sender]) -> dict:
    total = sum(s.volume for s in senders)
    legit = [s for s in senders if s.status != "sospechoso"]
    legit_vol = sum(s.volume for s in legit)
    legit_aligned = sum(s.aligned for s in legit)
    by_status = defaultdict(int)
    for s in senders:
        by_status[s.status] += 1
    domain = reports[0].domain if reports else ""
    policy = reports[-1].policy if reports else "none"
    return {
        "domain": domain,
        "current_policy": policy,
        "reports": len(reports),
        "total_messages": total,
        "legit_messages": legit_vol,
        "legit_aligned_ratio": round(legit_aligned / legit_vol, 4) if legit_vol else 0.0,
        "suspicious_messages": total - legit_vol,
        "senders_by_status": dict(by_status),
    }


STAGES = [
    ("observar", "v=DMARC1; p=none; rua=mailto:{rua}; fo=1", "14 días de reportes para ver todos los remitentes."),
    ("corregir", "v=DMARC1; p=none; rua=mailto:{rua}; fo=1", "Configurar SPF/DKIM de cada remitente mal configurado."),
    ("cuarentena 25 %", "v=DMARC1; p=quarantine; pct=25; rua=mailto:{rua}", "Avanzar si ≥ 98 % del correo legítimo está alineado 14 días."),
    ("cuarentena 100 %", "v=DMARC1; p=quarantine; pct=100; rua=mailto:{rua}", "Avanzar si no hay quejas de correo perdido en 14 días."),
    ("rechazo 25 %", "v=DMARC1; p=reject; pct=25; rua=mailto:{rua}", "Avanzar si los rechazos son solo suplantación."),
    ("rechazo 100 %", "v=DMARC1; p=reject; rua=mailto:{rua}; adkim=s; aspf=s", "Meta final: el dominio no se puede suplantar."),
]


def build_plan(summary_data: dict, senders: list[Sender], rua: str) -> dict:
    fix = [s for s in senders if s.status == "mal configurado"]
    ready = summary_data["legit_aligned_ratio"] >= 0.98 and not fix
    current = {"none": 0, "quarantine": 2, "reject": 4}.get(summary_data["current_policy"], 0)
    if summary_data["current_policy"] == "none" and fix:
        current = 1
    elif summary_data["current_policy"] == "none" and ready:
        current = 2
    stages = [
        {"n": i, "name": name, "dns_txt": txt.format(rua=rua), "rule": rule, "state": "hecho" if i < current else ("ahora" if i == current else "pendiente")}
        for i, (name, txt, rule) in enumerate(STAGES)
    ]
    return {
        "ready_to_advance": ready,
        "fix_first": [{"sender": s.key, "aligned_ratio": round(s.aligned_ratio, 3)} for s in fix],
        "rollback": "Si aparece correo legítimo rechazado, volver a la etapa anterior (bajar pct o pasar a quarantine) y revisar el remitente.",
        "stages": stages,
    }
