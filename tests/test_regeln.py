# SPDX-License-Identifier: AGPL-3.0-only
"""Prüfregeln: der saubere Katalog hat 0 Befunde, das Fehlerbeispiel genau die fünf eingebauten."""
import copy
import unittest
from pathlib import Path

from anforderungskatalog import modell, regeln

WURZEL = Path(__file__).resolve().parents[1]


def befunde(kat):
    return sorted((b.regel, b.objekt) for b in regeln.pruefen(kat))


class SaubererKatalog(unittest.TestCase):
    def test_null_befunde(self):
        kat = modell.laden(WURZEL / "katalog" / "katalog.yaml")
        self.assertEqual(befunde(kat), [])

    def test_umfang(self):
        kat = modell.laden(WURZEL / "katalog" / "katalog.yaml")
        self.assertTrue(25 <= len(kat.anforderungen) <= 35)
        self.assertEqual({a["teilsystem"] for a in kat.anforderungen}, {"GV", "RD", "PO"})
        self.assertEqual({a["prioritaet"] for a in kat.anforderungen}, {"Muss", "Soll", "Kann"})


class Fehlerbeispiel(unittest.TestCase):
    def test_genau_die_eingebauten_fehler(self):
        kat = modell.laden(WURZEL / "beispiele" / "mit_fehlern.yaml")
        self.assertEqual(befunde(kat), [
            ("R01", "GV-002"),   # FEHLER 1 doppelte Kennung
            ("R03", "GV-003"),   # FEHLER 2 Quelle fehlt
            ("R06", "GV-004"),   # FEHLER 3 vage Wörter
            ("R07", "GV-005"),   # FEHLER 4 Begriff nicht im Glossar
            ("R09", "FP-03"),    # FEHLER 5 Fachprozess ohne Anforderung
        ])

    def test_vage_woerter_benannt(self):
        kat = modell.laden(WURZEL / "beispiele" / "mit_fehlern.yaml")
        r06 = [b for b in regeln.pruefen(kat) if b.regel == "R06"][0]
        self.assertIn("schnell", r06.meldung)
        self.assertIn("benutzerfreundlich", r06.meldung)


class EinzelneRegeln(unittest.TestCase):
    """Jede Regel einzeln: ein Fehler in einer Kopie des sauberen Katalogs ergibt genau einen Befund dieser Regel."""

    @classmethod
    def setUpClass(cls):
        cls.basis = modell.laden(WURZEL / "katalog" / "katalog.yaml")

    def kopie(self):
        return copy.deepcopy(self.basis)

    def anf(self, kat, kennung):
        return next(a for a in kat.anforderungen if a["kennung"] == kennung)

    def pruefe(self, kat, regel, objekt):
        self.assertEqual(befunde(kat), [(regel, objekt)])

    def test_r02_schema(self):
        kat = self.kopie()
        self.anf(kat, "PO-009")["teilsystem"] = "RD"   # Präfix PO passt nicht mehr
        self.pruefe(kat, "R02", "PO-009")

    def test_r03_prioritaet_unzulaessig(self):
        kat = self.kopie()
        self.anf(kat, "GV-009")["prioritaet"] = "Wunsch"
        self.pruefe(kat, "R03", "GV-009")

    def test_r04_dann_fehlt(self):
        kat = self.kopie()
        del self.anf(kat, "GV-001")["akzeptanz"][0]["dann"]
        self.pruefe(kat, "R04", "GV-001")

    def test_r04_kein_kriterium(self):
        kat = self.kopie()
        self.anf(kat, "RD-009")["akzeptanz"] = []
        self.pruefe(kat, "R04", "RD-009")

    def test_r05_modalverb_passt_nicht(self):
        kat = self.kopie()
        self.anf(kat, "GV-012")["prioritaet"] = "Muss"   # Text sagt „kann“
        self.pruefe(kat, "R05", "GV-012")

    def test_r06_vage_in_akzeptanz(self):
        kat = self.kopie()
        self.anf(kat, "PO-004")["akzeptanz"][0]["dann"] = "steht das Datum möglichst oben"
        self.pruefe(kat, "R06", "PO-004")

    def test_r06_messgroesse_gilt_als_mass(self):
        kat = self.kopie()
        self.anf(kat, "PO-007")["text"] = "Das Portal muss Suchergebnisse schnell anzeigen."
        self.assertEqual(befunde(kat), [])

    def test_r07_glossar_ohne_definition(self):
        kat = self.kopie()
        kat.glossar[0]["definition"] = ""
        self.pruefe(kat, "R07", kat.glossar[0]["begriff"])

    def test_r08_unbekannter_fachprozess(self):
        kat = self.kopie()
        self.anf(kat, "GV-010")["fachprozess"] = "FP-99"
        self.assertIn(("R08", "GV-010"), befunde(kat))

    def test_r08_unbekannte_abhaengigkeit(self):
        kat = self.kopie()
        self.anf(kat, "PO-006")["abhaengig_von"] = ["GV-999"]
        self.pruefe(kat, "R08", "PO-006")

    def test_r09_anwendungsfall_ohne_anforderung(self):
        kat = self.kopie()
        kat.anwendungsfaelle.append({"kennung": "AF-08", "name": "Neu", "prototyp": "-"})
        self.pruefe(kat, "R09", "AF-08")

    def test_r10_nfr_ohne_messgroesse(self):
        kat = self.kopie()
        del self.anf(kat, "GV-011")["messgroesse"]
        self.pruefe(kat, "R10", "GV-011")

    def test_r11_zwei_aussagen(self):
        kat = self.kopie()
        self.anf(kat, "RD-002")["text"] += " Das System muss Synonyme sortieren."
        self.pruefe(kat, "R11", "RD-002")


class Rueckverfolgbarkeit(unittest.TestCase):
    def test_wirkungsanalyse_folgt_abhaengigkeiten(self):
        kat = modell.laden(WURZEL / "katalog" / "katalog.yaml")
        weg = modell.betroffene(kat, fachprozesse=["FP-05"])
        # RD-002 liegt in FP-05; GV-005 und PO-003 hängen von RD-002 ab
        self.assertEqual(weg["RD-002"], "über Fachprozess FP-05")
        self.assertEqual(weg["GV-005"], "hängt ab von RD-002")
        self.assertEqual(weg["PO-003"], "hängt ab von RD-002")
        self.assertNotIn("PO-008", weg)

    def test_mehrstufige_abhaengigkeit(self):
        kat = modell.laden(WURZEL / "katalog" / "katalog.yaml")
        weg = modell.betroffene(kat, anforderungen=["RD-008"])
        self.assertEqual(set(weg), {"RD-008", "PO-007"})

    def test_klartext(self):
        self.assertEqual(modell.klartext("des [Antrag|Antrags] und [Vorgang]"), "des Antrags und Vorgang")


if __name__ == "__main__":
    unittest.main()
