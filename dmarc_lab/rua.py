"""Lectura segura de reportes agregados DMARC (RUA): XML, .xml.gz y .zip.

Seguridad: los reportes vienen de terceros. Se parsean con defusedxml (bloquea XXE,
entidades recursivas y DTD externas) y se limita el tamaño descomprimido para evitar
bombas de compresión.
"""
from __future__ import annotations

import gzip
import io
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

from defusedxml import ElementTree as SafeET
from defusedxml.common import DefusedXmlException

MAX_UNCOMPRESSED = 20 * 1024 * 1024  # 20 MB por reporte


class ReportError(ValueError):
    """Reporte ilegible, peligroso o demasiado grande."""


@dataclass
class Record:
    source_ip: str
    count: int
    disposition: str
    dkim_aligned_pass: bool
    spf_aligned_pass: bool
    header_from: str
    dkim_domains: list[str] = field(default_factory=list)
    spf_domains: list[str] = field(default_factory=list)

    @property
    def dmarc_pass(self) -> bool:
        return self.dkim_aligned_pass or self.spf_aligned_pass


@dataclass
class Report:
    org_name: str
    report_id: str
    domain: str
    policy: str
    pct: int
    date_begin: int
    date_end: int
    records: list[Record]


def _read_limited(stream, limit: int = MAX_UNCOMPRESSED) -> bytes:
    data = stream.read(limit + 1)
    if len(data) > limit:
        raise ReportError("reporte descomprimido demasiado grande")
    return data


def load_bytes(path: Path) -> bytes:
    name = path.name.lower()
    if name.endswith(".gz"):
        with gzip.open(path, "rb") as fh:
            return _read_limited(fh)
    if name.endswith(".zip"):
        with zipfile.ZipFile(path) as zf:
            xml_members = [m for m in zf.infolist() if m.filename.lower().endswith(".xml")]
            if len(xml_members) != 1:
                raise ReportError("el zip debe contener exactamente un XML")
            if xml_members[0].file_size > MAX_UNCOMPRESSED:
                raise ReportError("reporte descomprimido demasiado grande")
            with zf.open(xml_members[0]) as fh:
                return _read_limited(fh)
    with open(path, "rb") as fh:
        return _read_limited(fh)


def _text(node, path: str, default: str = "") -> str:
    found = node.find(path)
    return found.text.strip() if found is not None and found.text else default


def parse_report(data: bytes) -> Report:
    try:
        root = SafeET.parse(io.BytesIO(data), forbid_dtd=True).getroot()
    except DefusedXmlException as exc:
        raise ReportError(f"XML peligroso rechazado: {type(exc).__name__}") from exc
    except Exception as exc:
        raise ReportError(f"XML inválido: {type(exc).__name__}") from exc

    if root.tag != "feedback":
        raise ReportError("no es un reporte agregado DMARC")

    pct_txt = _text(root, "policy_published/pct", "100")
    records = []
    for rec in root.findall("record"):
        row = rec.find("row")
        if row is None:
            continue
        try:
            count = int(_text(row, "count", "0"))
        except ValueError:
            count = 0
        records.append(Record(
            source_ip=_text(row, "source_ip"),
            count=max(count, 0),
            disposition=_text(row, "policy_evaluated/disposition", "none"),
            dkim_aligned_pass=_text(row, "policy_evaluated/dkim") == "pass",
            spf_aligned_pass=_text(row, "policy_evaluated/spf") == "pass",
            header_from=_text(rec, "identifiers/header_from").lower(),
            dkim_domains=[_text(d, "domain").lower() for d in rec.findall("auth_results/dkim") if _text(d, "result") == "pass"],
            spf_domains=[_text(s, "domain").lower() for s in rec.findall("auth_results/spf") if _text(s, "result") == "pass"],
        ))
    return Report(
        org_name=_text(root, "report_metadata/org_name"),
        report_id=_text(root, "report_metadata/report_id"),
        domain=_text(root, "policy_published/domain").lower(),
        policy=_text(root, "policy_published/p", "none").lower(),
        pct=int(pct_txt) if pct_txt.isdigit() else 100,
        date_begin=int(_text(root, "report_metadata/date_range/begin", "0") or 0),
        date_end=int(_text(root, "report_metadata/date_range/end", "0") or 0),
        records=records,
    )


def load_folder(folder: Path) -> tuple[list[Report], list[str]]:
    """Carga todos los reportes de una carpeta. Devuelve (reportes, errores legibles)."""
    reports, errors = [], []
    for path in sorted(folder.iterdir()):
        if not path.is_file() or not path.name.lower().endswith((".xml", ".gz", ".zip")):
            continue
        try:
            reports.append(parse_report(load_bytes(path)))
        except (ReportError, OSError, zipfile.BadZipFile, EOFError) as exc:
            errors.append(f"{path.name}: {exc}")
    return reports, errors
