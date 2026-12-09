# SPDX-License-Identifier: AGPL-3.0-only
"""Katalog laden und Hilfsfunktionen für Glossar-Markierungen und Rückverfolgbarkeit.

Der Katalog bleibt bewusst ein Wörterbuch aus der YAML-Datei: Die Prüfregeln sollen auch fehlerhafte Einträge
sehen können (fehlende Felder, doppelte Kennungen), die ein strenges Datenmodell schon beim Laden abweisen würde.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import yaml

PRIORITAETEN = ("Muss", "Soll", "Kann")
STATUS = ("Entwurf", "In Abstimmung", "Abgestimmt", "Freigegeben")
TYPEN = ("funktional", "nicht-funktional")

# Alle Zeitangaben in deutscher Zeit, unabhängig von der Uhr des Rechners.
ZEITZONE = ZoneInfo("Europe/Berlin")


def jetzt() -> datetime:
    return datetime.now(ZEITZONE).replace(microsecond=0)


def heute() -> str:
    return jetzt().date().isoformat()


# [Begriff] oder [Begriff|Beugung] im Text
BEGRIFF = re.compile(r"\[([^\]|]+)(?:\|([^\]]+))?\]")


@dataclass
class Katalog:
    titel: str
    hinweis: str
    stand: str
    version: str
    teilsysteme: list[dict] = field(default_factory=list)
    fachprozesse: list[dict] = field(default_factory=list)
    quellen: list[dict] = field(default_factory=list)
    glossar: list[dict] = field(default_factory=list)
    anwendungsfaelle: list[dict] = field(default_factory=list)
    anforderungen: list[dict] = field(default_factory=list)
    pfad: Path | None = None

    # Nachschlagen nach Kennung (bei Doppelungen gilt der erste Eintrag; R01 meldet die Doppelung)
    def nach_kennung(self, liste: str) -> dict[str, dict]:
        ergebnis: dict[str, dict] = {}
        for eintrag in getattr(self, liste):
            ergebnis.setdefault(str(eintrag.get("kennung", "")), eintrag)
        return ergebnis

    def glossar_index(self) -> dict[str, dict]:
        return {str(g.get("begriff", "")).casefold(): g for g in self.glossar}

    def anforderungen_je_fachprozess(self) -> dict[str, list[dict]]:
        je: dict[str, list[dict]] = {str(fp.get("kennung")): [] for fp in self.fachprozesse}
        for a in self.anforderungen:
            fp = a.get("fachprozess")
            if fp in je:
                je[fp].append(a)
        return je


def _text(wert) -> str:
    return "" if wert is None else str(wert)


def laden(pfad: str | Path) -> Katalog:
    pfad = Path(pfad)
    with pfad.open(encoding="utf-8") as f:
        daten = yaml.safe_load(f) or {}
    return Katalog(
        titel=_text(daten.get("titel")),
        hinweis=_text(daten.get("hinweis")).strip(),
        stand=_text(daten.get("stand")),
        version=_text(daten.get("version")),
        teilsysteme=list(daten.get("teilsysteme") or []),
        fachprozesse=list(daten.get("fachprozesse") or []),
        quellen=list(daten.get("quellen") or []),
        glossar=list(daten.get("glossar") or []),
        anwendungsfaelle=list(daten.get("anwendungsfaelle") or []),
        anforderungen=list(daten.get("anforderungen") or []),
        pfad=pfad,
    )


def projekt_laden(pfad: str | Path) -> dict:
    with Path(pfad).open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def begriffe(text: str) -> list[str]:
    """Alle im Text markierten Glossarbegriffe, in der Grundform."""
    return [m.group(1).strip() for m in BEGRIFF.finditer(text or "")]


def klartext(text: str) -> str:
    """Text ohne Markierung, mit der angezeigten Beugung: „[Antrag|Antrags]“ → „Antrags“."""
    return BEGRIFF.sub(lambda m: (m.group(2) or m.group(1)).strip(), text or "")


def akzeptanz_text(kriterium: dict) -> str:
    return (f"Gegeben {klartext(_text(kriterium.get('gegeben')))}; "
            f"wenn {klartext(_text(kriterium.get('wenn')))}; "
            f"dann {klartext(_text(kriterium.get('dann')))}.")


def messgroesse_text(a: dict) -> str:
    m = a.get("messgroesse") or {}
    if not m:
        return ""
    return f"{m.get('groesse', '')}: {m.get('wert', '')} {m.get('einheit', '')} ({m.get('messverfahren', '')})".strip()


def betroffene(katalog: Katalog, fachprozesse=(), begriffe_liste=(), anforderungen=()) -> dict[str, str]:
    """Wirkungsanalyse aus der Rückverfolgbarkeit.

    Liefert {Kennung: Weg}: direkt betroffen über Fachprozess, Glossarbegriff oder Nennung, dann alle Anforderungen,
    die über `abhaengig_von` (auch mehrstufig) an einer betroffenen hängen.
    """
    fps = set(fachprozesse)
    gesucht = {b.casefold() for b in begriffe_liste}
    weg: dict[str, str] = {}
    for a in katalog.anforderungen:
        k = str(a.get("kennung"))
        if k in weg:
            continue
        if k in anforderungen:
            weg[k] = "ausdrücklich genannt"
        elif a.get("fachprozess") in fps:
            weg[k] = f"über Fachprozess {a.get('fachprozess')}"
        else:
            treffer = [b for b in begriffe(_text(a.get("text"))) if b.casefold() in gesucht]
            for krit in a.get("akzeptanz") or []:
                treffer += [b for b in begriffe(" ".join(_text(v) for v in krit.values())) if b.casefold() in gesucht]
            if treffer:
                weg[k] = f"über Glossarbegriff „{treffer[0]}“"
    geaendert = True
    while geaendert:
        geaendert = False
        for a in katalog.anforderungen:
            k = str(a.get("kennung"))
            if k in weg:
                continue
            for ziel in a.get("abhaengig_von") or []:
                if ziel in weg:
                    weg[k] = f"hängt ab von {ziel}"
                    geaendert = True
                    break
    return weg
