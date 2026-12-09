# SPDX-License-Identifier: AGPL-3.0-only
"""Markdown-Dokumente aus denselben Daten: Prüfprotokoll, Statusbericht, Änderungsantrag."""
from __future__ import annotations

from collections import Counter, defaultdict

from .modell import PRIORITAETEN, STATUS, Katalog, betroffene, klartext
from .regeln import REGELN, Befund

HINWEIS = "> **Beispiel mit erfundenen Daten.** Erzeugt mit `anforderungskatalog`; kein Bezug zu einer bestehenden Behörde."


def datum_de(iso: str) -> str:
    """„2026-12-09“ → „09.12.2026“; anderes bleibt, wie es ist."""
    teile = str(iso).split("-")
    return f"{teile[2]}.{teile[1]}.{teile[0]}" if len(teile) == 3 and len(teile[0]) == 4 else str(iso)


def zahl_de(x: float, stellen: int = 2) -> str:
    return f"{x:.{stellen}f}".replace(".", ",")


def _zelle(text) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def kennzahlen(kat: Katalog, befunde: list[Befund]) -> dict:
    n = len(kat.anforderungen)
    return {
        "anforderungen": n,
        "regeln": len(REGELN),
        "befunde": len(befunde),
        "befunde_je_anforderung": round(len(befunde) / n, 2) if n else 0.0,
        "befunde_je_regel": {r.kennung: sum(1 for b in befunde if b.regel == r.kennung) for r in REGELN},
    }


# ------------------------------------------------------------------------------------------------------ Prüfprotokoll
def pruefprotokoll(kat: Katalog, befunde: list[Befund], datum: str, quelle: str) -> str:
    kz = kennzahlen(kat, befunde)
    z = [f"# Prüfprotokoll: {kat.titel}", "", HINWEIS, "",
         f"Katalog `{quelle}`, Version {kat.version}, Stand {datum_de(kat.stand)} · geprüft am {datum_de(datum)}", "",
         "## Ergebnis", "",
         "| Kennzahl | Wert |", "|---|---|",
         f"| Anforderungen | {kz['anforderungen']} |",
         f"| Prüfregeln | {kz['regeln']} |",
         f"| Befunde | {kz['befunde']} |",
         f"| **Befunde je Anforderung** | **{zahl_de(kz['befunde_je_anforderung'])}** |", ""]
    z += ["Keine Befunde: Der Katalog erfüllt alle Prüfregeln." if not befunde else
          f"{len(befunde)} Befunde. Jeder Befund nennt die Anforderung oder den Eintrag und was fehlt.", ""]

    z += ["## Prüfregeln", "", "Angelehnt an die Qualitätsmerkmale guter Anforderungen in ISO/IEC/IEEE 29148.", "",
          "| Regel | Was geprüft wird | Merkmal | Befunde |", "|---|---|---|---|"]
    for r in REGELN:
        z.append(f"| {r.kennung} {r.name} | {_zelle(r.beschreibung)} | {r.merkmal} | {kz['befunde_je_regel'][r.kennung]} |")
    z.append("")

    if befunde:
        z += ["## Befunde je Anforderung", ""]
        je: dict[str, list[Befund]] = defaultdict(list)
        for b in befunde:
            je[b.objekt].append(b)
        texte = {}
        for a in kat.anforderungen:
            texte.setdefault(str(a.get("kennung")), klartext(str(a.get("text", ""))))
        z += ["| Eintrag | Anforderung | Regel | Befund |", "|---|---|---|---|"]
        for objekt in sorted(je):
            for b in je[objekt]:
                z.append(f"| {objekt} | {_zelle(texte.get(objekt, '–'))} | {b.regel} | {_zelle(b.meldung)} |")
        z.append("")
    return "\n".join(z)


# -------------------------------------------------------------------------------------------------- Statusbericht
def _stufe(wert: int) -> str:
    return "hoch" if wert >= 6 else "mittel" if wert >= 3 else "gering"


def statusbericht(kat: Katalog, befunde: list[Befund], projekt: dict) -> str:
    anf = kat.anforderungen
    z = [f"# Statusbericht Anforderungsanalyse", "", HINWEIS, "",
         f"**Projekt:** {projekt.get('projekt', '')}  ",
         f"**Berichtszeitraum:** {projekt.get('berichtszeitraum', '')}  ",
         f"**Stand:** {datum_de(projekt.get('berichtsstand', kat.stand))} · Katalog Version {kat.version}", ""]

    freigegeben = sum(1 for a in anf if a.get("status") == "Freigegeben")
    muss = [a for a in anf if a.get("prioritaet") == "Muss"]
    muss_frei = sum(1 for a in muss if a.get("status") == "Freigegeben")
    z += ["## Auf einen Blick", "",
          f"- {len(anf)} Anforderungen in {len(kat.teilsysteme)} Teilsystemen, {len(kat.fachprozesse)} Fachprozesse",
          f"- {freigegeben} von {len(anf)} freigegeben ({round(100 * freigegeben / len(anf)) if anf else 0} %), "
          f"davon {muss_frei} von {len(muss)} Muss-Anforderungen",
          f"- Qualitätsprüfung: {len(befunde)} Befunde ({zahl_de(len(befunde) / len(anf) if anf else 0)} je Anforderung)",
          f"- {len(projekt.get('offene_punkte') or [])} offene Punkte, "
          f"{len(projekt.get('entscheidungsbedarf') or [])} Entscheidungen erbeten", ""]

    z += ["## Fortschritt je Teilsystem", "",
          "| Teilsystem | " + " | ".join(STATUS) + " | Gesamt | freigegeben |",
          "|---|" + "---:|" * (len(STATUS) + 2)]
    for ts in kat.teilsysteme:
        eigene = [a for a in anf if a.get("teilsystem") == ts["kennung"]]
        c = Counter(a.get("status") for a in eigene)
        anteil = round(100 * c["Freigegeben"] / len(eigene)) if eigene else 0
        z.append(f"| {ts['kennung']} {ts['name']} | " + " | ".join(str(c[s]) for s in STATUS)
                 + f" | {len(eigene)} | {anteil} % |")
    c = Counter(a.get("status") for a in anf)
    z.append("| **Summe** | " + " | ".join(f"**{c[s]}**" for s in STATUS) + f" | **{len(anf)}** | "
             f"**{round(100 * c['Freigegeben'] / len(anf)) if anf else 0} %** |")
    z.append("")
    z += ["Nach Priorität: " + ", ".join(
        f"{p} {sum(1 for a in anf if a.get('prioritaet') == p)}" for p in PRIORITAETEN) + ".", ""]

    z += ["## Offene Punkte", "", "| Nr. | Thema | Anforderungen | zuständig | fällig |", "|---|---|---|---|---|"]
    for op in projekt.get("offene_punkte") or []:
        z.append(f"| {op['kennung']} | {_zelle(op['thema'])} | {', '.join(op.get('anforderungen') or []) or '–'} | "
                 f"{op.get('zustaendig', '')} | {datum_de(op.get('faellig', ''))} |")
    z.append("")

    z += ["## Risiken", "", "Wahrscheinlichkeit (W) und Auswirkung (A) je 1 = gering bis 3 = hoch; "
          "Risikowert = W × A (1–2 gering, 3–4 mittel, 6–9 hoch).", "",
          "| Nr. | Risiko | W | A | W × A | Stufe | Maßnahme | Anforderungen |", "|---|---|---:|---:|---:|---|---|---|"]
    risiken = sorted(projekt.get("risiken") or [],
                     key=lambda r: (-(r["wahrscheinlichkeit"] * r["auswirkung"]), r["kennung"]))
    for r in risiken:
        w = r["wahrscheinlichkeit"] * r["auswirkung"]
        z.append(f"| {r['kennung']} | {_zelle(r['beschreibung'])} | {r['wahrscheinlichkeit']} | {r['auswirkung']} | "
                 f"{w} | {_stufe(w)} | {_zelle(r['massnahme'])} | {', '.join(r.get('anforderungen') or []) or '–'} |")
    z.append("")

    z += ["## Entscheidungsbedarf", ""]
    for e in projekt.get("entscheidungsbedarf") or []:
        z += [f"**{e['kennung']} · {e['frage']}**  ",
              f"Optionen: {e['optionen']}  ",
              f"Empfehlung: {e['empfehlung']}  ",
              f"Gremium: {e['gremium']}, erbeten bis {datum_de(e['bis'])}", ""]
    return "\n".join(z)


# ----------------------------------------------------------------------------------------------- Änderungsantrag
def aenderungsantrag(kat: Katalog, projekt: dict, nummer: int = 0) -> str:
    aa = (projekt.get("aenderungsantraege") or [])[nummer]
    aus = aa.get("ausloeser") or {}
    weg = betroffene(kat, aus.get("fachprozesse") or [], aus.get("begriffe") or [], aus.get("anforderungen") or [])
    nach = kat.nach_kennung("anforderungen")
    fp = kat.nach_kennung("fachprozesse")
    zeilen = [nach[k] for k in weg]
    frei = [a for a in zeilen if a.get("status") == "Freigegeben"]
    krit = sum(len(a.get("akzeptanz") or []) for a in zeilen)
    teilsysteme = sorted({str(a.get("teilsystem")) for a in zeilen})
    prozesse = sorted({str(a.get("fachprozess")) for a in zeilen})

    ausloeser = []
    if aus.get("fachprozesse"):
        ausloeser.append("Fachprozess " + ", ".join(f"{k} „{fp.get(k, {}).get('name', '?')}“"
                                                   for k in aus["fachprozesse"]))
    if aus.get("begriffe"):
        ausloeser.append("Glossarbegriff " + ", ".join(f"„{b}“" for b in aus["begriffe"]))
    if aus.get("anforderungen"):
        ausloeser.append("Anforderungen " + ", ".join(aus["anforderungen"]))

    z = [f"# Änderungsantrag {aa['kennung']}: {aa['titel']}", "", HINWEIS, "",
         "| Feld | Angabe |", "|---|---|",
         f"| Nummer | {aa['kennung']} |",
         f"| Datum | {datum_de(aa['datum'])} |",
         f"| Antragsteller | {aa['antragsteller']} |",
         f"| Katalog | Version {kat.version}, Stand {datum_de(kat.stand)} |", "",
         "## Anlass", "", aa["anlass"].strip(), "",
         "## Gewünschte Änderung", "", aa["aenderung"].strip(), "",
         "## Betroffene Anforderungen", "",
         f"Berechnet aus der Rückverfolgbarkeit, ausgehend von: {'; '.join(ausloeser)}. Dazu alle Anforderungen, "
         "die davon abhängen (`abhaengig_von`, auch über mehrere Stufen).", "",
         "| Anforderung | Text | Status | Fachprozess | betroffen |", "|---|---|---|---|---|"]
    for a in zeilen:
        k = str(a.get("kennung"))
        z.append(f"| {k} | {_zelle(klartext(str(a.get('text', ''))))} | {a.get('status')} | "
                 f"{a.get('fachprozess')} | {weg[k]} |")
    z += ["", "## Auswirkung", "",
          f"- {len(zeilen)} Anforderungen betroffen, in den Teilsystemen {', '.join(teilsysteme)} und den "
          f"Fachprozessen {', '.join(prozesse)}",
          f"- davon {len(frei)} bereits freigegeben ({', '.join(str(a.get('kennung')) for a in frei) or '–'}): "
          "diese brauchen nach der Änderung eine erneute Freigabe",
          f"- {krit} Akzeptanzkriterien sind zu prüfen und gegebenenfalls anzupassen",
          f"- Aufwand: {aa.get('aufwand', '')}", "",
          "## Empfehlung", "", aa.get("empfehlung", ""), "",
          "## Entscheidung", "",
          "| | |", "|---|---|",
          "| Entscheidung | ☐ angenommen ☐ abgelehnt ☐ zurückgestellt |",
          "| Gremium, Datum | |",
          "| Auflagen | |", ""]
    return "\n".join(z)
