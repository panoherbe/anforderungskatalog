# SPDX-License-Identifier: AGPL-3.0-only
"""ReqIF-Export (OMG Requirements Interchange Format 1.2, Namensraum 20110401) und eine Strukturprüfung.

Aufbau: REQ-IF > THE-HEADER > REQ-IF-HEADER und CORE-CONTENT > REQ-IF-CONTENT mit DATATYPES, SPEC-TYPES,
SPEC-OBJECTS, SPEC-RELATIONS (Abhängigkeiten) und SPECIFICATIONS (eine Gliederung je Teilsystem). REQ-IF-VERSION
ist laut Spezifikation auch in ReqIF 1.2 fest „1.0“. Die Reihenfolge der
Kindelemente folgt dem XML-Schema der OMG. Texte stehen als STRING-Attribute; ReqIF-fähige Werkzeuge lesen sie so ein.
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

from .modell import PRIORITAETEN, Katalog, akzeptanz_text, jetzt, klartext, messgroesse_text

NS = "http://www.omg.org/spec/ReqIF/20110401/reqif.xsd"
ET.register_namespace("", NS)

# Attribute einer Anforderung: (Kennung im ReqIF, Anzeigename, Feld oder Funktion)
ATTRIBUTE = [
    ("AD-KENNUNG", "ReqIF.ForeignID", "Kennung"),
    ("AD-TEXT", "ReqIF.Text", "Text"),
    ("AD-FACHPROZESS", "Fachprozess", "Fachprozess"),
    ("AD-QUELLE", "Quelle", "Quelle"),
    ("AD-AKZEPTANZ", "Akzeptanzkriterium", "Akzeptanzkriterium"),
    ("AD-BEGRUENDUNG", "Begründung", "Begründung"),
    ("AD-STATUS", "Status", "Status"),
    ("AD-MESSGROESSE", "Messgröße", "Messgröße"),
]


def _id(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]", "_", text)


def _e(eltern: ET.Element, tag: str, **attr) -> ET.Element:
    return ET.SubElement(eltern, f"{{{NS}}}{tag}", {k.replace("_", "-"): v for k, v in attr.items()})


def _ref(eltern: ET.Element, tag: str, ziel: str) -> ET.Element:
    el = _e(eltern, tag)
    el.text = ziel
    return el


def erzeugen(kat: Katalog, erstellt: datetime | None = None) -> ET.ElementTree:
    erstellt = erstellt or jetzt()
    lc = f"{kat.stand}T00:00:00+01:00" if kat.stand else erstellt.isoformat(timespec="seconds")
    fp, q = kat.nach_kennung("fachprozesse"), kat.nach_kennung("quellen")

    root = ET.Element(f"{{{NS}}}REQ-IF")
    kopf = _e(_e(root, "THE-HEADER"), "REQ-IF-HEADER", IDENTIFIER="KOPF-anforderungskatalog")
    _ref(kopf, "COMMENT", kat.hinweis)
    _ref(kopf, "CREATION-TIME", erstellt.isoformat(timespec="seconds"))
    _ref(kopf, "REQ-IF-TOOL-ID", "anforderungskatalog")
    _ref(kopf, "REQ-IF-VERSION", "1.0")
    _ref(kopf, "SOURCE-TOOL-ID", "anforderungskatalog")
    _ref(kopf, "TITLE", kat.titel)

    inhalt = _e(_e(root, "CORE-CONTENT"), "REQ-IF-CONTENT")

    # DATATYPES
    dts = _e(inhalt, "DATATYPES")
    _e(dts, "DATATYPE-DEFINITION-STRING", IDENTIFIER="DT-TEXT", LAST_CHANGE=lc, LONG_NAME="Text", MAX_LENGTH="32000")
    dte = _e(dts, "DATATYPE-DEFINITION-ENUMERATION", IDENTIFIER="DT-PRIORITAET", LAST_CHANGE=lc, LONG_NAME="Priorität")
    werte = _e(dte, "SPECIFIED-VALUES")
    for i, p in enumerate(PRIORITAETEN):
        ev = _e(werte, "ENUM-VALUE", IDENTIFIER=f"EV-{p.upper()}", LAST_CHANGE=lc, LONG_NAME=p)
        _e(_e(ev, "PROPERTIES"), "EMBEDDED-VALUE", KEY=str(i), OTHER_CONTENT=p)

    # SPEC-TYPES
    sts = _e(inhalt, "SPEC-TYPES")
    sot = _e(sts, "SPEC-OBJECT-TYPE", IDENTIFIER="SOT-ANFORDERUNG", LAST_CHANGE=lc, LONG_NAME="Anforderung")
    attrs = _e(sot, "SPEC-ATTRIBUTES")
    for ident, name, _ in ATTRIBUTE:
        ad = _e(attrs, "ATTRIBUTE-DEFINITION-STRING", IDENTIFIER=ident, LAST_CHANGE=lc, LONG_NAME=name)
        _ref(_e(ad, "TYPE"), "DATATYPE-DEFINITION-STRING-REF", "DT-TEXT")
    ad = _e(attrs, "ATTRIBUTE-DEFINITION-ENUMERATION", IDENTIFIER="AD-PRIORITAET", LAST_CHANGE=lc,
            LONG_NAME="Priorität", MULTI_VALUED="false")
    _ref(_e(ad, "TYPE"), "DATATYPE-DEFINITION-ENUMERATION-REF", "DT-PRIORITAET")
    sot_h = _e(sts, "SPEC-OBJECT-TYPE", IDENTIFIER="SOT-UEBERSCHRIFT", LAST_CHANGE=lc, LONG_NAME="Überschrift")
    ad = _e(_e(sot_h, "SPEC-ATTRIBUTES"), "ATTRIBUTE-DEFINITION-STRING", IDENTIFIER="AD-UEBERSCHRIFT",
            LAST_CHANGE=lc, LONG_NAME="ReqIF.ChapterName")
    _ref(_e(ad, "TYPE"), "DATATYPE-DEFINITION-STRING-REF", "DT-TEXT")
    _e(sts, "SPEC-RELATION-TYPE", IDENTIFIER="SRT-ABHAENGIG", LAST_CHANGE=lc, LONG_NAME="hängt ab von")
    _e(sts, "SPECIFICATION-TYPE", IDENTIFIER="SPT-KATALOG", LAST_CHANGE=lc, LONG_NAME="Anforderungskatalog")

    # SPEC-OBJECTS
    objekte = _e(inhalt, "SPEC-OBJECTS")

    def wert_string(values: ET.Element, ad: str, text: str):
        av = _e(values, "ATTRIBUTE-VALUE-STRING", THE_VALUE=text)
        _ref(_e(av, "DEFINITION"), "ATTRIBUTE-DEFINITION-STRING-REF", ad)

    for ts in kat.teilsysteme:
        so = _e(objekte, "SPEC-OBJECT", IDENTIFIER=f"SO-TS-{_id(str(ts['kennung']))}", LAST_CHANGE=lc,
                LONG_NAME=str(ts.get("name", "")))
        wert_string(_e(so, "VALUES"), "AD-UEBERSCHRIFT", f"{ts['kennung']} {ts.get('name', '')}")
        _ref(_e(so, "TYPE"), "SPEC-OBJECT-TYPE-REF", "SOT-UEBERSCHRIFT")

    gesehen: set[str] = set()
    for a in kat.anforderungen:
        k = str(a.get("kennung"))
        if k in gesehen:      # doppelte Kennung: nur der erste Eintrag (die Prüfung meldet die Doppelung)
            continue
        gesehen.add(k)
        p, quelle = fp.get(a.get("fachprozess"), {}), q.get(a.get("quelle"), {})
        felder = {
            "Kennung": k,
            "Text": klartext(str(a.get("text", ""))),
            "Fachprozess": f"{a.get('fachprozess', '')} {p.get('name', '')}".strip(),
            "Quelle": f"{a.get('quelle') or ''} {quelle.get('titel', '')}".strip(),
            "Akzeptanzkriterium": "\n".join(akzeptanz_text(x) for x in a.get("akzeptanz") or []),
            "Begründung": str(a.get("begruendung", "")),
            "Status": str(a.get("status", "")),
            "Messgröße": messgroesse_text(a),
        }
        so = _e(objekte, "SPEC-OBJECT", IDENTIFIER=f"SO-{_id(k)}", LAST_CHANGE=lc, LONG_NAME=k)
        values = _e(so, "VALUES")
        for ident, _, feld in ATTRIBUTE:
            wert_string(values, ident, felder[feld])
        if a.get("prioritaet") in PRIORITAETEN:
            av = _e(values, "ATTRIBUTE-VALUE-ENUMERATION")
            _ref(_e(av, "DEFINITION"), "ATTRIBUTE-DEFINITION-ENUMERATION-REF", "AD-PRIORITAET")
            _ref(_e(av, "VALUES"), "ENUM-VALUE-REF", f"EV-{a['prioritaet'].upper()}")
        _ref(_e(so, "TYPE"), "SPEC-OBJECT-TYPE-REF", "SOT-ANFORDERUNG")

    # SPEC-RELATIONS: Abhängigkeiten zwischen Anforderungen
    relationen = _e(inhalt, "SPEC-RELATIONS")
    for a in kat.anforderungen:
        for ziel in a.get("abhaengig_von") or []:
            if ziel not in gesehen:
                continue
            k = str(a.get("kennung"))
            sr = _e(relationen, "SPEC-RELATION", IDENTIFIER=f"SR-{_id(k)}-{_id(ziel)}", LAST_CHANGE=lc)
            _ref(_e(sr, "SOURCE"), "SPEC-OBJECT-REF", f"SO-{_id(k)}")
            _ref(_e(sr, "TARGET"), "SPEC-OBJECT-REF", f"SO-{_id(ziel)}")
            _ref(_e(sr, "TYPE"), "SPEC-RELATION-TYPE-REF", "SRT-ABHAENGIG")

    # SPECIFICATIONS: Gliederung nach Teilsystem
    spec = _e(_e(inhalt, "SPECIFICATIONS"), "SPECIFICATION", IDENTIFIER="SP-KATALOG", LAST_CHANGE=lc,
              LONG_NAME=kat.titel)
    kinder = _e(spec, "CHILDREN")
    for ts in kat.teilsysteme:
        tk = _id(str(ts["kennung"]))
        sh = _e(kinder, "SPEC-HIERARCHY", IDENTIFIER=f"SH-TS-{tk}", LAST_CHANGE=lc)
        eigene = list(dict.fromkeys(str(a.get("kennung")) for a in kat.anforderungen
                                    if a.get("teilsystem") == ts["kennung"]))
        if eigene:
            unter = _e(sh, "CHILDREN")
            for k in eigene:
                sha = _e(unter, "SPEC-HIERARCHY", IDENTIFIER=f"SH-{_id(k)}", LAST_CHANGE=lc)
                _ref(_e(sha, "OBJECT"), "SPEC-OBJECT-REF", f"SO-{_id(k)}")
        _ref(_e(sh, "OBJECT"), "SPEC-OBJECT-REF", f"SO-TS-{tk}")
    _ref(_e(spec, "TYPE"), "SPECIFICATION-TYPE-REF", "SPT-KATALOG")

    ET.indent(root, space="  ")
    return ET.ElementTree(root)


def schreiben(kat: Katalog, ziel: Path, erstellt: datetime | None = None) -> Path:
    ziel.parent.mkdir(parents=True, exist_ok=True)
    erzeugen(kat, erstellt).write(ziel, encoding="UTF-8", xml_declaration=True)
    return ziel


# ------------------------------------------------------------------------------------------------- Strukturprüfung
REIHENFOLGE = {
    "REQ-IF": ["THE-HEADER", "CORE-CONTENT", "TOOL-EXTENSIONS"],
    "REQ-IF-HEADER": ["COMMENT", "CREATION-TIME", "REPOSITORY-ID", "REQ-IF-TOOL-ID", "REQ-IF-VERSION",
                      "SOURCE-TOOL-ID", "TITLE"],
    "REQ-IF-CONTENT": ["DATATYPES", "SPEC-TYPES", "SPEC-OBJECTS", "SPEC-RELATIONS", "SPECIFICATIONS",
                       "SPEC-RELATION-GROUPS"],
    "SPEC-OBJECT": ["ALTERNATIVE-ID", "VALUES", "TYPE"],
    "SPEC-RELATION": ["ALTERNATIVE-ID", "VALUES", "SOURCE", "TARGET", "TYPE"],
    "SPECIFICATION": ["ALTERNATIVE-ID", "VALUES", "CHILDREN", "TYPE"],
    "SPEC-HIERARCHY": ["ALTERNATIVE-ID", "CHILDREN", "EDITABLE-ATTS", "OBJECT"],
}
PFLICHT_KOPF = ["CREATION-TIME", "REQ-IF-TOOL-ID", "REQ-IF-VERSION", "SOURCE-TOOL-ID", "TITLE"]


def _lokal(tag: str) -> str:
    return tag.split("}", 1)[-1]


def pruefen(pfad: Path) -> dict:
    """Wohlgeformtheit, Pflichtteile, Reihenfolge, eindeutige IDs und auflösbare Referenzen.

    Liefert {"fehler": [...], "spec_objects": n, "anforderungen": [Kennungen]}.
    """
    fehler: list[str] = []
    try:
        root = ET.parse(pfad).getroot()
    except ET.ParseError as e:
        return {"fehler": [f"nicht wohlgeformt: {e}"], "spec_objects": 0, "anforderungen": []}
    if root.tag != f"{{{NS}}}REQ-IF":
        fehler.append(f"Wurzel ist {root.tag}, erwartet REQ-IF im Namensraum {NS}")
    for pfad_teil in ("THE-HEADER/REQ-IF-HEADER", "CORE-CONTENT/REQ-IF-CONTENT"):
        if root.find("/".join(f"{{{NS}}}{t}" for t in pfad_teil.split("/"))) is None:
            fehler.append(f"Pflichtteil fehlt: {pfad_teil}")
    kopf = root.find(f"{{{NS}}}THE-HEADER/{{{NS}}}REQ-IF-HEADER")
    if kopf is not None:
        for t in PFLICHT_KOPF:
            if kopf.find(f"{{{NS}}}{t}") is None:
                fehler.append(f"REQ-IF-HEADER ohne {t}")
    inhalt = root.find(f"{{{NS}}}CORE-CONTENT/{{{NS}}}REQ-IF-CONTENT")
    if inhalt is not None:
        for t in ("DATATYPES", "SPEC-TYPES", "SPEC-OBJECTS", "SPECIFICATIONS"):
            if inhalt.find(f"{{{NS}}}{t}") is None:
                fehler.append(f"REQ-IF-CONTENT ohne {t}")

    ids: dict[str, str] = {}
    refs: list[tuple[str, str]] = []
    for el in root.iter():
        name = _lokal(el.tag)
        if name in REIHENFOLGE:
            erlaubt = REIHENFOLGE[name]
            positionen = [erlaubt.index(_lokal(k.tag)) if _lokal(k.tag) in erlaubt else -1 for k in el]
            if -1 in positionen or positionen != sorted(positionen):
                fehler.append(f"{name} {el.get('IDENTIFIER', '')}: Kindelemente nicht in Schema-Reihenfolge")
        ident = el.get("IDENTIFIER")
        if ident is not None:
            if ident in ids:
                fehler.append(f"IDENTIFIER doppelt: {ident}")
            ids[ident] = name
            if name != "REQ-IF-HEADER" and not el.get("LAST-CHANGE"):
                fehler.append(f"{ident}: LAST-CHANGE fehlt")
        if name.endswith("-REF"):
            refs.append((name, (el.text or "").strip()))
    for name, ziel in refs:
        erwartet = name[:-4]
        if ziel not in ids:
            fehler.append(f"{name} → {ziel}: Ziel existiert nicht")
        elif ids[ziel] != erwartet:
            fehler.append(f"{name} → {ziel}: Ziel ist {ids[ziel]}, erwartet {erwartet}")

    anforderungen = []
    for so in root.iter(f"{{{NS}}}SPEC-OBJECT"):
        typ = so.find(f"{{{NS}}}TYPE/{{{NS}}}SPEC-OBJECT-TYPE-REF")
        if typ is not None and typ.text == "SOT-ANFORDERUNG":
            for av in so.iter(f"{{{NS}}}ATTRIBUTE-VALUE-STRING"):
                d = av.find(f"{{{NS}}}DEFINITION/{{{NS}}}ATTRIBUTE-DEFINITION-STRING-REF")
                if d is not None and d.text == "AD-KENNUNG":
                    anforderungen.append(av.get("THE-VALUE"))
    return {"fehler": fehler, "spec_objects": sum(1 for _ in root.iter(f"{{{NS}}}SPEC-OBJECT")),
            "anforderungen": anforderungen}
