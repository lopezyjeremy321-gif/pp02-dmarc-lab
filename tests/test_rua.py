"""Pruebas del lector RUA: formatos, XML hostil y límites."""
import gzip
import tempfile
import unittest
import zipfile
from pathlib import Path

from dmarc_lab import rua
from dmarc_lab.rua import ReportError, load_bytes, load_folder, parse_report

GOOD = b"""<?xml version="1.0"?><feedback><report_metadata><org_name>google.com</org_name><report_id>1</report_id>
<date_range><begin>10</begin><end>20</end></date_range></report_metadata>
<policy_published><domain>Ejemplo.test</domain><p>none</p><pct>100</pct></policy_published>
<record><row><source_ip>192.0.2.1</source_ip><count>5</count><policy_evaluated><disposition>none</disposition>
<dkim>pass</dkim><spf>fail</spf></policy_evaluated></row><identifiers><header_from>ejemplo.test</header_from></identifiers>
<auth_results><dkim><domain>ejemplo.test</domain><result>pass</result></dkim><spf><domain>x.net</domain><result>fail</result></spf></auth_results></record>
</feedback>"""

XXE = b"""<?xml version="1.0"?><!DOCTYPE feedback [<!ENTITY x SYSTEM "file:///etc/passwd">]><feedback><report_metadata><org_name>&x;</org_name></report_metadata></feedback>"""
BILLION = b"""<?xml version="1.0"?><!DOCTYPE l [<!ENTITY a "aaaa"><!ENTITY b "&a;&a;&a;&a;">]><feedback>&b;</feedback>"""


class ParseTests(unittest.TestCase):
    def test_parsea_reporte_valido(self):
        r = parse_report(GOOD)
        self.assertEqual(r.domain, "ejemplo.test")
        self.assertEqual(r.policy, "none")
        self.assertEqual(len(r.records), 1)
        rec = r.records[0]
        self.assertEqual(rec.count, 5)
        self.assertTrue(rec.dmarc_pass)
        self.assertEqual(rec.dkim_domains, ["ejemplo.test"])
        self.assertEqual(rec.spf_domains, [])

    def test_rechaza_xxe(self):
        with self.assertRaises(ReportError):
            parse_report(XXE)

    def test_rechaza_entidades_expandibles(self):
        with self.assertRaises(ReportError):
            parse_report(BILLION)

    def test_rechaza_xml_roto(self):
        with self.assertRaises(ReportError):
            parse_report(b"<feedback><record>")

    def test_rechaza_raiz_distinta(self):
        with self.assertRaises(ReportError):
            parse_report(b"<html></html>")

    def test_conteo_invalido_vale_cero(self):
        r = parse_report(GOOD.replace(b"<count>5</count>", b"<count>abc</count>"))
        self.assertEqual(r.records[0].count, 0)


class FormatTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_gz_y_zip(self):
        with gzip.open(self.dir / "a.xml.gz", "wb") as fh:
            fh.write(GOOD)
        with zipfile.ZipFile(self.dir / "b.zip", "w") as zf:
            zf.writestr("b.xml", GOOD)
        self.assertEqual(load_bytes(self.dir / "a.xml.gz"), GOOD)
        self.assertEqual(load_bytes(self.dir / "b.zip"), GOOD)

    def test_zip_con_dos_xml(self):
        with zipfile.ZipFile(self.dir / "c.zip", "w") as zf:
            zf.writestr("1.xml", GOOD)
            zf.writestr("2.xml", GOOD)
        with self.assertRaises(ReportError):
            load_bytes(self.dir / "c.zip")

    def test_limite_de_tamano(self):
        (self.dir / "big.xml").write_bytes(GOOD)
        with open(self.dir / "big.xml", "rb") as fh, self.assertRaises(ReportError):
            rua._read_limited(fh, limit=50)

    def test_carpeta_mezcla_buenos_y_malos(self):
        (self.dir / "ok.xml").write_bytes(GOOD)
        (self.dir / "mal.xml").write_bytes(XXE)
        (self.dir / "roto.zip").write_bytes(b"no es zip")
        (self.dir / "nota.txt").write_text("ignorar")
        reports, errors = load_folder(self.dir)
        self.assertEqual(len(reports), 1)
        self.assertEqual(len(errors), 2)


if __name__ == "__main__":
    unittest.main()
