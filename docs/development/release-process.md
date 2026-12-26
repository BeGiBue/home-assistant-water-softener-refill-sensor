# Freigabe und Veröffentlichung

Ergänzt die [Projektregeln](../../AGENTS.md).

1. Aufgabe als Issue erfassen. Umsetzung erst nach ausdrücklicher Freigabe des Inhabers.
2. Eigenen Arbeitszweig von `main` anlegen, umsetzen, Texte angleichen und Beschlüsse in DECISIONS.md festhalten.
3. Nach dem [Prüfplan](testing.md) prüfen, Pull Request mit [Abschlussbericht](../../.github/pull_request_template.md) anlegen und zwei unabhängige Reviews zum selben Stand einholen.
4. Zusammenführen nur mit ausdrücklicher Zustimmung des Inhabers. Version und Veröffentlichung brauchen jeweils eine eigene Zustimmung.

Änderungen ohne neue Version stehen im CHANGELOG unter „Unveröffentlicht“. Auf `main` verändern sie nichts bei den Nutzern, denn HACS verteilt nur Releases.

## Ablauf einer Veröffentlichung

1. `version` in `manifest.json` erhöhen: letzte Stelle für Fehlerbehebungen, mittlere für neue Funktionen.
2. In `CHANGELOG.md` aus „Unveröffentlicht“ den Abschnitt `## X.Y.Z` machen. Daraus entsteht der Text des Releases. Fehlt er, bricht der Ablauf ab.
3. README abgleichen, alle Tests ausführen, Pull Request und Reviews wie oben.
4. **Das Zusammenführen einer neuen Version veröffentlicht sie.** Nach bestandenem „Validate“ legt `release.yml` Tag `vX.Y.Z` und Release an. Ein vorhandenes Release bleibt unverändert.
5. Release-Seite prüfen und erledigte Issues schließen.
