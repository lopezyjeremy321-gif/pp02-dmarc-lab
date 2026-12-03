"""Construye el sitio estático del caso demo (inglés en / y español en /es/).
Uso: python scripts/build_site.py   (antes: python scripts/seed_demo.py)"""
import json
import shutil
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from dmarc_lab.inventory import build_inventory, build_plan, summary  # noqa: E402
from dmarc_lab.rua import load_folder  # noqa: E402

SITE = ROOT / "site"
BASE_URL = "https://pp02-dmarc-lab.vercel.app"

T = {
    "en": {
        "lang": "en", "dir": "", "other": "/es/", "other_label": "Español",
        "title": "DMARC Lab: from p=none to p=reject without breaking email",
        "desc": "Case study with fictional data: how a 9-sender law firm domain goes from p=none to p=reject in stages, with a rollback plan.",
        "skip": "Skip to content", "demo": "Demo · fictional data", "theme": "Dark / light",
        "kicker": "Email security · case study",
        "h1": 'From <span class="strike">p=none</span> to p=reject without losing a single real email',
        "lede": "Most domains publish DMARC and stop at p=none, so anyone can still send email pretending to be them. This lab reads the aggregate reports, finds every legitimate sender, fixes them, and only then tightens the policy, stage by stage.",
        "h_track": "Six stages, each with a rule to move on",
        "h_stats": "What the reports show",
        "s_msgs": "messages analyzed", "s_ok": "of legitimate mail aligned", "s_spoof": "spoofed messages found", "s_fix": "senders to fix first",
        "h_inv": "Sender inventory", "c_sender": "Sender", "c_ips": "IPs", "c_vol": "Messages", "c_al": "Aligned", "c_st": "Status",
        "st": {"alineado": "aligned", "mal configurado": "needs fixing", "sospechoso": "spoofing"},
        "h_dns": "Exact DNS change for the current stage", "h_rb": "Rollback plan",
        "h_how": "How it works",
        "how": ["Reads DMARC aggregate (RUA) reports in XML, .gz or .zip, with a hardened parser (no external entities, size limits).",
                "Groups senders by who signs or passes SPF, and marks aligned, misconfigured or spoofing.",
                "Builds the staged plan with the exact TXT record for each stage and the condition to advance."],
        "cta": "Book a 15-minute call", "foot": "Demo with fictional data (domain ortega-lane.test, documentation IP ranges). Not a client project.",
    },
    "es": {
        "lang": "es", "dir": "../", "other": "/", "other_label": "English",
        "title": "Laboratorio DMARC: de p=none a p=reject sin romper el correo",
        "desc": "Caso de estudio con datos ficticios: cómo el dominio de un bufete con 9 remitentes pasa de p=none a p=reject por etapas, con plan de vuelta atrás.",
        "skip": "Saltar al contenido", "demo": "Demo · datos ficticios", "theme": "Oscuro / claro",
        "kicker": "Seguridad de correo · caso de estudio",
        "h1": 'De <span class="strike">p=none</span> a p=reject sin perder un solo correo real',
        "lede": "La mayoría de los dominios publica DMARC y se queda en p=none: cualquiera puede seguir enviando correo haciéndose pasar por ellos. Este laboratorio lee los reportes, encuentra a cada remitente legítimo, lo corrige y solo entonces endurece la política, etapa por etapa.",
        "h_track": "Seis etapas, cada una con su regla para avanzar",
        "h_stats": "Lo que muestran los reportes",
        "s_msgs": "mensajes analizados", "s_ok": "del correo legítimo alineado", "s_spoof": "mensajes de suplantación", "s_fix": "remitentes por corregir",
        "h_inv": "Inventario de remitentes", "c_sender": "Remitente", "c_ips": "IP", "c_vol": "Mensajes", "c_al": "Alineado", "c_st": "Estado",
        "st": {"alineado": "alineado", "mal configurado": "por corregir", "sospechoso": "suplantación"},
        "h_dns": "Cambio DNS exacto de la etapa actual", "h_rb": "Plan de vuelta atrás",
        "h_how": "Cómo funciona",
        "how": ["Lee reportes agregados DMARC (RUA) en XML, .gz o .zip con un lector endurecido (sin entidades externas, con límites de tamaño).",
                "Agrupa remitentes por quién firma o pasa SPF y marca alineado, por corregir o suplantación.",
                "Arma el plan por etapas con el registro TXT exacto de cada etapa y la condición para avanzar."],
        "cta": "Agenda una llamada de 15 minutos", "foot": "Demo con datos ficticios (dominio ortega-lane.test, rangos de IP de documentación). No es un proyecto de cliente.",
    },
}

STAGE_NAMES = {
    "en": ["Observe", "Fix senders", "Quarantine 25%", "Quarantine 100%", "Reject 25%", "Reject 100%"],
    "es": ["Observar", "Corregir", "Cuarentena 25 %", "Cuarentena 100 %", "Rechazo 25 %", "Rechazo 100 %"],
}
STAGE_RULES_EN = [
    "14 days of reports to see every sender.",
    "Set up SPF/DKIM for every misconfigured sender.",
    "Advance if ≥ 98% of legitimate mail stays aligned for 14 days.",
    "Advance if no lost-mail complaints in 14 days.",
    "Advance if rejections are only spoofing.",
    "Final goal: the domain cannot be spoofed.",
]
STAGE_STATE ={"en": {"hecho": "done", "ahora": "now", "pendiente": "next"}, "es": {"hecho": "hecho", "ahora": "ahora", "pendiente": "pendiente"}}


def page(lang, data):
    t = T[lang]
    s, senders, plan = data["summary"], data["senders"], data["plan"]
    pill = {"alineado": "good", "mal configurado": "warn", "sospechoso": "bad"}
    stages = "".join(
        f'<li class="stage {"done" if st["state"] == "hecho" else "now" if st["state"] == "ahora" else ""}">'
        f'<h3>{STAGE_NAMES[lang][st["n"]]}</h3><p>{escape(st["rule"] if lang == "es" else STAGE_RULES_EN[st["n"]])}</p>'
        f'<span class="pill {"good" if st["state"] == "hecho" else "bad" if st["state"] == "ahora" else "warn"}">{STAGE_STATE[lang][st["state"]]}</span></li>'
        for st in plan["stages"])
    rows = "".join(
        f'<tr><td>{escape(x["key"])}</td><td class="num">{escape(", ".join(sorted(x["ips"])))}</td>'
        f'<td class="num">{x["volume"]:,}</td><td class="num">{x["aligned_ratio"]:.0%}</td>'
        f'<td><span class="pill {pill[x["status"]]}">{t["st"][x["status"]]}</span></td></tr>'
        for x in senders)
    now = next(st for st in plan["stages"] if st["state"] == "ahora")
    how = "".join(f"<li>{escape(h)}</li>" for h in t["how"])
    url = BASE_URL + ("/es/" if lang == "es" else "/")
    alt = BASE_URL + ("/" if lang == "es" else "/es/")
    return f"""<!doctype html>
<html lang="{t['lang']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(t['title'])}</title><meta name="description" content="{escape(t['desc'])}">
<link rel="canonical" href="{url}"><link rel="alternate" hreflang="{'en' if lang == 'es' else 'es'}" href="{alt}">
<meta property="og:title" content="{escape(t['title'])}"><meta property="og:description" content="{escape(t['desc'])}"><meta property="og:type" content="article"><meta property="og:url" content="{url}">
<link rel="preload" href="{t['dir']}fonts/ChakraPetch-700.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{t['dir']}style.css"><script src="{t['dir']}theme.js" defer></script>
<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "TechArticle", "headline": t["title"], "description": t["desc"], "inLanguage": lang, "author": {"@type": "Person", "name": "Jeremy López"}, "url": url})}</script>
</head><body>
<a class="skip" href="#main">{t['skip']}</a>
<div class="wrap"><header class="top"><span class="brand">DMARC Lab</span><span class="demo-tag">{t['demo']}</span>
<nav><a href="{t['other']}" lang="{'en' if lang == 'es' else 'es'}">{t['other_label']}</a> <button class="theme-btn" type="button" id="theme">{t['theme']}</button></nav></header></div>
<main id="main" class="wrap">
<div class="hero"><p class="kicker">{t['kicker']}</p><h1>{t['h1']}</h1><p class="lede">{t['lede']}</p></div>
<section aria-labelledby="h-track"><h2 id="h-track">{t['h_track']}</h2><ol class="track">{stages}</ol></section>
<section aria-labelledby="h-stats"><h2 id="h-stats">{t['h_stats']}</h2><div class="stats">
<div class="stat"><div class="n">{s['total_messages']:,}</div><div class="l">{t['s_msgs']}</div></div>
<div class="stat"><div class="n">{s['legit_aligned_ratio']:.0%}</div><div class="l">{t['s_ok']}</div></div>
<div class="stat"><div class="n">{s['suspicious_messages']:,}</div><div class="l">{t['s_spoof']}</div></div>
<div class="stat"><div class="n">{len(plan['fix_first'])}</div><div class="l">{t['s_fix']}</div></div></div></section>
<section aria-labelledby="h-inv"><h2 id="h-inv">{t['h_inv']}</h2><div class="table-wrap" tabindex="0" role="region" aria-label="{t['h_inv']} · {'tabla' if lang == 'es' else 'table'}"><table>
<thead><tr><th scope="col">{t['c_sender']}</th><th scope="col">{t['c_ips']}</th><th scope="col">{t['c_vol']}</th><th scope="col">{t['c_al']}</th><th scope="col">{t['c_st']}</th></tr></thead>
<tbody>{rows}</tbody></table></div></section>
<section aria-labelledby="h-dns"><div class="cols"><div><h2 id="h-dns">{t['h_dns']}</h2><pre tabindex="0"><code>_dmarc.ortega-lane.test  TXT  "{escape(now['dns_txt'])}"</code></pre></div>
<div><h2>{t['h_rb']}</h2><p>{escape(plan['rollback']) if lang == 'es' else 'If any legitimate email gets rejected, step back one stage (lower pct or return to quarantine) and fix that sender.'}</p></div></div></section>
<section aria-labelledby="h-how"><h2 id="h-how">{t['h_how']}</h2><ol>{how}</ol><p><a class="cta" href="https://cal.com/viralclip-studio/15min">{t['cta']}</a></p></section>
</main><footer class="wrap"><p>{t['foot']}</p><p>Jeremy López · Jeiperd Solutions</p></footer>
</body></html>"""


def main():
    reports, errors = load_folder(ROOT / "data" / "rua")
    if errors:
        print("avisos:", *errors, sep="\n  ")
    senders = build_inventory(reports)
    s = summary(reports, senders)
    plan = build_plan(s, senders, rua="dmarc@ortega-lane.test")
    data = {"summary": s, "plan": plan, "senders": [{"key": x.key, "ips": x.ips, "volume": x.volume, "aligned_ratio": x.aligned_ratio, "status": x.status} for x in senders]}

    # Limpia site/ pero conserva .vercel (enlace al proyecto de Vercel).
    if SITE.exists():
        for child in SITE.iterdir():
            if child.name == ".vercel":
                continue
            shutil.rmtree(child) if child.is_dir() else child.unlink()
    (SITE / "es").mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "web" / "fonts", SITE / "fonts")
    shutil.copy(ROOT / "web" / "style.css", SITE / "style.css")
    shutil.copy(ROOT / "web" / "theme.js", SITE / "theme.js")
    (SITE / "index.html").write_text(page("en", data), encoding="utf-8")
    (SITE / "es" / "index.html").write_text(page("es", data), encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE_URL}/sitemap.xml\n", encoding="utf-8")
    (SITE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{BASE_URL}/</loc></url>\n  <url><loc>{BASE_URL}/es/</loc></url>\n</urlset>\n", encoding="utf-8")
    shutil.copy(ROOT / "vercel.json", SITE / "vercel.json")
    shutil.copy(ROOT / "web" / "favicon.svg", SITE / "favicon.svg")
    (ROOT / "data" / "resultado.json").write_text(json.dumps({**data, "senders": [{**x, "ips": sorted(x["ips"])} for x in data["senders"]]}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("ok: sitio en", SITE)


if __name__ == "__main__":
    main()
    import seo  # SEO: og/twitter/JSON-LD que falten (scripts/seo.py)
    print("SEO completado en", seo.completar(ROOT), "páginas")
