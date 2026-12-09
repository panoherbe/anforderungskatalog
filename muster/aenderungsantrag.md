# Änderungsantrag AA-01: Schutzstatus zusätzlich mit Fundstelle der Rechtsgrundlage führen

> **Beispiel mit erfundenen Daten.** Erzeugt mit `anforderungskatalog`; kein Bezug zu einer bestehenden Behörde.

| Feld | Angabe |
|---|---|
| Nummer | AA-01 |
| Datum | 09.12.2026 |
| Antragsteller | Fachredaktion |
| Katalog | Version 1.0, Stand 09.12.2026 |

## Anlass

Im Workshop „Referenzdaten“ wurde nach der Freigabe festgestellt, dass für Widerspruchsverfahren zu jedem Schutzstatus die Fundstelle der geänderten Anhangsfassung nachgewiesen werden muss.

## Gewünschte Änderung

Der Schutzstatus wird um das Feld „Fundstelle“ ergänzt (Amtsblatt und Datum der Anhangsfassung). Prüfung und Portal zeigen die Fundstelle mit an.

## Betroffene Anforderungen

Berechnet aus der Rückverfolgbarkeit, ausgehend von: Fachprozess FP-06 „Schutzstatus aktualisieren“; Glossarbegriff „Schutzstatus“. Dazu alle Anforderungen, die davon abhängen (`abhaengig_von`, auch über mehrere Stufen).

| Anforderung | Text | Status | Fachprozess | betroffen |
|---|---|---|---|---|
| GV-004 | Das System muss bei der Prüfung den Schutzstatus jeder beantragten Art zum Eingangsdatum des Antrags anzeigen. | Abgestimmt | FP-02 | über Glossarbegriff „Schutzstatus“ |
| RD-003 | Die Referenzdatenbank muss den Schutzstatus eines Taxons mit Gültigkeitsbeginn und Gültigkeitsende historisch führen. | Freigegeben | FP-06 | über Fachprozess FP-06 |
| RD-004 | Die Referenzdatenbank muss für jedes Taxon den CITES-Anhang und den EU-Anhang getrennt speichern. | Abgestimmt | FP-06 | über Fachprozess FP-06 |
| RD-005 | Die Referenzdatenbank soll eine Änderung der Anhänge aus einer Tabellendatei einlesen und vor der Übernahme jede Abweichung zum Bestand anzeigen. | In Abstimmung | FP-06 | über Fachprozess FP-06 |
| PO-002 | Das Portal muss zu jeder gefundenen Art den aktuellen Schutzstatus mit CITES-Anhang, EU-Anhang und Gültigkeitsbeginn anzeigen. | Freigegeben | FP-07 | über Glossarbegriff „Schutzstatus“ |

## Auswirkung

- 5 Anforderungen betroffen, in den Teilsystemen GV, PO, RD und den Fachprozessen FP-02, FP-06, FP-07
- davon 2 bereits freigegeben (RD-003, PO-002): diese brauchen nach der Änderung eine erneute Freigabe
- 5 Akzeptanzkriterien sind zu prüfen und gegebenenfalls anzupassen
- Aufwand: 3 Personentage Analyse und Abstimmung, Umsetzung nach Schätzung des Auftragnehmers

## Empfehlung

Annehmen; ohne Fundstelle ist die Auskunft im Widerspruchsverfahren nicht belegbar.

## Entscheidung

| | |
|---|---|
| Entscheidung | ☐ angenommen ☐ abgelehnt ☐ zurückgestellt |
| Gremium, Datum | |
| Auflagen | |
