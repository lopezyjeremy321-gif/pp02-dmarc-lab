"""Contraste WCAG de los pares de tokens (claro y oscuro) y regla de no-hex fuera de la capa 1."""
import re
import unittest
from pathlib import Path

CSS = (Path(__file__).resolve().parent.parent / "web" / "style.css").read_text(encoding="utf-8")
LAYER1_END = CSS.index("Capa 2")
PRIMS = dict(re.findall(r"--([\w-]+):\s*(#[0-9a-fA-F]{6})", CSS[:LAYER1_END]))


def block(selector_regex):
    m = re.search(selector_regex + r"\s*\{([^}]*)\}", CSS)
    return dict(re.findall(r"--([\w-]+):\s*var\(--([\w-]+)\)", m.group(1)))


LIGHT = block(r"/\* ───────── Capa 2 · semánticos \(claro\) ───────── \*/\s*:root")
DARK = block(r':root\[data-theme="dark"\]')


def lum(hex_):
    rgb = [int(hex_[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


TEXT_PAIRS = [("fg", "bg"), ("fg", "surface"), ("fg", "surface-2"), ("fg-muted", "bg"), ("fg-muted", "surface"),
              ("fg-muted", "surface-2"), ("bad", "bad-bg"), ("warn", "warn-bg"), ("good", "good-bg"),
              ("bad", "bg"), ("action-fg", "action-bg")]
UI_PAIRS = [("border-strong", "bg"), ("focus", "bg"), ("good", "surface"), ("bad", "surface")]


class ContrastTests(unittest.TestCase):
    def check(self, theme, name):
        for fg, bg in TEXT_PAIRS:
            r = ratio(PRIMS[theme[fg]], PRIMS[theme[bg]])
            self.assertGreaterEqual(r, 4.5, f"{name}: {fg} sobre {bg} = {r:.2f}")
        for fg, bg in UI_PAIRS:
            r = ratio(PRIMS[theme[fg]], PRIMS[theme[bg]])
            self.assertGreaterEqual(r, 3.0, f"{name}: {fg} sobre {bg} = {r:.2f}")

    def test_claro(self):
        self.check(LIGHT, "claro")

    def test_oscuro(self):
        self.check(DARK, "oscuro")

    def test_oscuro_por_preferencia_igual_al_forzado(self):
        m = re.search(r'@media \(prefers-color-scheme: dark\)\s*\{\s*:root:not\(\[data-theme="light"\]\)\s*\{([^}]*)\}', CSS)
        self.assertEqual(dict(re.findall(r"--([\w-]+):\s*var\(--([\w-]+)\)", m.group(1))), DARK)


class NoRawHexTests(unittest.TestCase):
    def test_sin_hex_fuera_de_capa_1(self):
        self.assertEqual(re.findall(r"#[0-9a-fA-F]{3,8}\b", CSS[LAYER1_END:]), [])


if __name__ == "__main__":
    unittest.main()
