# anforderungskatalog

**Prüft einen Anforderungskatalog automatisch auf Lücken und unklare Sätze, zeigt für jede Anforderung den Weg vom
Fachprozess über die Quelle bis zum Akzeptanzkriterium und gibt den Katalog als Tabelle für Excel und als ReqIF für
Anforderungswerkzeuge aus. Das läuft heute, mit einem Befehl, an einem erfundenen Beispiel aus dem internationalen
Artenschutz.**

Gemessen am 09.12.2026 ([Messprotokoll](ergebnisse/2026-12-09/messprotokoll.md)):

- **30 Beispielanforderungen, 11 Prüfregeln, 0 Befunde**
- **Fehlerbeispiel: 5 eingebaute Fehler, genau 5 Befunde**, kein Fehlalarm
- **28 Tests grün**, der ganze Lauf dauert 0,16 Sekunden

![Bericht zum Beispielkatalog: 30 Anforderungen, 8 Fachprozesse, 11 Prüfregeln, 0 Befunde, darunter die Rückverfolgbarkeitsmatrix Anforderung mal Fachprozess](medien/bericht-katalog.png)

<sub>Der HTML-Bericht zum Beispielkatalog vom 09.12.2026, oberer Teil. Alle Daten sind erfunden.</sub>

## Was Sie brauchen → läuft hier schon

| Was Sie brauchen | läuft hier schon |
|---|---|
| Anforderungen einheitlich und prüfbar formuliert | jede Anforderung als Satz nach Schablone („Das System muss …“), mit Priorität Muss/Soll/Kann, Begründung und Akzeptanzkriterium Gegeben–Wenn–Dann; nicht-funktionale mit Messgröße (etwa „≤ 2 s für 95 % der Suchen“) |
| Fehler finden, bevor sie teuer werden | 11 automatische Prüfregeln, angelehnt an die internationale Norm für Anforderungen: doppelte Kennung, fehlende Quelle, vage Wörter wie „schnell“ ohne Maß, Begriff nicht im Glossar, ungültige Querverweise, Lücken in der Rückverfolgbarkeit … ([alle Regeln](#die-11-prüfregeln)) |
| Die Prüfung findet, was sie finden soll | Fehlerbeispiel mit 5 eingebauten Fehlern: 5 Befunde, alle richtig, keiner zu viel ([Prüfprotokoll](muster/pruefprotokoll.md), 09.12.2026) |
| Rückverfolgbarkeit ohne Lücke | Matrix Anforderung × Fachprozess mit Quelle und Zahl der Kriterien; ein Fachprozess ohne Anforderung erscheint rot als Lücke |
| Änderungen nach der Freigabe sauber steuern | der [Änderungsantrag](muster/aenderungsantrag.md) berechnet die betroffenen Anforderungen aus der Rückverfolgbarkeit: im Beispiel 5 betroffen, 2 davon schon freigegeben und neu freizugeben |
| Übergabe in Ihr Anforderungswerkzeug | ReqIF 1.2 (das Austauschformat, das Anforderungswerkzeuge einlesen) mit 30 von 30 Anforderungen, Abhängigkeiten als Beziehungen, 0 Strukturfehler; CSV mit 30 Zeilen für Excel oder ein Ticketwerkzeug (09.12.2026) |
| Berichte für Fachbereich und Lenkungskreis | aus denselben Daten: [Statusbericht](muster/statusbericht.md) mit Fortschritt je Teilsystem, Risiken (Wahrscheinlichkeit × Auswirkung) und Entscheidungsbedarf, [Prüfprotokoll](muster/pruefprotokoll.md), [Änderungsantrag](muster/aenderungsantrag.md) |
| Barrierearmer Bericht | eine HTML-Datei ohne Nachladen aus dem Netz, saubere Überschriftenfolge, Tabellen mit Kopfzellen, Bedeutung nie nur über Farbe; kleinster Farbkontrast 5,8 : 1 (nachgerechnet aus den Farben in `bericht_html.py`, #1e6b35 auf #e8f4ec, gefordert 4,5 : 1) |
| Geprüfte Qualität | 28 automatische Tests grün, Tests allein 0,14 s (09.12.2026, [Testausgabe](ergebnisse/2026-12-09/tests.txt)) |
| Offen und übergabefähig | Quellcode unter AGPL-3.0-only, Python, Daten als lesbare YAML-Dateien, Dokumentation auf Deutsch |

## In zwei Minuten selbst prüfen

1. **Lesen, was herauskommt:** das [Prüfprotokoll des Fehlerbeispiels](muster/pruefprotokoll.md), der
   [Statusbericht](muster/statusbericht.md) und der [Änderungsantrag](muster/aenderungsantrag.md). Den HTML-Bericht
   ([Beispielkatalog](ergebnisse/2026-12-09/bericht.html), [Fehlerbeispiel](ergebnisse/2026-12-09/mit_fehlern/bericht.html))
   herunterladen (auf GitHub „Download raw file“) und im Browser öffnen.
2. **Selbst laufen lassen** (Python 3.12 oder neuer):
   ```bash
   git clone https://github.com/panoherbe/anforderungskatalog.git
   cd anforderungskatalog
   python3 -m pip install pyyaml
   make pruefen
   ```
   Das führt die Tests aus, prüft beide Kataloge, schreibt CSV, ReqIF, Bericht und Muster nach
   `ergebnisse/<Datum>/` und zeigt das Messprotokoll.
3. **Selbst einen Fehler einbauen:** in `katalog/katalog.yaml` bei einer funktionalen Anforderung, etwa GV-001, ein „schnell“ in den Text
   schreiben, dann `python3 -m anforderungskatalog pruefen katalog/katalog.yaml`. Die Prüfung meldet die Stelle.

## So sieht es aus

<table>
<tr>
<td width="50%" valign="top"><img src="medien/bericht-fehler.png" alt="Bericht zum Fehlerbeispiel: 5 Befunde in einer Tabelle mit Eintrag, Regel und Befund, darunter die Rückverfolgbarkeitsmatrix"><br><sub>Bericht zum Fehlerbeispiel: Jeder Befund nennt die Anforderung, die Regel und was fehlt. Der Fachprozess FP-03 ohne Anforderung ist eine Lücke in der Rückverfolgbarkeit.</sub></td>
<td width="50%" valign="top"><img src="medien/bericht-katalog.png" alt="Bericht zum Beispielkatalog ohne Befunde mit Rückverfolgbarkeitsmatrix"><br><sub>Beispielkatalog ohne Befunde: Jede der 30 Anforderungen hängt an genau einem Fachprozess, einer Quelle und mindestens einem Akzeptanzkriterium.</sub></td>
</tr>
</table>

## Was der Prototyp noch nicht ist

Ein Prototyp, gebaut, um zu zeigen, wie Anforderungen nachvollziehbar erhoben, geprüft und übergeben werden.

| Heute noch nicht enthalten | Was ein Auftrag ergänzen würde |
|---|---|
| Echte Fachinhalte: Verfahren, Workshops, Protokolle und Personen sind erfunden | Erhebung mit Ihrem Fachbereich, Ihre Prozessmodelle und Quellen |
| Mehrbenutzerbetrieb, Rechte, Freigabe-Workflow | bleibt im Anforderungswerkzeug Ihres Hauses; der Katalog geht per ReqIF oder CSV dorthin |
| Kein Ersatz für ein Anforderungswerkzeug | Prüfregeln und Berichte ergänzen das Werkzeug, etwa als Qualitätsprüfung vor jeder Freigabe |
| Prüfung gegen das offizielle ReqIF-Schema der OMG; Import in ein bestimmtes Werkzeug | Abgleich mit Ihrem Werkzeug und seinem Import, Attributnamen nach Ihrer Vorgabe |
| BPMN-Modelle selbst; der Katalog nennt nur die Namen der Fachprozesse | Abgleich mit den Prozessnamen in Ihren BPMN-Dateien |
| Die Barrierefreiheit des Berichts ist gestaltet und der Kontrast nachgerechnet, aber nicht mit einem Prüfwerkzeug gemessen | Prüfung nach BITV 2.0, wenn der Bericht veröffentlicht wird |

## Lizenz

AGPL-3.0-only ([LICENSE](LICENSE)) ab Commit `7c7b63d`; die drei Commits davor nannten in `pyproject.toml` noch „AGPL-3.0-or-later“. Auftraggeber erhalten im Auftrag die vertraglich vereinbarte Lizenz.

## Kontakt

Panagiotis Herbe · [panoherbe.com](https://panoherbe.com)

---

## Für Ihre IT: Technik im Detail

### Aufbau

```
katalog/katalog.yaml        Beispielkatalog: Teilsysteme, Fachprozesse, Quellen, Glossar, Anwendungsfälle, Anforderungen
katalog/projekt.yaml        offene Punkte, Risiken, Entscheidungsbedarf, Änderungsanträge (für die Muster)
beispiele/mit_fehlern.yaml  kleiner Katalog mit 5 absichtlich eingebauten Fehlern (im Kopf der Datei beschrieben)
anforderungskatalog/        Python-Paket: modell, regeln, export_csv, export_reqif, bericht_html, dokumente, cli
tests/                      28 Tests (unittest)
ergebnisse/<Datum>/         Ergebnisse eines Laufs: CSV, ReqIF, HTML, Protokolle, lauf.json, messprotokoll.md, tests.txt
muster/                     Statusbericht, Prüfprotokoll (Fehlerbeispiel), Änderungsantrag aus dem letzten Lauf
```

Abhängigkeiten: Python ≥ 3.12 und PyYAML. Sonst nur die Standardbibliothek.

### Befehle

```bash
make pruefen                                              # alles: Tests, Prüfung, Exporte, Bericht, Muster
make test                                                 # nur die Tests
make bilder                                               # Bildschirmfotos der Berichte (headless Chrome, macOS-Pfad)
python3 -m anforderungskatalog pruefen KATALOG.yaml       # Prüfprotokoll; Exit-Code 1 bei Befunden
python3 -m anforderungskatalog export KATALOG.yaml --ziel ORDNER   # KATALOG.csv und KATALOG.reqif
python3 -m anforderungskatalog bericht KATALOG.yaml --ziel bericht.html
```

`pruefen` eignet sich als Schritt in einer CI-Pipeline: Ein Katalog mit Befunden lässt den Schritt scheitern.

### Eine Anforderung

```yaml
- kennung: PO-007
  teilsystem: PO
  typ: nicht-funktional
  text: Das Portal muss Suchergebnisse innerhalb der vereinbarten Antwortzeit anzeigen.
  prioritaet: Muss                 # Muss | Soll | Kann, passend zum Modalverb im Text
  status: Abgestimmt               # Entwurf | In Abstimmung | Abgestimmt | Freigegeben
  fachprozess: FP-07               # Name im BPMN-Modell: „Schutzstatus nachschlagen“
  quelle: Q-08                     # Workshop-Protokoll, Bestandsanforderung, Gesetz, Interview …
  begruendung: Die Artensuche ist die meistgenutzte Seite des Portals.
  anwendungsfall: AF-04            # mit Bildschirm im Klickprototyp
  abhaengig_von: [RD-008]
  messgroesse:
    groesse: Antwortzeit vom Absenden der Suche bis zur Ergebnisliste
    wert: "≤ 2"
    einheit: s
    messverfahren: Lasttest mit 50 gleichzeitigen Nutzenden über 15 Minuten, 95. Perzentil
  akzeptanz:
    - gegeben: ein Lasttest mit 50 gleichzeitigen Nutzenden über 15 Minuten
      wenn: das 95. Perzentil der Antwortzeit ausgewertet wird
      dann: liegt es bei höchstens 2 s
```

Im Text verweist `[Begriff]` auf das Glossar, `[Antrag|Antrags]` zeigt die Beugung an. In CSV und ReqIF steht der
Text ohne Klammern, im HTML-Bericht als Verweis auf die Definition.

### Die 11 Prüfregeln

| Regel | Prüft | Merkmal nach ISO/IEC/IEEE 29148 |
|---|---|---|
| R01 Kennung eindeutig | jede Kennung und jeder Glossarbegriff genau einmal | eindeutig |
| R02 Kennung nach Schema | Anforderung `<Teilsystem>-NNN`, `FP-NN`, `Q-NN`, `AF-NN` | eindeutig |
| R03 Pflichtfelder | Text, Teilsystem, Typ, Priorität, Status, Fachprozess, Quelle, Begründung; nur zulässige Werte | vollständig |
| R04 Akzeptanzkriterium | mindestens eins, jedes mit Gegeben, Wenn und Dann | prüfbar |
| R05 Satzschablone | „<System> muss/soll/kann …“, Modalverb passend zur Priorität | eindeutig |
| R06 Vage Wörter ohne Maß | „schnell“, „benutzerfreundlich“, „einfach“, „zeitnah“, „möglichst“ … nur mit Messgröße | prüfbar |
| R07 Glossar | jeder markierte Begriff mit Definition im Glossar | eindeutig |
| R08 Querverweise | Teilsystem, Fachprozess, Quelle, Anwendungsfall, Abhängigkeiten existieren | konsistent |
| R09 Rückverfolgbarkeit | jeder Fachprozess und jeder Anwendungsfall hat mindestens eine Anforderung | rückverfolgbar |
| R10 Messgröße | nicht-funktionale Anforderungen mit Größe, Wert, Einheit und Messverfahren | prüfbar |
| R11 Eine Aussage | ein Satz, ein Modalverb je Anforderung | einzeln |

Jede Regel hat einen eigenen Test, der genau einen Fehler in eine Kopie des sauberen Katalogs einbaut und genau
einen Befund dieser Regel erwartet (`tests/test_regeln.py`).

### ReqIF

`katalog.reqif` folgt dem Aufbau der OMG-Spezifikation ReqIF 1.2 (Namensraum
`http://www.omg.org/spec/ReqIF/20110401/reqif.xsd`): `REQ-IF-HEADER`, dann in `CORE-CONTENT` die Teile `DATATYPES`
(Text, Aufzählung Priorität), `SPEC-TYPES` (Anforderung, Überschrift, Beziehung „hängt ab von“), `SPEC-OBJECTS`,
`SPEC-RELATIONS` und `SPECIFICATIONS` mit einer Gliederung je Teilsystem. Attribute je Anforderung: Kennung
(`ReqIF.ForeignID`), Text (`ReqIF.Text`), Priorität, Fachprozess, Quelle, Akzeptanzkriterium, Begründung, Status,
Messgröße. `export_reqif.pruefen` kontrolliert Wohlgeformtheit, Pflichtteile, die Reihenfolge der Kindelemente nach
dem Schema, eindeutige `IDENTIFIER` und dass jede `…-REF` auf ein vorhandenes Element des richtigen Typs zeigt.
Gegen die XSD-Datei der OMG ist der Export noch nicht validiert.

### Messweg

`make pruefen` schreibt `ergebnisse/<Datum>/lauf.json` und `messprotokoll.md`: Zahlen aus dem Lauf selbst, Laufzeiten
mit `time.perf_counter`, Datum in deutscher Zeit. Gemessen am 09.12.2026 auf einem Mac mit Python 3.12.7
([Messprotokoll](ergebnisse/2026-12-09/messprotokoll.md), [lauf.json](ergebnisse/2026-12-09/lauf.json)).

### Daten

Alle Inhalte des Beispiels sind erfunden. Öffentlich sind nur allgemeine Begriffe des Artenschutzes
(CITES-Anhänge, Herkunfts- und Zweckcode) und die genannten Rechtsquellen (Washingtoner Artenschutzübereinkommen,
EU-Artenschutzverordnung, BITV 2.0); aus ihnen ist nichts zitiert.
