# AGENTS.md · PP02 Laboratorio DMARC

Caso de estudio y herramienta: lee reportes agregados DMARC (RUA), arma el inventario de remitentes y el plan por etapas de `p=none` a `p=reject` con plan de vuelta atrás.

## Comandos
Python: `D:\ClaudeBrain\Videos\Hacer Dinero Digital\proyectos\jeiperd-core\.venv\Scripts\python.exe` (tiene defusedxml).

| Qué | Comando |
|---|---|
| Datos demo | `python scripts/seed_demo.py` |
| Construir sitio | `python scripts/build_site.py` → `site/` (EN en `/`, ES en `/es/`) |
| Pruebas | `python -m unittest discover -s tests -t .` |
| Ver local | `python -m http.server 4302 -d site` (rango de puertos de este proyecto: 4300–4309) |
| Desplegar | `python scripts/build_site.py` y `git push` a `main`: Vercel (proyecto `pp02-dmarc-lab`, Root Directory `site`) despliega solo desde GitHub `lopezyjeremy321-gif/pp02-dmarc-lab` |

## Reglas
- Los reportes RUA vienen de terceros: siempre por `dmarc_lab.rua` (defusedxml, `forbid_dtd=True`, límite 20 MB, zip con un solo XML). Nunca `xml.etree` directo.
- Demo = datos ficticios: dominio `ortega-lane.test`, IP de RFC 5737. Etiqueta "Demo · datos ficticios" visible. No inventar clientes ni cifras reales.
- Tokens en 3 capas en `web/style.css`; no hay hex fuera de la capa 1 (lo vigila `tests/test_tokens.py`, junto con contraste 4.5:1 texto y 3:1 UI en claro y oscuro).
- Sin scripts en línea (CSP `script-src 'self'`); el tema lo maneja `web/theme.js`.
- Tipografías locales OFL (Chakra Petch, IBM Plex Sans, JetBrains Mono) en `web/fonts/`. Nada de CDN.
- No desplegar ni publicar sin aprobación de Jeremy. Cabeceras de seguridad en `vercel.json`.
- Datos reales de un cliente nunca entran al repo: `data/` está en `.gitignore` salvo la demo.
