# Statusbericht Anforderungsanalyse

> **Beispiel mit erfundenen Daten.** Erzeugt mit `anforderungskatalog`; kein Bezug zu einer bestehenden Behörde.

**Projekt:** Anforderungsanalyse Genehmigungsverfahren (erfundenes Beispiel)  
**Berichtszeitraum:** 24.11.2026 bis 09.12.2026  
**Stand:** 09.12.2026 · Katalog Version 1.0

## Auf einen Blick

- 30 Anforderungen in 3 Teilsystemen, 8 Fachprozesse
- 12 von 30 freigegeben (40 %), davon 12 von 22 Muss-Anforderungen
- Qualitätsprüfung: 0 Befunde (0,00 je Anforderung)
- 3 offene Punkte, 2 Entscheidungen erbeten

## Fortschritt je Teilsystem

| Teilsystem | Entwurf | In Abstimmung | Abgestimmt | Freigegeben | Gesamt | freigegeben |
|---|---:|---:|---:|---:|---:|---:|
| GV Fachverfahren Genehmigung | 2 | 1 | 4 | 5 | 12 | 42 % |
| RD Referenzdatenbank Taxonomie und Schutzstatus | 1 | 2 | 2 | 4 | 9 | 44 % |
| PO Öffentliches Portal | 2 | 1 | 3 | 3 | 9 | 33 % |
| **Summe** | **5** | **4** | **9** | **12** | **30** | **40 %** |

Nach Priorität: Muss 22, Soll 5, Kann 3.

## Offene Punkte

| Nr. | Thema | Anforderungen | zuständig | fällig |
|---|---|---|---|---|
| OP-01 | Welche Pflichtprüfungen gelten je Zweckcode? | GV-006, GV-007 | Fachbereich | 16.12.2026 |
| OP-02 | Format der Tabellendatei für Änderungen der Anhänge festlegen | RD-005 | Fachredaktion | 18.12.2026 |
| OP-03 | Wer gibt Änderungen an Taxa frei, wenn nur eine Person der Fachredaktion anwesend ist? | RD-007 | Fachbereich | 08.01.2027 |

## Risiken

Wahrscheinlichkeit (W) und Auswirkung (A) je 1 = gering bis 3 = hoch; Risikowert = W × A (1–2 gering, 3–4 mittel, 6–9 hoch).

| Nr. | Risiko | W | A | W × A | Stufe | Maßnahme | Anforderungen |
|---|---|---:|---:|---:|---|---|---|
| R-02 | Die Anhänge ändern sich während der Analyse; Anforderungen zum Schutzstatus müssen nachgezogen werden. | 3 | 2 | 6 | hoch | Änderungen über Änderungsantrag mit Rückverfolgbarkeit erfassen (siehe AA-01). | RD-003, RD-004, PO-002 |
| R-03 | Workshop-Teilnehmende aus der Sachbearbeitung sind in der Antragsspitze im Januar nicht verfügbar. | 2 | 3 | 6 | hoch | Termine für Januar jetzt festlegen; offene Fragen schriftlich vorab senden. | – |
| R-01 | Fachbereich und IT-Betrieb einigen sich nicht rechtzeitig auf die Antwortzeiten. | 2 | 2 | 4 | mittel | Messwerte des Altverfahrens als Ausgangspunkt vorlegen; Entscheidung im Lenkungskreis. | RD-008, PO-007 |
| R-04 | Die Anforderungen des Altverfahrens sind teilweise nicht mehr gültig. | 1 | 2 | 2 | gering | Jede Bestandsanforderung im Workshop bestätigen lassen, bevor sie freigegeben wird. | GV-008, RD-006 |

## Entscheidungsbedarf

**E-01 · Soll der Online-Antrag (PO-005) schon in der ersten Ausbaustufe kommen?**  
Optionen: a) erste Ausbaustufe, b) zweite Ausbaustufe nach Einführung des Fachverfahrens  
Empfehlung: b), weil der Online-Antrag auf den Pflichtfeldern des Fachverfahrens aufbaut (GV-002, GV-003).  
Gremium: Lenkungskreis, erbeten bis 16.12.2026

**E-02 · Wird der deutsche Trivialname (RD-009) von „Kann“ auf „Soll“ angehoben?**  
Optionen: a) ja, b) nein  
Empfehlung: a), weil die Artensuche im Portal (PO-001) den deutschen Namen braucht.  
Gremium: Fachbereich, erbeten bis 08.01.2027
