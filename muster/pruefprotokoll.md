# Prüfprotokoll: Beispielkatalog mit eingebauten Fehlern

> **Beispiel mit erfundenen Daten.** Erzeugt mit `anforderungskatalog`; kein Bezug zu einer bestehenden Behörde.

Katalog `beispiele/mit_fehlern.yaml`, Version 0.3, Stand 09.12.2026 · geprüft am 09.12.2026

## Ergebnis

| Kennzahl | Wert |
|---|---|
| Anforderungen | 6 |
| Prüfregeln | 11 |
| Befunde | 5 |
| **Befunde je Anforderung** | **0,83** |

5 Befunde. Jeder Befund nennt die Anforderung oder den Eintrag und was fehlt.

## Prüfregeln

Angelehnt an die Qualitätsmerkmale guter Anforderungen in ISO/IEC/IEEE 29148.

| Regel | Was geprüft wird | Merkmal | Befunde |
|---|---|---|---|
| R01 Kennung eindeutig | Jede Kennung und jeder Glossarbegriff kommt genau einmal vor. | eindeutig | 1 |
| R02 Kennung nach Schema | Anforderung <Teilsystem>-NNN, Fachprozess FP-NN, Quelle Q-NN, Anwendungsfall AF-NN. | eindeutig | 0 |
| R03 Pflichtfelder vorhanden | Text, Teilsystem, Typ, Priorität (Muss/Soll/Kann), Status, Fachprozess, Quelle und Begründung sind ausgefüllt und zulässig. | vollständig | 1 |
| R04 Akzeptanzkriterium vorhanden | Mindestens ein Kriterium, jedes mit Gegeben, Wenn und Dann. | prüfbar | 0 |
| R05 Satzschablone | „<System> muss\|soll\|kann …“, Modalverb passend zur Priorität. | eindeutig | 0 |
| R06 Keine vagen Wörter ohne Maß | „schnell“, „benutzerfreundlich“, „einfach“ … nur mit Messgröße. | prüfbar | 1 |
| R07 Glossarbegriffe definiert | Jeder markierte Begriff steht mit Definition im Glossar. | eindeutig | 1 |
| R08 Querverweise gültig | Teilsystem, Fachprozess, Quelle, Anwendungsfall und Abhängigkeiten verweisen auf vorhandene Einträge. | konsistent | 0 |
| R09 Rückverfolgbarkeit ohne Lücke | Jeder Fachprozess und jeder Anwendungsfall hat mindestens eine Anforderung. | rückverfolgbar | 1 |
| R10 Messgröße bei nicht-funktionalen Anforderungen | Größe, Wert, Einheit und Messverfahren. | prüfbar | 0 |
| R11 Eine Aussage je Anforderung | Ein Satz, ein Modalverb. | einzeln | 0 |

## Befunde je Anforderung

| Eintrag | Anforderung | Regel | Befund |
|---|---|---|---|
| FP-03 | – | R09 | Fachprozess ohne Anforderung: Lücke in der Rückverfolgbarkeit. |
| GV-002 | Das System muss für jede Art im Antrag einen Herkunftscode verlangen. | R01 | Anforderung: Kennung 2-mal vergeben. |
| GV-003 | Das System muss jede Änderung an einem Vorgang mit Zeitpunkt und Person speichern. | R03 | Pflichtfeld fehlt: Quelle. |
| GV-004 | Das System muss den Antrag schnell und benutzerfreundlich anzeigen. | R06 | Vage ohne Maß: „benutzerfreundlich“, „schnell“. Messgröße oder Zahl ergänzen. |
| GV-005 | Das System muss zu jedem Antrag eine Vorerwerbsbescheinigung als Anlage annehmen. | R07 | Begriff nicht im Glossar: „Vorerwerbsbescheinigung“. |
