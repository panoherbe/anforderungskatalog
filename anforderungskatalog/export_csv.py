# SPDX-License-Identifier: AGPL-3.0-only
"""CSV-Export für Excel und Ticketwerkzeuge: Semikolon, UTF-8 mit BOM (Excel erkennt so die Umlaute)."""
from __future__ import annotations

import csv
from pathlib import Path

from .modell import Katalog, akzeptanz_text, klartext, messgroesse_text

SPALTEN = ["Kennung", "Teilsystem", "Typ", "Priorität", "Status", "Anforderung", "Fachprozess", "Quelle",
           "Begründung", "Akzeptanzkriterien", "Anwendungsfall", "Prototyp", "Messgröße", "Abhängig von"]


def zeilen(kat: Katalog) -> list[dict[str, str]]:
    ts, fp = kat.nach_kennung("teilsysteme"), kat.nach_kennung("fachprozesse")
    q, af = kat.nach_kennung("quellen"), kat.nach_kennung("anwendungsfaelle")
    ergebnis = []
    for a in kat.anforderungen:
        p, quelle, fall = fp.get(a.get("fachprozess"), {}), q.get(a.get("quelle"), {}), af.get(a.get("anwendungsfall"), {})
        ergebnis.append({
            "Kennung": str(a.get("kennung", "")),
            "Teilsystem": ts.get(a.get("teilsystem"), {}).get("name", str(a.get("teilsystem", ""))),
            "Typ": str(a.get("typ", "")),
            "Priorität": str(a.get("prioritaet", "")),
            "Status": str(a.get("status", "")),
            "Anforderung": klartext(str(a.get("text", ""))),
            "Fachprozess": f"{a.get('fachprozess', '')} {p.get('name', '')}".strip(),
            "Quelle": f"{a.get('quelle') or ''} {quelle.get('titel', '')}".strip(),
            "Begründung": str(a.get("begruendung", "")),
            "Akzeptanzkriterien": "\n".join(akzeptanz_text(k) for k in a.get("akzeptanz") or []),
            "Anwendungsfall": f"{a.get('anwendungsfall', '')} {fall.get('name', '')}".strip(),
            "Prototyp": str(fall.get("prototyp", "")),
            "Messgröße": messgroesse_text(a),
            "Abhängig von": ", ".join(a.get("abhaengig_von") or []),
        })
    return ergebnis


def schreiben(kat: Katalog, ziel: Path) -> Path:
    ziel.parent.mkdir(parents=True, exist_ok=True)
    with ziel.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SPALTEN, delimiter=";", quoting=csv.QUOTE_MINIMAL)
        w.writeheader()
        w.writerows(zeilen(kat))
    return ziel
