# Entscheidungen zum Water Softener Refill Sensor

Die Einträge sind Vorgaben. Ob sie umgesetzt sind, zeigt der Code. Status: **gültig**, **in Prüfung** (vom Agent vorgeschlagen, Freigabe offen), **ersetzt**, **aufgehoben**.

| Datum | Fragestellung | Entscheidung | Auswirkung | Entscheider | Status |
|---|---|---|---|---|---|
| 26.12.2026 | Entwicklungsregeln | Regeln von SkyRC MC3000 übernehmen, vorhandene Regeln überführen | [AGENTS.md](AGENTS.md) und `docs/development/` ersetzen die alte `CLAUDE.md` | Projektinhaber | gültig |
| 26.12.2026 | Wo wird entwickelt? | Öffentlich in diesem Repository | Issues, Vorschläge und Beschlüsse sind sichtbar. HACS verteilt weiter nur Releases | Projektinhaber | gültig |
| 26.12.2026 | Umfang nach der Codeprüfung | Paket 1: Regeln und Fehler. Paket 2: Veröffentlichungsablauf absichern, doppelte Tests abbauen | Jede Veröffentlichung wird einzeln freigegeben | Projektinhaber | gültig |
| 26.12.2026 | Fester Abstand von 7 Tagen (Nutzerwunsch #14) | Einstellbar von 1 bis 99 Tagen, Standard 7, mit 0 abschaltbar | Bestehende Einrichtungen behalten 7 Tage. Bei der nächsten Veröffentlichung in #14 antworten und das Issue schließen | Projektinhaber | gültig |

## Fortschreibung

Für jeden neuen wesentlichen Beschluss eine Zeile ergänzen. Bei Änderungen frühere Einträge erhalten und den Status aktualisieren.
