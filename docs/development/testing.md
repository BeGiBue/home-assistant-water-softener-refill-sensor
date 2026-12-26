# Prüfungen und unabhängige Reviews

Ergänzt die [Projektregeln](../../AGENTS.md).

| Ebene | Befehl | Zweck |
|---|---|---|
| Rechenlogik | `python3 -m unittest discover -s tests -v` | Zählen, Salzbestand, Zeitfenster, Übersetzungen. Läuft ohne Home Assistant |
| Echtes Home Assistant | `pip install -r requirements_test.txt`, dann `python3 -m pytest` | maßgeblich für die Anbindung |
| Echte Anlage des Inhabers | nur durch den Inhaber oder mit seiner Zustimmung | – |

`tests/test_integration_smoke.py` nutzt Attrappen (`tests/ha_stubs.py`). Sie prüfen den eigenen Ablauf, nicht die echte Schnittstelle, und liefern nur Module aus `ALLOWED_MODULES`. Ein neues Modul von Home Assistant dort bewusst ergänzen. Bei Änderungen an der Anbindung (Importe, Basisklassen, Signaturen, Formulare) einen Test in `tests_ha/` ergänzen.

Simulation und echte Anlage getrennt ausweisen. Fehlende Prüfungen mit Grund und verbleibendem Risiko nennen.

Auf GitHub prüft „Validate“ jeden Pull Request: Hassfest, HACS, die Rechenlogik und die Tests mit der ältesten und einer neueren Version von Home Assistant (siehe `validate.yml`).

## Zwei getrennte Beurteilungen

Zwei verschiedene, an der Umsetzung unbeteiligte Prüfer beurteilen denselben Stand unabhängig voneinander. Jeder erstellt einen eigenen verständlichen Bericht.

1. Technisch: Code-Qualität, Zuverlässigkeit, Sicherheit, Datenerhalt, Ressourcenverbrauch und unnötiger Aufwand.
2. Funktional: vereinbarte Anforderungen, Alltagstauglichkeit und bisherige Bedienung anhand konkreter Abläufe.

Je Bericht geprüften Stand, Umfang, Befunde, praktische Folgen, offene Punkte und eine begründete Empfehlung nennen.

- 🟢 Freigabe empfohlen
- 🟡 Freigabe mit bekannten Einschränkungen möglich
- 🔴 Nacharbeit erforderlich

Prüfer bewerten jeden Befund nach der [Regel für relevante Fehler](../../AGENTS.md#nur-relevante-fehler-beheben). Fehlende Reviews als offen kennzeichnen. Die endgültige Freigabe liegt ausschließlich beim Projektinhaber.
