# SPDX-License-Identifier: AGPL-3.0-only
"""Befehle: alles, pruefen, export, bericht.

    python -m anforderungskatalog alles                 # Tests, Prüfung, Exporte, Bericht, Muster → ergebnisse/<Datum>/
    python -m anforderungskatalog pruefen KATALOG.yaml  # Prüfprotokoll auf die Konsole; Exit 1 bei Befunden
    python -m anforderungskatalog export KATALOG.yaml --ziel ORDNER
    python -m anforderungskatalog bericht KATALOG.yaml --ziel bericht.html
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import platform
import shutil
import sys
import time
import unittest
from pathlib import Path

from . import bericht_html, dokumente, export_csv, export_reqif, modell, regeln

WURZEL = Path(__file__).resolve().parents[1]
KATALOG = WURZEL / "katalog" / "katalog.yaml"
PROJEKT = WURZEL / "katalog" / "projekt.yaml"
FEHLERBEISPIEL = WURZEL / "beispiele" / "mit_fehlern.yaml"


def _rel(p: Path) -> str:
    try:
        return str(p.resolve().relative_to(WURZEL))
    except ValueError:
        return p.name


def tests_laufen(ausgabe: Path) -> dict:
    start = time.perf_counter()
    suite = unittest.defaultTestLoader.discover(str(WURZEL / "tests"), top_level_dir=str(WURZEL))
    puffer = io.StringIO()
    ergebnis = unittest.TextTestRunner(stream=puffer, verbosity=2).run(suite)
    dauer = time.perf_counter() - start
    ausgabe.write_text(puffer.getvalue(), encoding="utf-8")
    return {"anzahl": ergebnis.testsRun, "fehlgeschlagen": len(ergebnis.failures) + len(ergebnis.errors),
            "gruen": ergebnis.wasSuccessful(), "laufzeit_s": round(dauer, 3)}


def alles(ziel_wurzel: Path, mit_tests: bool = True) -> int:
    heute = modell.heute()
    ziel = ziel_wurzel / heute
    ziel.mkdir(parents=True, exist_ok=True)
    gesamt_start = time.perf_counter()
    lauf: dict = {"datum": heute, "python": platform.python_version(), "system": platform.system()}

    if mit_tests:
        lauf["tests"] = tests_laufen(ziel / "tests.txt")

    start = time.perf_counter()
    kat = modell.laden(KATALOG)
    befunde = regeln.pruefen(kat)
    (ziel / "pruefprotokoll.md").write_text(
        dokumente.pruefprotokoll(kat, befunde, heute, _rel(KATALOG)), encoding="utf-8")
    export_csv.schreiben(kat, ziel / "katalog.csv")
    export_reqif.schreiben(kat, ziel / "katalog.reqif")
    (ziel / "bericht.html").write_text(bericht_html.erzeugen(kat, befunde, heute), encoding="utf-8")

    fkat = modell.laden(FEHLERBEISPIEL)
    fbefunde = regeln.pruefen(fkat)
    fziel = ziel / "mit_fehlern"
    fziel.mkdir(exist_ok=True)
    (fziel / "pruefprotokoll.md").write_text(
        dokumente.pruefprotokoll(fkat, fbefunde, heute, _rel(FEHLERBEISPIEL)), encoding="utf-8")
    (fziel / "bericht.html").write_text(bericht_html.erzeugen(fkat, fbefunde, heute), encoding="utf-8")

    projekt = modell.projekt_laden(PROJEKT)
    (ziel / "statusbericht.md").write_text(dokumente.statusbericht(kat, befunde, projekt), encoding="utf-8")
    (ziel / "aenderungsantrag.md").write_text(dokumente.aenderungsantrag(kat, projekt), encoding="utf-8")

    # Gegenprobe der Exporte
    reqif = export_reqif.pruefen(ziel / "katalog.reqif")
    with (ziel / "katalog.csv").open(encoding="utf-8-sig", newline="") as f:
        csv_kennungen = [z["Kennung"] for z in csv.DictReader(f, delimiter=";")]
    laufzeit = time.perf_counter() - start

    muster = WURZEL / "muster"
    muster.mkdir(exist_ok=True)
    shutil.copyfile(ziel / "statusbericht.md", muster / "statusbericht.md")
    shutil.copyfile(ziel / "aenderungsantrag.md", muster / "aenderungsantrag.md")
    shutil.copyfile(fziel / "pruefprotokoll.md", muster / "pruefprotokoll.md")

    kennungen = [str(a.get("kennung")) for a in kat.anforderungen]
    lauf.update({
        "katalog": {**dokumente.kennzahlen(kat, befunde), "fachprozesse": len(kat.fachprozesse),
                    "teilsysteme": len(kat.teilsysteme), "quellen": len(kat.quellen), "glossar": len(kat.glossar),
                    "anwendungsfaelle": len(kat.anwendungsfaelle)},
        "fehlerbeispiel": {**dokumente.kennzahlen(fkat, fbefunde),
                           "befunde_liste": [f"{b.regel} {b.objekt}" for b in fbefunde]},
        "exporte": {
            "csv_zeilen": len(csv_kennungen), "csv_alle_anforderungen": csv_kennungen == kennungen,
            "reqif_fehler": reqif["fehler"], "reqif_anforderungen": len(reqif["anforderungen"]),
            "reqif_alle_anforderungen": reqif["anforderungen"] == kennungen,
            "reqif_spec_objects": reqif["spec_objects"],
        },
        "laufzeit_s": round(laufzeit, 3),
        "gesamt_s": round(time.perf_counter() - gesamt_start, 3),
        "erzeugt": modell.jetzt().isoformat(),
    })
    (ziel / "lauf.json").write_text(json.dumps(lauf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (ziel / "messprotokoll.md").write_text(messprotokoll(lauf), encoding="utf-8")

    ok = (not mit_tests or lauf["tests"]["gruen"]) and not befunde and not reqif["fehler"] \
        and lauf["exporte"]["csv_alle_anforderungen"] and lauf["exporte"]["reqif_alle_anforderungen"]
    print(messprotokoll(lauf))
    print(f"Ergebnisse: {_rel(ziel)}/")
    return 0 if ok else 1


def messprotokoll(lauf: dict) -> str:
    k, f, e = lauf["katalog"], lauf["fehlerbeispiel"], lauf["exporte"]
    z = [f"# Messprotokoll vom {dokumente.datum_de(lauf['datum'])}", "",
         f"Python {lauf['python']} auf {lauf['system']}, Befehl `python -m anforderungskatalog alles`.", "",
         "| Messung | Ergebnis |", "|---|---|",
         f"| Anforderungen im Beispielkatalog | {k['anforderungen']} in {k['teilsysteme']} Teilsystemen, "
         f"{k['fachprozesse']} Fachprozesse, {k['quellen']} Quellen, {k['glossar']} Glossarbegriffe, "
         f"{k['anwendungsfaelle']} Anwendungsfälle |",
         f"| Automatische Prüfregeln | {k['regeln']} |",
         f"| Befunde im Beispielkatalog | {k['befunde']} ({dokumente.zahl_de(k['befunde_je_anforderung'])} je Anforderung) |",
         f"| Befunde im Fehlerbeispiel | {f['befunde']} bei {f['anforderungen']} Anforderungen "
         f"({dokumente.zahl_de(f['befunde_je_anforderung'])} je Anforderung): {', '.join(f['befunde_liste'])} |",
         f"| CSV | {e['csv_zeilen']} Zeilen, alle Anforderungen enthalten: {'ja' if e['csv_alle_anforderungen'] else 'nein'} |",
         f"| ReqIF | {e['reqif_anforderungen']} Anforderungen ({e['reqif_spec_objects']} SPEC-OBJECTs mit Überschriften), "
         f"alle enthalten: {'ja' if e['reqif_alle_anforderungen'] else 'nein'}, Strukturfehler: {len(e['reqif_fehler'])} |",
         f"| Laufzeit Prüfung, Exporte, Bericht, Muster | {dokumente.zahl_de(lauf['laufzeit_s'], 2)} s |",
         f"| Laufzeit gesamt, mit Tests | {dokumente.zahl_de(lauf['gesamt_s'], 2)} s |"]
    if "tests" in lauf:
        t = lauf["tests"]
        z.append(f"| Tests | {t['anzahl']} Tests, {'alle grün' if t['gruen'] else str(t['fehlgeschlagen']) + ' fehlgeschlagen'}, "
                 f"{dokumente.zahl_de(t['laufzeit_s'], 2)} s |")
    return "\n".join(z) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m anforderungskatalog", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="befehl")
    p = sub.add_parser("alles", help="Tests, Prüfung, Exporte, Bericht und Muster nach ergebnisse/<Datum>/")
    p.add_argument("--ziel", type=Path, default=WURZEL / "ergebnisse")
    p.add_argument("--ohne-tests", action="store_true")
    p = sub.add_parser("pruefen", help="Prüfprotokoll eines Katalogs ausgeben; Exit 1 bei Befunden")
    p.add_argument("katalog", type=Path)
    p.add_argument("--protokoll", type=Path, help="Protokoll zusätzlich in diese Datei schreiben")
    p = sub.add_parser("export", help="CSV und ReqIF schreiben")
    p.add_argument("katalog", type=Path)
    p.add_argument("--ziel", type=Path, default=Path("."))
    p = sub.add_parser("bericht", help="HTML-Bericht schreiben")
    p.add_argument("katalog", type=Path)
    p.add_argument("--ziel", type=Path, default=Path("bericht.html"))
    args = ap.parse_args(argv)

    if args.befehl in (None, "alles"):
        return alles(getattr(args, "ziel", WURZEL / "ergebnisse"), not getattr(args, "ohne_tests", False))
    kat = modell.laden(args.katalog)
    befunde = regeln.pruefen(kat)
    heute = modell.heute()
    if args.befehl == "pruefen":
        text = dokumente.pruefprotokoll(kat, befunde, heute, args.katalog.name)
        if args.protokoll:
            args.protokoll.write_text(text, encoding="utf-8")
        print(text)
        return 1 if befunde else 0
    if args.befehl == "export":
        stamm = args.katalog.stem
        for pfad in (export_csv.schreiben(kat, args.ziel / f"{stamm}.csv"),
                     export_reqif.schreiben(kat, args.ziel / f"{stamm}.reqif")):
            print(pfad)
        return 0
    if args.befehl == "bericht":
        args.ziel.write_text(bericht_html.erzeugen(kat, befunde, heute), encoding="utf-8")
        print(args.ziel)
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
