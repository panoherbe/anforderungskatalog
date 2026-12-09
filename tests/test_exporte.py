# SPDX-License-Identifier: AGPL-3.0-only
"""Exporte und Dokumente: CSV und ReqIF enthalten alle Anforderungen, ReqIF ist wohlgeformt und referenziell
stimmig, Bericht und Muster entstehen aus denselben Daten."""
import csv
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from anforderungskatalog import bericht_html, dokumente, export_csv, export_reqif, modell, regeln

WURZEL = Path(__file__).resolve().parents[1]


class Exporte(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kat = modell.laden(WURZEL / "katalog" / "katalog.yaml")
        cls.kennungen = [a["kennung"] for a in cls.kat.anforderungen]
        cls.tmp = tempfile.TemporaryDirectory()
        cls.ziel = Path(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_csv_enthaelt_alle_anforderungen(self):
        pfad = export_csv.schreiben(self.kat, self.ziel / "k.csv")
        with pfad.open(encoding="utf-8-sig", newline="") as f:
            zeilen = list(csv.DictReader(f, delimiter=";"))
        self.assertEqual([z["Kennung"] for z in zeilen], self.kennungen)
        self.assertTrue(all(z["Akzeptanzkriterien"].startswith("Gegeben ") for z in zeilen))
        self.assertNotIn("[", "".join(z["Anforderung"] for z in zeilen))   # Glossar-Markierung aufgelöst

    def test_reqif_wohlgeformt_und_referenziell_stimmig(self):
        pfad = export_reqif.schreiben(self.kat, self.ziel / "k.reqif")
        ET.parse(pfad)   # wirft bei nicht wohlgeformtem XML
        ergebnis = export_reqif.pruefen(pfad)
        self.assertEqual(ergebnis["fehler"], [])
        self.assertEqual(ergebnis["anforderungen"], self.kennungen)
        self.assertEqual(ergebnis["spec_objects"], len(self.kennungen) + len(self.kat.teilsysteme))

    def test_reqif_pflichtteile(self):
        pfad = export_reqif.schreiben(self.kat, self.ziel / "k2.reqif")
        ns = {"r": export_reqif.NS}
        root = ET.parse(pfad).getroot()
        for teil in ("r:THE-HEADER/r:REQ-IF-HEADER", "r:CORE-CONTENT/r:REQ-IF-CONTENT/r:DATATYPES",
                     "r:CORE-CONTENT/r:REQ-IF-CONTENT/r:SPEC-TYPES", "r:CORE-CONTENT/r:REQ-IF-CONTENT/r:SPEC-OBJECTS",
                     "r:CORE-CONTENT/r:REQ-IF-CONTENT/r:SPECIFICATIONS"):
            self.assertIsNotNone(root.find(teil, ns), teil)
        namen = {el.get("LONG-NAME") for el in root.iter(f"{{{export_reqif.NS}}}ATTRIBUTE-DEFINITION-STRING")}
        self.assertTrue({"ReqIF.ForeignID", "ReqIF.Text", "Fachprozess", "Quelle", "Akzeptanzkriterium"} <= namen)
        abh = sum(len(a.get("abhaengig_von") or []) for a in self.kat.anforderungen)
        self.assertEqual(len(list(root.iter(f"{{{export_reqif.NS}}}SPEC-RELATION"))), abh)

    def test_reqif_pruefung_erkennt_kaputte_referenz(self):
        pfad = export_reqif.schreiben(self.kat, self.ziel / "k3.reqif")
        text = pfad.read_text(encoding="utf-8").replace(
            "<SPEC-OBJECT-REF>SO-GV-001</SPEC-OBJECT-REF>", "<SPEC-OBJECT-REF>SO-GIBT-ES-NICHT</SPEC-OBJECT-REF>", 1)
        pfad.write_text(text, encoding="utf-8")
        self.assertTrue(any("SO-GIBT-ES-NICHT" in f for f in export_reqif.pruefen(pfad)["fehler"]))

    def test_reqif_pruefung_erkennt_unvollstaendiges_xml(self):
        pfad = self.ziel / "kaputt.reqif"
        pfad.write_text("<REQ-IF><THE-HEADER>", encoding="utf-8")
        self.assertTrue(export_reqif.pruefen(pfad)["fehler"][0].startswith("nicht wohlgeformt"))

    def test_reqif_fehlerbeispiel_ohne_doppelte_ids(self):
        fkat = modell.laden(WURZEL / "beispiele" / "mit_fehlern.yaml")
        pfad = export_reqif.schreiben(fkat, self.ziel / "f.reqif")
        self.assertEqual(export_reqif.pruefen(pfad)["fehler"], [])


class Dokumente(unittest.TestCase):
    def test_bericht_und_muster(self):
        kat = modell.laden(WURZEL / "katalog" / "katalog.yaml")
        projekt = modell.projekt_laden(WURZEL / "katalog" / "projekt.yaml")
        html = bericht_html.erzeugen(kat, [], "2026-12-09")
        self.assertIn('<html lang="de">', html)
        self.assertEqual(html.count("<h1>"), 1)
        for a in kat.anforderungen:
            self.assertIn(f'id="a-{a["kennung"].lower()}"', html)
        status = dokumente.statusbericht(kat, [], projekt)
        self.assertIn("Fortschritt je Teilsystem", status)
        self.assertIn("W × A", status)
        antrag = dokumente.aenderungsantrag(kat, projekt)
        for k in ("RD-003", "RD-004", "RD-005", "GV-004", "PO-002"):
            self.assertIn(f"| {k} |", antrag)

    def test_pruefprotokoll_fehlerbeispiel(self):
        kat = modell.laden(WURZEL / "beispiele" / "mit_fehlern.yaml")
        text = dokumente.pruefprotokoll(kat, regeln.pruefen(kat), "2026-12-09", "mit_fehlern.yaml")
        self.assertIn("| **Befunde je Anforderung** | **0,83** |", text)
        self.assertIn("Vorerwerbsbescheinigung", text)


if __name__ == "__main__":
    unittest.main()
