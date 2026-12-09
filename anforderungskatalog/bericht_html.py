# SPDX-License-Identifier: AGPL-3.0-only
"""HTML-Bericht in einer Datei, ohne externe Abhängigkeiten.

Barrierearm: Sprache „de“, eine h1, darunter h2/h3 ohne Sprünge, Tabellen mit caption und th/scope, Kontrast
mindestens 4,5:1, Bedeutung nie nur über Farbe (Häkchen tragen Text für Screenreader), sichtbarer Fokus.
"""
from __future__ import annotations

from collections import defaultdict
from html import escape

from .dokumente import datum_de, kennzahlen, zahl_de
from .modell import BEGRIFF, Katalog, akzeptanz_text, messgroesse_text
from .regeln import REGELN, Befund

CSS = """
:root{--text:#1b1f24;--leise:#4a5561;--linie:#d5dbe1;--flaeche:#f4f6f8;--akzent:#0b5866;--fehler:#a4161a;
--fehler-flaeche:#fdecec;--gut:#1e6b35;--gut-flaeche:#e8f4ec}
*{box-sizing:border-box}
body{margin:0;font:16px/1.5 -apple-system,"Segoe UI",Helvetica,Arial,sans-serif;color:var(--text);background:#fff}
main{max-width:1240px;margin:0 auto;padding:28px 32px 60px}
a{color:var(--akzent)} a:focus,summary:focus{outline:3px solid #f2a900;outline-offset:2px}
.skip{position:absolute;left:-999px} .skip:focus{left:12px;top:12px;background:#fff;padding:6px 10px}
header{border-bottom:4px solid var(--akzent);padding-bottom:14px;margin-bottom:22px}
h1{font-size:28px;line-height:1.25;margin:0 0 6px} h2{font-size:22px;margin:36px 0 10px}
h3{font-size:18px;margin:24px 0 8px}
.meta{color:var(--leise);margin:0}
.hinweis{background:var(--flaeche);border-left:4px solid var(--akzent);padding:8px 12px;margin:12px 0 0}
.kacheln{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin:18px 0}
.kachel{border:1px solid var(--linie);border-radius:8px;padding:12px 14px}
.kachel .zahl{display:block;font-size:30px;font-weight:700;line-height:1.1}
.kachel .was{color:var(--leise);font-size:14px}
.kachel.gut{background:var(--gut-flaeche);border-color:#b9dcc4} .kachel.gut .zahl{color:var(--gut)}
.kachel.schlecht{background:var(--fehler-flaeche);border-color:#efb7b7} .kachel.schlecht .zahl{color:var(--fehler)}
table{border-collapse:collapse;width:100%;font-size:14px;margin:6px 0 12px}
caption{text-align:left;color:var(--leise);padding:0 0 6px;font-size:14px}
th,td{border:1px solid var(--linie);padding:6px 8px;vertical-align:top;text-align:left}
thead th{background:var(--flaeche)}
.matrix th,.matrix td{text-align:center;padding:4px 6px}
.matrix th[scope=row]{text-align:left;white-space:nowrap}
.matrix thead th{font-size:13px;line-height:1.25}
.matrix .ja{color:var(--akzent);font-weight:700;font-size:20px;line-height:1}
.matrix tfoot td,.matrix tfoot th{background:var(--flaeche);font-weight:700}
.matrix .luecke{background:var(--fehler-flaeche);color:var(--fehler)}
.befund td:first-child{white-space:nowrap;font-weight:600}
.ok{background:var(--gut-flaeche);border:1px solid #b9dcc4;color:var(--gut);padding:10px 14px;border-radius:8px;
font-weight:600}
.schlecht-box{background:var(--fehler-flaeche);border:1px solid #efb7b7;padding:10px 14px;border-radius:8px}
.prio{display:inline-block;border:1px solid var(--linie);border-radius:4px;padding:0 6px;font-size:13px;white-space:nowrap}
.prio-Muss{border-color:var(--akzent);color:var(--akzent);font-weight:700}
details{margin:2px 0} summary{cursor:pointer;color:var(--akzent)}
.begriff{text-decoration:underline dotted;text-underline-offset:3px}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
dl.glossar{display:grid;grid-template-columns:220px 1fr;gap:4px 16px;font-size:15px}
dl.glossar dt{font-weight:600}
footer{margin-top:40px;color:var(--leise);font-size:14px;border-top:1px solid var(--linie);padding-top:10px}
@media (max-width:900px){.kacheln{grid-template-columns:repeat(2,1fr)} dl.glossar{grid-template-columns:1fr}}
"""


def _begriffe_html(text: str, glossar: dict[str, dict]) -> str:
    teile, pos = [], 0
    for m in BEGRIFF.finditer(text):
        teile.append(escape(text[pos:m.start()]))
        grund, anzeige = m.group(1).strip(), (m.group(2) or m.group(1)).strip()
        g = glossar.get(grund.casefold())
        if g:
            teile.append(f'<a class="begriff" href="#g-{escape(_anker(grund))}" '
                         f'title="{escape(str(g.get("definition", "")))}">{escape(anzeige)}</a>')
        else:
            teile.append(f'<span class="begriff">{escape(anzeige)}</span>')
        pos = m.end()
    teile.append(escape(text[pos:]))
    return "".join(teile)


def _anker(text: str) -> str:
    return "".join(ch if ch.isalnum() else "-" for ch in text.casefold())


def erzeugen(kat: Katalog, befunde: list[Befund], datum: str) -> str:
    kz = kennzahlen(kat, befunde)
    glossar = kat.glossar_index()
    fp_index, q_index = kat.nach_kennung("fachprozesse"), kat.nach_kennung("quellen")
    af_index = kat.nach_kennung("anwendungsfaelle")
    je_fp = kat.anforderungen_je_fachprozess()
    h: list[str] = []
    a = h.append

    a('<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">'
      '<meta name="viewport" content="width=device-width, initial-scale=1">'
      f'<title>Bericht: {escape(kat.titel)}</title><style>{CSS}</style></head><body>')
    a('<a class="skip" href="#inhalt">Zum Inhalt springen</a><main id="inhalt">')
    a(f'<header><h1>{escape(kat.titel)}</h1>'
      f'<p class="meta">Version {escape(kat.version)} · Stand {datum_de(kat.stand)} · geprüft am {datum_de(datum)}</p>'
      f'<p class="hinweis">{escape(kat.hinweis)}</p></header>')

    # Kennzahlen
    befund_klasse = "gut" if not befunde else "schlecht"
    a('<section aria-labelledby="h-kennzahlen"><h2 id="h-kennzahlen">Auf einen Blick</h2><div class="kacheln">')
    for zahl, was, klasse in ((kz["anforderungen"], "Anforderungen", ""),
                              (len(kat.fachprozesse), "Fachprozesse", ""),
                              (kz["regeln"], "automatische Prüfregeln", ""),
                              (kz["befunde"], "Befunde", befund_klasse),
                              (zahl_de(kz["befunde_je_anforderung"]), "Befunde je Anforderung", befund_klasse)):
        a(f'<div class="kachel {klasse}"><span class="zahl">{zahl}</span><span class="was">{was}</span></div>')
    a('</div></section>')

    # Befunde
    a('<section aria-labelledby="h-befunde"><h2 id="h-befunde">Befunde der Prüfung</h2>')
    if not befunde:
        a(f'<p class="ok">Keine Befunde: Alle {len(kat.anforderungen)} Anforderungen erfüllen alle '
          f'{len(REGELN)} Prüfregeln.</p>')
    else:
        a(f'<p class="schlecht-box"><strong>{len(befunde)} Befunde</strong> in einem Katalog mit '
          f'{len(kat.anforderungen)} Anforderungen. Jede Zeile nennt den Eintrag, die Regel und was zu tun ist.</p>')
        regelnamen = {r.kennung: r.name for r in REGELN}
        a('<table class="befund"><caption>Befunde, sortiert nach Eintrag</caption><thead><tr>'
          '<th scope="col">Eintrag</th><th scope="col">Regel</th><th scope="col">Befund</th></tr></thead><tbody>')
        for b in sorted(befunde, key=lambda b: (b.objekt, b.regel)):
            a(f'<tr><td>{escape(b.objekt)}</td><td>{b.regel} {escape(regelnamen[b.regel])}</td>'
              f'<td>{escape(b.meldung)}</td></tr>')
        a('</tbody></table>')
    a('</section>')

    # Rückverfolgbarkeitsmatrix
    a('<section aria-labelledby="h-matrix"><h2 id="h-matrix">Rückverfolgbarkeit: Anforderung × Fachprozess</h2>'
      '<p>Jede Zeile ist eine Anforderung, jede Spalte ein Fachprozess aus dem Prozessmodell. Die letzte Zeile zählt '
      'die Anforderungen je Fachprozess; eine 0 ist eine Lücke.</p>')
    a('<table class="matrix"><caption>Rückverfolgbarkeitsmatrix</caption><thead><tr><th scope="col">Anforderung</th>')
    for fp in kat.fachprozesse:
        a(f'<th scope="col"><abbr title="{escape(str(fp.get("name", "")))}">{escape(str(fp["kennung"]))}</abbr><br>'
          f'<span style="font-weight:400">{escape(str(fp.get("name", "")))}</span></th>')
    a('<th scope="col">Quelle</th><th scope="col">Kriterien</th></tr></thead><tbody>')
    for anf in kat.anforderungen:
        a(f'<tr><th scope="row"><a href="#a-{escape(_anker(str(anf.get("kennung"))))}">'
          f'{escape(str(anf.get("kennung")))}</a></th>')
        for fp in kat.fachprozesse:
            if anf.get("fachprozess") == fp["kennung"]:
                a('<td class="ja"><span aria-hidden="true">●</span><span class="vh">ja</span></td>')
            else:
                a('<td></td>')
        a(f'<td>{escape(str(anf.get("quelle") or "fehlt"))}</td><td>{len(anf.get("akzeptanz") or [])}</td></tr>')
    a('</tbody><tfoot><tr><th scope="row">Anzahl</th>')
    for fp in kat.fachprozesse:
        n = len(je_fp.get(str(fp["kennung"]), []))
        a(f'<td class="luecke">0<span class="vh"> – Lücke</span></td>' if n == 0 else f'<td>{n}</td>')
    a('<td></td><td></td></tr></tfoot></table></section>')

    # Anforderungen je Teilsystem
    a('<section aria-labelledby="h-liste"><h2 id="h-liste">Anforderungen je Teilsystem</h2>')
    je_ts: dict[str, list[dict]] = defaultdict(list)
    for anf in kat.anforderungen:
        je_ts[str(anf.get("teilsystem"))].append(anf)
    befunde_je = defaultdict(list)
    for b in befunde:
        befunde_je[b.objekt].append(b)
    vergeben: set[str] = set()
    for ts in kat.teilsysteme:
        eigene = je_ts.get(str(ts["kennung"]), [])
        a(f'<h3>{escape(str(ts["kennung"]))} · {escape(str(ts["name"]))} ({len(eigene)})</h3>'
          f'<p>{escape(str(ts.get("beschreibung", "")))}</p>')
        a(f'<table><caption>Anforderungen im Teilsystem {escape(str(ts["name"]))}</caption><thead><tr>'
          '<th scope="col">Kennung</th><th scope="col">Anforderung</th><th scope="col">Priorität</th>'
          '<th scope="col">Status</th><th scope="col">Fachprozess</th><th scope="col">Quelle</th></tr></thead><tbody>')
        for anf in eigene:
            k = str(anf.get("kennung"))
            fp = fp_index.get(anf.get("fachprozess"), {})
            q = q_index.get(anf.get("quelle"), {})
            fall = af_index.get(anf.get("anwendungsfall"), {})
            details = [f'<li>{escape(akzeptanz_text(x))}</li>' for x in anf.get("akzeptanz") or []]
            zusatz = [f'<p><strong>Begründung:</strong> {escape(str(anf.get("begruendung", "")))}</p>']
            if details:
                zusatz.append(f'<p><strong>Akzeptanzkriterien:</strong></p><ul>{"".join(details)}</ul>')
            if anf.get("messgroesse"):
                zusatz.append(f'<p><strong>Messgröße:</strong> {escape(messgroesse_text(anf))}</p>')
            if fall:
                zusatz.append(f'<p><strong>Anwendungsfall:</strong> {escape(str(anf.get("anwendungsfall")))} '
                              f'{escape(str(fall.get("name", "")))} · Prototyp: {escape(str(fall.get("prototyp", "")))}</p>')
            if anf.get("abhaengig_von"):
                zusatz.append(f'<p><strong>Hängt ab von:</strong> {escape(", ".join(anf["abhaengig_von"]))}</p>')
            for b in befunde_je.get(k, []):
                zusatz.append(f'<p class="schlecht-box"><strong>Befund {b.regel}:</strong> {escape(b.meldung)}</p>')
            prio = str(anf.get("prioritaet", ""))
            anker = "" if k in vergeben else f' id="a-{escape(_anker(k))}"'
            vergeben.add(k)
            a(f'<tr{anker}><td>{escape(k)}</td><td>{_begriffe_html(str(anf.get("text", "")), glossar)}'
              f'<details><summary>Details zu {escape(k)}</summary>{"".join(zusatz)}</details></td>'
              f'<td><span class="prio prio-{escape(prio)}">{escape(prio)}</span></td>'
              f'<td>{escape(str(anf.get("status", "")))}</td>'
              f'<td>{escape(str(anf.get("fachprozess", "")))} {escape(str(fp.get("name", "")))}</td>'
              f'<td>{escape(str(anf.get("quelle") or "fehlt"))} {escape(str(q.get("art", "")))}</td></tr>')
        a('</tbody></table>')
    a('</section>')

    # Quellen und Glossar
    a('<section aria-labelledby="h-quellen"><h2 id="h-quellen">Quellen</h2><table><caption>Quellen der '
      'Anforderungen</caption><thead><tr><th scope="col">Kennung</th><th scope="col">Art</th>'
      '<th scope="col">Titel</th><th scope="col">Datum</th></tr></thead><tbody>')
    for q in kat.quellen:
        a(f'<tr><td>{escape(str(q.get("kennung")))}</td><td>{escape(str(q.get("art", "")))}</td>'
          f'<td>{escape(str(q.get("titel", "")))}</td><td>{datum_de(str(q.get("datum", ""))) or "–"}</td></tr>')
    a('</tbody></table></section>')
    a('<section aria-labelledby="h-glossar"><h2 id="h-glossar">Glossar</h2><dl class="glossar">')
    for g in kat.glossar:
        a(f'<dt id="g-{escape(_anker(str(g.get("begriff"))))}">{escape(str(g.get("begriff")))}</dt>'
          f'<dd>{escape(str(g.get("definition", "")))}</dd>')
    a('</dl></section>')

    a(f'<footer>Erzeugt mit anforderungskatalog am {datum_de(datum)} · Beispiel mit erfundenen Daten · '
      'Prüfregeln angelehnt an ISO/IEC/IEEE 29148</footer></main></body></html>')
    return "".join(h)
