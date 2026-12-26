# Aufbau und Regeln für den Code

Ergänzt die [Projektregeln](../../AGENTS.md).

Die Integration zählt die Regenerationen einer Enthärtungsanlage über den Wasserzähler und rechnet den Salzbestand mit. Die Karte `BeGiBue/home-assistant-boiler-room-scheme-card` nutzt ihre Entitäten (Tafel „Enthärtungsanlage“, Felder `softener_regeneration` und `softener_salt`).

## Dateien in `custom_components/water_softener_refill_sensor/`

| Datei | Zweck |
|---|---|
| `logic.py` | **Reine Logik ohne Home-Assistant-Importe**: Zeitfenster, Erkennung, Salzbestand, (De-)Serialisierung |
| `manager.py` | Verbindet die Logik mit Home Assistant: Zähler beobachten, Zeitplan, Speicher, Meldung, Koordinator. Meldungstexte stehen unter `issues` in den Übersetzungen, Log-Meldungen sind englisch |
| `__init__.py` | Setup/Unload/Remove des Eintrags, Dienste (`refill`, `set_salt_stock`, `add_regeneration`, `set_last_regeneration`, `set_regenerations_since_refill`) |
| `config_flow.py` | Einrichtung und Optionen (Selektoren, Validierung) |
| `entity.py`, `sensor.py`, `binary_sensor.py`, `button.py`, `number.py`, `datetime.py` | Entitäten (`number.py`: Eingabe der Nachfüllmenge für die Taste und Korrektur „Regenerationen seit Nachfüllen“; `datetime.py`: Korrektur „Letzte Regeneration“; Koordinator-Entitäten, `has_entity_name`, Namen über `translation_key`) |
| `services.yaml`, `translations/{de,en}.json` | Dienstbeschreibung, Texte; **de und en immer gemeinsam pflegen** |
| `const.py` | Schlüssel und Standardwerte der Optionen |
| `manifest.json` | Metadaten; `version` ist die Versionsnummer des Releases |

## Regeln

- Nutze bevorzugt vorhandene Funktionen von Home Assistant. Halte eigenen Code und Abhängigkeiten gering. Neue Abhängigkeiten vorab abstimmen.
- Fachlogik (Zählen, Bestand, Zeitfenster) gehört nach `logic.py`, ohne Importe aus Home Assistant, und bekommt Tests in `tests/test_logic.py`.
- Das Speicherformat (`Store`, Version 1) nicht brechen. Neue Felder in `State` und `from_dict` bekommen einen Standardwert.
- Neue Option: `const.py` (Schlüssel und Standard), `config_flow.py` (Schema, Prüfung), `manager.py` (`settings_from_entry`), beide Übersetzungen und `README.md`.
- Neue Entität: Beschreibung in `sensor.py` oder eigene Plattform, Name in beiden Übersetzungen, Eintrag in der Tabelle der `README.md`.
- Die Mindestversion von Home Assistant steht in `hacs.json`. Der Zugriff auf `config_entry` im Optionsfluss braucht mindestens 2024.11.
- Fehler der Dienste als `ServiceValidationError` mit `translation_key` (Texte unter `exceptions`, Hilfsfunktion `service_error`). Meldungstexte stehen unter `issues`. Log-Meldungen sind englisch.

## Zeitfenster

Diese Regeln stehen in `logic.py` fest. Bitte nicht „reparieren“:

- Erfasst wird vom Fensterbeginn bis **Fensterende + 1 Minute** (= Auswertezeitpunkt), damit verspätet gemeldete
  Zählerwerte noch zählen. Ein Wert genau zum Auswertezeitpunkt zählt nicht mehr.
- Fenster in Anlagenzeit: Die Anlage stellt ihre Uhr nicht selbst um. Die Option „Uhr der Anlage“ (`clock_mode`)
  bestimmt die Uhr, nach der das Fenster gilt: `standard` (Standard, auch für Einrichtungen ohne die Option: bleibt
  auf Winterzeit, fester Versatz, Umstellungsnächte kein Sonderfall), `dst` (bleibt auf Sommerzeit) oder `manual`
  (wird nach der Umstellungsnacht von Hand umgestellt: Beginn in Ortszeit, März 03–04 MESZ, Oktober erste
  02-Uhr-Stunde). Länge = Ende − Beginn in echten Stunden, alle Vergleiche in UTC, „Tag“ des Fensters = Datum der
  Anlagenuhr. Der Manager plant die Auswertung mit `async_track_point_in_utc_time`.
- Lücken (Zähler nicht verfügbar, Neustart) zählen nur, wenn der letzte Wert im selben Fenster lag (`bridge_gap`);
  nach ungültigen Werten oder Einheitenproblemen wird immer nur ein Bezugswert gesetzt.
- Einheiten des Wasserzählers rechnet nur der Manager um (`VolumeConverter`); `logic.py` bleibt ohne HA-Importe.
