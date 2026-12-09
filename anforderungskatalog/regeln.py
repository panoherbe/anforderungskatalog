# SPDX-License-Identifier: AGPL-3.0-only
"""Automatische Prüfregeln für einen Anforderungskatalog.

Angelehnt an die Qualitätsmerkmale guter Anforderungen in ISO/IEC/IEEE 29148 (eindeutig, vollständig, prüfbar,
rückverfolgbar, einzeln). Jede Regel liefert Befunde; ein sauberer Katalog liefert keinen.
"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from typing import Callable, Iterable

from .modell import PRIORITAETEN, STATUS, TYPEN, Katalog, begriffe


@dataclass(frozen=True)
class Befund:
    regel: str      # z. B. „R06“
    objekt: str     # Kennung der Anforderung, des Fachprozesses …
    meldung: str


@dataclass(frozen=True)
class Regel:
    kennung: str
    name: str
    beschreibung: str
    merkmal: str    # Qualitätsmerkmal nach ISO/IEC/IEEE 29148
    pruefe: Callable[[Katalog], Iterable[Befund]]


def _leer(wert) -> bool:
    return wert is None or str(wert).strip() == ""


def _k(eintrag: dict) -> str:
    return str(eintrag.get("kennung") or "(ohne Kennung)")


# ---------------------------------------------------------------------------------------------------------------- R01
def r01_eindeutig(kat: Katalog):
    for liste, art in (("anforderungen", "Anforderung"), ("fachprozesse", "Fachprozess"), ("quellen", "Quelle"),
                       ("anwendungsfaelle", "Anwendungsfall"), ("teilsysteme", "Teilsystem")):
        zaehler = Counter(_k(e) for e in getattr(kat, liste))
        for kennung, n in zaehler.items():
            if n > 1:
                yield Befund("R01", kennung, f"{art}: Kennung {n}-mal vergeben.")
    zaehler = Counter(str(g.get("begriff", "")).casefold() for g in kat.glossar)
    for begriff, n in zaehler.items():
        if n > 1:
            yield Befund("R01", begriff, f"Glossar: Begriff {n}-mal definiert.")


# ---------------------------------------------------------------------------------------------------------------- R02
MUSTER = {"fachprozesse": re.compile(r"^FP-\d{2}$"), "quellen": re.compile(r"^Q-\d{2}$"),
          "anwendungsfaelle": re.compile(r"^AF-\d{2}$")}


def r02_schema(kat: Katalog):
    for a in kat.anforderungen:
        k, ts = _k(a), str(a.get("teilsystem") or "")
        if not re.fullmatch(rf"{re.escape(ts)}-\d{{3}}", k):
            yield Befund("R02", k, f"Kennung passt nicht zum Schema „{ts or '<Teilsystem>'}-NNN“.")
    for liste, muster in MUSTER.items():
        for e in getattr(kat, liste):
            if not muster.fullmatch(_k(e)):
                yield Befund("R02", _k(e), f"Kennung passt nicht zum Schema „{muster.pattern.strip('^$')}“.")


# ---------------------------------------------------------------------------------------------------------------- R03
PFLICHT = (("text", "Anforderungstext"), ("teilsystem", "Teilsystem"), ("typ", "Typ"), ("prioritaet", "Priorität"),
           ("status", "Status"), ("fachprozess", "Fachprozess"), ("quelle", "Quelle"), ("begruendung", "Begründung"))


def r03_pflichtfelder(kat: Katalog):
    for a in kat.anforderungen:
        fehlend = [name for feld, name in PFLICHT if _leer(a.get(feld))]
        if fehlend:
            yield Befund("R03", _k(a), "Pflichtfeld fehlt: " + ", ".join(fehlend) + ".")
        for feld, name, erlaubt in (("prioritaet", "Priorität", PRIORITAETEN), ("status", "Status", STATUS),
                                    ("typ", "Typ", TYPEN)):
            if not _leer(a.get(feld)) and a.get(feld) not in erlaubt:
                yield Befund("R03", _k(a), f"{name} „{a.get(feld)}“ ist nicht zulässig ({', '.join(erlaubt)}).")


# ---------------------------------------------------------------------------------------------------------------- R04
def r04_akzeptanz(kat: Katalog):
    for a in kat.anforderungen:
        kriterien = a.get("akzeptanz") or []
        if not kriterien:
            yield Befund("R04", _k(a), "Kein Akzeptanzkriterium (Gegeben–Wenn–Dann).")
            continue
        for i, krit in enumerate(kriterien, 1):
            krit = krit if isinstance(krit, dict) else {}
            fehlend = [t for t in ("gegeben", "wenn", "dann") if _leer(krit.get(t))]
            if fehlend:
                yield Befund("R04", _k(a), f"Akzeptanzkriterium {i}: „{'“, „'.join(fehlend)}“ fehlt.")


# ---------------------------------------------------------------------------------------------------------------- R05
SUBJEKTE = ("Das System", "Das Fachverfahren", "Die Referenzdatenbank", "Das Portal")
MODAL = {"Muss": "muss", "Soll": "soll", "Kann": "kann"}
SCHABLONE = re.compile(rf"^(?:{'|'.join(SUBJEKTE)}) (muss|soll|kann) ")


def r05_schablone(kat: Katalog):
    for a in kat.anforderungen:
        text = str(a.get("text") or "")
        if not text:
            continue
        m = SCHABLONE.match(text)
        if not m:
            yield Befund("R05", _k(a), "Satz folgt nicht der Schablone „<System> muss|soll|kann …“.")
        elif a.get("prioritaet") in MODAL and m.group(1) != MODAL[a["prioritaet"]]:
            yield Befund("R05", _k(a), f"Modalverb „{m.group(1)}“ passt nicht zur Priorität „{a['prioritaet']}“.")


# ---------------------------------------------------------------------------------------------------------------- R06
VAGE = ("schnell", "zügig", "zeitnah", "benutzerfreundlich", "nutzerfreundlich", "einfach", "intuitiv", "flexibel",
        "performant", "angemessen", "ausreichend", "optimal", "modern", "übersichtlich", "robust", "komfortabel",
        "möglichst", "gegebenenfalls", "ggf.", "etc.", "usw.", "bei Bedarf", "in der Regel", "weitgehend")
_VAGE = re.compile(r"(?<![\w])(" + "|".join(re.escape(w) for w in VAGE) + r")(?![\w])", re.IGNORECASE)


def r06_vage(kat: Katalog):
    for a in kat.anforderungen:
        if a.get("messgroesse"):
            continue  # das Maß steht in der Messgröße
        teile = [str(a.get("text") or "")]
        for krit in a.get("akzeptanz") or []:
            if isinstance(krit, dict):
                teile += [str(v) for v in krit.values()]
        woerter = sorted({m.group(1).lower() for t in teile for m in _VAGE.finditer(t)})
        if woerter:
            yield Befund("R06", _k(a), "Vage ohne Maß: „" + "“, „".join(woerter) + "“. Messgröße oder Zahl ergänzen.")


# ---------------------------------------------------------------------------------------------------------------- R07
def r07_glossar(kat: Katalog):
    index = kat.glossar_index()
    for g in kat.glossar:
        if _leer(g.get("definition")):
            yield Befund("R07", str(g.get("begriff")), "Glossarbegriff ohne Definition.")
    for a in kat.anforderungen:
        teile = [str(a.get("text") or "")]
        for krit in a.get("akzeptanz") or []:
            if isinstance(krit, dict):
                teile += [str(v) for v in krit.values()]
        fehlend = sorted({b for t in teile for b in begriffe(t) if b.casefold() not in index})
        if fehlend:
            yield Befund("R07", _k(a), "Begriff nicht im Glossar: „" + "“, „".join(fehlend) + "“.")


# ---------------------------------------------------------------------------------------------------------------- R08
def r08_querverweise(kat: Katalog):
    ts, fp = kat.nach_kennung("teilsysteme"), kat.nach_kennung("fachprozesse")
    q, af, anf = kat.nach_kennung("quellen"), kat.nach_kennung("anwendungsfaelle"), kat.nach_kennung("anforderungen")
    for a in kat.anforderungen:
        for feld, name, ziel in (("teilsystem", "Teilsystem", ts), ("fachprozess", "Fachprozess", fp),
                                 ("quelle", "Quelle", q), ("anwendungsfall", "Anwendungsfall", af)):
            wert = a.get(feld)
            if not _leer(wert) and str(wert) not in ziel:
                yield Befund("R08", _k(a), f"{name} „{wert}“ existiert nicht.")
        for abh in a.get("abhaengig_von") or []:
            if abh not in anf:
                yield Befund("R08", _k(a), f"Abhängigkeit „{abh}“ existiert nicht.")
            elif abh == a.get("kennung"):
                yield Befund("R08", _k(a), "Anforderung hängt von sich selbst ab.")
    for p in kat.fachprozesse:
        if not _leer(p.get("teilsystem")) and p.get("teilsystem") not in ts:
            yield Befund("R08", _k(p), f"Teilsystem „{p.get('teilsystem')}“ existiert nicht.")


# ---------------------------------------------------------------------------------------------------------------- R09
def r09_rueckverfolgbarkeit(kat: Katalog):
    for kennung, liste in kat.anforderungen_je_fachprozess().items():
        if not liste:
            yield Befund("R09", kennung, "Fachprozess ohne Anforderung: Lücke in der Rückverfolgbarkeit.")
    genutzt = {a.get("anwendungsfall") for a in kat.anforderungen}
    for f in kat.anwendungsfaelle:
        if f.get("kennung") not in genutzt:
            yield Befund("R09", _k(f), "Anwendungsfall ohne Anforderung: Lücke in der Rückverfolgbarkeit.")


# ---------------------------------------------------------------------------------------------------------------- R10
def r10_nfr_messgroesse(kat: Katalog):
    for a in kat.anforderungen:
        if a.get("typ") != "nicht-funktional":
            continue
        m = a.get("messgroesse") or {}
        fehlend = [t for t in ("groesse", "wert", "einheit", "messverfahren") if _leer(m.get(t))]
        if fehlend:
            yield Befund("R10", _k(a), "Nicht-funktionale Anforderung ohne vollständige Messgröße (fehlt: "
                         + ", ".join(fehlend) + ").")


# ---------------------------------------------------------------------------------------------------------------- R11
_MODALE = re.compile(r"\b(muss|müssen|soll|sollen|kann|können)\b")
_SATZENDE = re.compile(r"[.!?]\s+[A-ZÄÖÜ]")


def r11_einzeln(kat: Katalog):
    for a in kat.anforderungen:
        text = str(a.get("text") or "")
        if not text:
            continue
        if len(_MODALE.findall(text)) > 1 or _SATZENDE.search(text):
            yield Befund("R11", _k(a), "Mehr als eine Aussage: je Anforderung ein Satz mit einem Modalverb.")


REGELN: list[Regel] = [
    Regel("R01", "Kennung eindeutig", "Jede Kennung und jeder Glossarbegriff kommt genau einmal vor.",
          "eindeutig", r01_eindeutig),
    Regel("R02", "Kennung nach Schema", "Anforderung <Teilsystem>-NNN, Fachprozess FP-NN, Quelle Q-NN, "
          "Anwendungsfall AF-NN.", "eindeutig", r02_schema),
    Regel("R03", "Pflichtfelder vorhanden", "Text, Teilsystem, Typ, Priorität (Muss/Soll/Kann), Status, "
          "Fachprozess, Quelle und Begründung sind ausgefüllt und zulässig.", "vollständig", r03_pflichtfelder),
    Regel("R04", "Akzeptanzkriterium vorhanden", "Mindestens ein Kriterium, jedes mit Gegeben, Wenn und Dann.",
          "prüfbar", r04_akzeptanz),
    Regel("R05", "Satzschablone", "„<System> muss|soll|kann …“, Modalverb passend zur Priorität.",
          "eindeutig", r05_schablone),
    Regel("R06", "Keine vagen Wörter ohne Maß", "„schnell“, „benutzerfreundlich“, „einfach“ … nur mit Messgröße.",
          "prüfbar", r06_vage),
    Regel("R07", "Glossarbegriffe definiert", "Jeder markierte Begriff steht mit Definition im Glossar.",
          "eindeutig", r07_glossar),
    Regel("R08", "Querverweise gültig", "Teilsystem, Fachprozess, Quelle, Anwendungsfall und Abhängigkeiten "
          "verweisen auf vorhandene Einträge.", "konsistent", r08_querverweise),
    Regel("R09", "Rückverfolgbarkeit ohne Lücke", "Jeder Fachprozess und jeder Anwendungsfall hat mindestens eine "
          "Anforderung.", "rückverfolgbar", r09_rueckverfolgbarkeit),
    Regel("R10", "Messgröße bei nicht-funktionalen Anforderungen", "Größe, Wert, Einheit und Messverfahren.",
          "prüfbar", r10_nfr_messgroesse),
    Regel("R11", "Eine Aussage je Anforderung", "Ein Satz, ein Modalverb.", "einzeln", r11_einzeln),
]


def pruefen(kat: Katalog) -> list[Befund]:
    befunde: list[Befund] = []
    for regel in REGELN:
        befunde.extend(regel.pruefe(kat))
    return befunde
