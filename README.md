# Laboratorio DMARC (PP02) · de p=none a p=reject sin perder correo real

Herramienta y caso de estudio para llevar un dominio de `p=none` a `p=reject` por etapas: lee los reportes agregados DMARC (RUA), arma el inventario de remitentes y genera el plan con el registro DNS exacto de cada etapa y el plan de vuelta atrás.

Demo desplegada (datos ficticios): https://pp02-dmarc-lab.vercel.app · en español: https://pp02-dmarc-lab.vercel.app/es/

> **Es una demo**: el dominio `ortega-lane.test` y el bufete son inventados, y las IP son de rangos de documentación (RFC 5737). No se usaron datos de ningún cliente.

![Escritorio claro](docs/capturas/escritorio-claro.png)
![Móvil oscuro](docs/capturas/movil-oscuro.png)

## Qué hace
- **Lector RUA endurecido**: XML, `.gz` y `.zip` con defusedxml (sin DTD ni entidades externas), límite de 20 MB descomprimido y zip con un solo XML.
- **Inventario de remitentes** por proveedor (Google Workspace, Mailchimp, SendGrid, Amazon SES…): alineado, por corregir o suplantación.
- **Plan de 6 etapas**: observar → corregir → cuarentena 25 % → 100 % → rechazo 25 % → 100 %, cada una con su TXT y la regla para avanzar (≥ 98 % del correo legítimo alineado durante 14 días).

## Resultados medidos
| Prueba | Resultado |
|---|---|
| Pruebas unitarias (lector, XXE, gz/zip, límites, inventario, plan, contraste) | 20/20 OK |
| Lighthouse móvil | Rendimiento 100 · Accesibilidad 100 · SEO 100 ([docs/lighthouse](docs/lighthouse)) |
| Cabeceras | CSP estricta, HSTS, nosniff, frame DENY |

## Cómo correrlo
```
pip install defusedxml
python scripts/seed_demo.py
python scripts/build_site.py
python -m unittest discover -s tests -t .
```

Autor: Jeremy López · Jeiperd Solutions · English: [README.en.md](README.en.md) · Licencia MIT
