"""Pruebas del inventario y del plan por etapas."""
import unittest

from dmarc_lab.inventory import build_inventory, build_plan, identify, summary
from dmarc_lab.rua import Record, Report


def rec(ip, count, ok, dkim=(), spf=()):
    return Record(ip, count, "none", ok, False, "x.test", list(dkim), list(spf))


def report(records, policy="none"):
    return Report("org", "1", "x.test", policy, 100, 0, 0, records)


class InventoryTests(unittest.TestCase):
    def test_identifica_subdominios(self):
        self.assertEqual(identify(["bounce.mcsv.net"]), "Mailchimp")
        self.assertIsNone(identify(["evilmcsv.net"]))

    def test_estados(self):
        reps = [report([
            rec("192.0.2.1", 100, True, dkim=["google.com"]),
            rec("192.0.2.2", 50, False, dkim=["mcsv.net"]),
            rec("203.0.113.9", 7, False),
        ])]
        senders = {s.key: s for s in build_inventory(reps)}
        self.assertEqual(senders["Google Workspace"].status, "alineado")
        self.assertEqual(senders["Mailchimp"].status, "mal configurado")
        self.assertEqual(senders["desconocido 203.0.113.9"].status, "sospechoso")

    def test_resumen_separa_suplantacion(self):
        reps = [report([rec("192.0.2.1", 90, True, dkim=["google.com"]), rec("203.0.113.9", 10, False)])]
        s = summary(reps, build_inventory(reps))
        self.assertEqual(s["total_messages"], 100)
        self.assertEqual(s["suspicious_messages"], 10)
        self.assertEqual(s["legit_aligned_ratio"], 1.0)


class PlanTests(unittest.TestCase):
    def plan(self, records, policy="none"):
        reps = [report(records, policy)]
        senders = build_inventory(reps)
        return build_plan(summary(reps, senders), senders, rua="d@x.test")

    def test_con_remitentes_rotos_toca_corregir(self):
        p = self.plan([rec("192.0.2.1", 90, True, dkim=["google.com"]), rec("192.0.2.2", 50, False, dkim=["mcsv.net"])])
        now = [st for st in p["stages"] if st["state"] == "ahora"]
        self.assertEqual(now[0]["name"], "corregir")
        self.assertFalse(p["ready_to_advance"])
        self.assertEqual(p["fix_first"][0]["sender"], "Mailchimp")

    def test_todo_alineado_pasa_a_cuarentena(self):
        p = self.plan([rec("192.0.2.1", 90, True, dkim=["google.com"]), rec("203.0.113.9", 10, False)])
        now = [st for st in p["stages"] if st["state"] == "ahora"][0]
        self.assertEqual(now["name"], "cuarentena 25 %")
        self.assertIn("p=quarantine; pct=25", now["dns_txt"])
        self.assertIn("rua=mailto:d@x.test", now["dns_txt"])

    def test_una_sola_etapa_actual_y_seis_etapas(self):
        p = self.plan([rec("192.0.2.1", 90, True, dkim=["google.com"])], policy="reject")
        self.assertEqual(len(p["stages"]), 6)
        self.assertEqual(sum(st["state"] == "ahora" for st in p["stages"]), 1)
        self.assertTrue(p["rollback"])


if __name__ == "__main__":
    unittest.main()
