# Laboratorio DMARC

Lleva un dominio de `p=none` a `p=reject` sin perder correo legítimo.

- Lee reportes agregados DMARC (RUA) en `.xml`, `.gz` o `.zip` con un lector endurecido (defusedxml, sin DTD, límite de 20 MB).
- Arma el inventario de remitentes (alineado / por corregir / suplantación) por proveedor.
- Genera un plan de seis etapas con el registro TXT exacto de cada una, la regla para avanzar y el plan de vuelta atrás.

La página publicada es una **demo con datos ficticios** (`ortega-lane.test`, IP de RFC 5737).

```
python scripts/seed_demo.py
python scripts/build_site.py
python -m unittest discover -s tests -t .
```

Autor: Jeremy López · Jeiperd Solutions. English: [README.md](README.md).
