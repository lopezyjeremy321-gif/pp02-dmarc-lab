# Decisiones · PP02

1. **Python + sitio estático**, sin servidor: la demo no procesa datos de nadie en línea. Los reportes reales se analizan en local o en el equipo del cliente. Menos superficie de ataque y costo $0.
2. **defusedxml con `forbid_dtd=True`**: los RUA llegan de cualquier remitente; un XML con entidades puede leer archivos o tumbar el proceso.
3. **Límite de 20 MB descomprimido** y zip con un solo XML: corta bombas de compresión.
4. **Umbral 98 % alineado durante 14 días** para pasar a cuarentena: práctica común en migraciones por etapas; deja margen para reenvíos.
5. **pct por etapas (25 → 100)**: si algo se rompe, afecta a una parte del correo y se vuelve atrás bajando un número.
6. **Estética "señal de alerta"**: arena + tinta + rojo señal, Chakra Petch (display técnico) + IBM Plex Sans + JetBrains Mono. El tachado de `p=none` en el titular cuenta la historia en un vistazo.
7. **Bilingüe EN (raíz) / ES (/es/)**: los compradores de este servicio están sobre todo en EE. UU. y la UE.
