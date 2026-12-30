<p align="center">
  <img src="https://raw.githubusercontent.com/BeGiBue/home-assistant-water-softener-refill-sensor/main/docs/assets/logo-160.png?v=2" alt="Water Softener Refill Sensor" width="160">
</p>

# Water Softener Refill Sensor

**English** | [Deutsch](https://github.com/BeGiBue/home-assistant-water-softener-refill-sensor#deutsch)

## English

Home Assistant integration that counts how often a water softener has regenerated and tracks the salt stock. It notifies you when salt needs to be refilled. It complements the [Boiler Room Scheme Card](https://github.com/BeGiBue/home-assistant-boiler-room-scheme-card) but also works without it.

<img src="https://raw.githubusercontent.com/BeGiBue/home-assistant-water-softener-refill-sensor/main/docs/assets/water-softener-refill-device-800-light.png" width="800" alt="Refill salt: device page, 800 px, light theme">

The integration follows the language of Home Assistant: English, French, German, Italian, Portuguese, Spanish or Ukrainian. Regional variants of Portuguese and Spanish use the European texts. Any other language shows English.

### How it works

- **Detecting a regeneration:** the softener regenerates at night (e.g. 2–3 am) and uses water. The integration watches the water meter (cumulative reading). If more than the threshold (default 45 litres) is used within the time window, that counts as one regeneration. Evaluation happens one minute after the window ends, so late meter updates still count. The window follows the softener clock. That clock does not switch to daylight saving time by itself (see setting "Softener clock"). A short meter outage or a Home Assistant restart inside the window does not lose the water used meanwhile.
- **Calculating the salt stock:** you enter how many kilograms the brine tank holds and how much one regeneration uses. Each detected regeneration reduces the calculated stock.
- **Warning:** when the remaining stock reaches the warning level (default 3 regenerations), a notification appears. It stays until you confirm the refill with the amount in kg. Enter the amount under "Salt amount refilled" and press "Salt refilled" or call `water_softener_refill_sensor.refill` with `kg`. If the tank is completely full, the "Tank full" button is enough.

### Softener behaviour (Aqmos R2D2-32)

- Regenerates at night after its capacity is used, by default between 2 and 3 am. A regeneration usually uses 52–53 litres, so the default threshold of 45 litres detects it reliably.
- Also regenerates at the latest 7 days after the last regeneration (hygiene), even without water use. For softeners with a different interval, change "Regeneration at the latest after"; 0 turns the check off. The integration shows "Next regeneration at the latest". If no regeneration is detected on that day (e.g. the water meter failed), "Regeneration overdue" appears. Add the missing regeneration with `water_softener_refill_sensor.add_regeneration`. If no regeneration is detected within this interval after setup, "Regeneration overdue" also turns on and a notice asks you to check the settings.
- The tank nominally holds 25 kg of salt. Only about 17 kg of it can actually be used, so the default brine tank capacity is 17 kg. One regeneration uses 1.28 kg. Partial refills are added to the stock. "Regenerations since refill" resets to 0 only when the tank is full.

### Installation

1. Open the integration in the Marketplace and install it:

   [![Open in the Marketplace](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=BeGiBue&repository=home-assistant-water-softener-refill-sensor&category=integration)

   Without the button: go to Settings → Marketplace and search for "Water Softener Refill Sensor". Before Home Assistant 2026.11 the same button opens HACS.
2. Restart Home Assistant if the Marketplace asks for it under Repairs.
3. Add the integration and fill in the fields under Setup:

   [![Add integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=water_softener_refill_sensor)

### Setup

*Settings → Devices & services → Add integration → "Water Softener Refill Sensor".*

| Field | Meaning | Default |
|---|---|---|
| Name | Device name | Water softener |
| Water meter (total reading) | Sensor with the cumulative reading in a volume unit: L, mL, m³, gal, ft³, CCF (e.g. the Energy dashboard sensor). It should report every few minutes: with hourly readings, water used before the window counts as well | – |
| Brine tank capacity | kg of salt the tank holds | 17 kg |
| Salt used per regeneration | kg of salt per regeneration | 1.28 kg |
| Current salt stock | Setup only, optional. Empty = tank full | – |
| Water use threshold | Use within the window above which a regeneration counts | 45 litres |
| Time window from / to | Regeneration time by the softener clock (full hours, end after start, not across midnight) | 2 to 3 am |
| Softener clock | The softener does not change its clock by itself: **stays on standard (winter) time** (window is one hour later in local time during summer), **stays on daylight saving time**, or **adjusted by hand** after the time change | Standard time |
| Warn at remaining stock of | Remaining regenerations at which the notification appears | 3 |
| Regeneration at the latest after | Maximum number of days between two regenerations (1 to 99). 0 = do not check, no "Regeneration overdue" | 7 |

All values except name and initial stock can be changed later with **Configure**. **Starting mid-fill:** after setup, set "Correct last regeneration" and "Correct regenerations since refill" on the device. Leave "Current salt stock" empty in that case, otherwise the salt is deducted twice.

### Entities

| Entity | Description |
|---|---|
| Regenerations total | All detected regenerations |
| Regenerations since refill | Since the last fill to full |
| Salt stock / Salt level | Calculated stock in kg / in percent |
| Remaining regenerations | How many regenerations the salt still lasts |
| Last regeneration | Time of the last detected or manually set regeneration (attribute `history`: last 10) |
| Next regeneration at the latest | Set number of days (default 7) after the last regeneration, at the start of the time window; unknown if the check is off |
| Last refill / Water use in time window | Diagnostics |
| Refill salt / Regeneration overdue | Problem binary sensors |
| Salt amount refilled | Number input in kg, back to 0 after confirming |
| Salt refilled / Tank full | Buttons to confirm a refill with the entered amount / set the stock to full |
| Correct last regeneration / Correct regenerations since refill | Inputs for manual corrections |

### Services

| Service | Purpose |
|---|---|
| `water_softener_refill_sensor.refill` | Confirm a refill; `kg` (required, > 0) is added to the stock (up to full) |
| `water_softener_refill_sensor.set_salt_stock` | Set the calculated stock in kg; "Regenerations since refill" is unchanged |
| `water_softener_refill_sensor.add_regeneration` | Add an undetected regeneration (`count`, optional `datetime`, not in the future) |
| `water_softener_refill_sensor.set_last_regeneration` | Set the time of the last regeneration; counters and stock unchanged |
| `water_softener_refill_sensor.set_regenerations_since_refill` | Set known regenerations since the last full fill; the stock changes relative to it |

With several softeners, also pass the entry (`config_entry`). Requires Home Assistant 2024.12 or newer.

Independent community project with no affiliation to Aqmos or Home Assistant. License: [AGPL-3.0-only](https://github.com/BeGiBue/home-assistant-water-softener-refill-sensor/blob/main/LICENSE).

## Deutsch

[English](https://github.com/BeGiBue/home-assistant-water-softener-refill-sensor#english) | **Deutsch**

Home-Assistant-Integration für Enthärtungsanlagen. Sie zählt die Regenerationen, rechnet den Salzbestand mit und meldet sich, wenn Salz nachgefüllt werden muss. Sie ergänzt die Karte [Boiler Room Scheme Card](https://github.com/BeGiBue/home-assistant-boiler-room-scheme-card) und funktioniert auch ohne sie.

<img src="https://raw.githubusercontent.com/BeGiBue/home-assistant-water-softener-refill-sensor/main/docs/assets/water-softener-refill-device-800-light.png" width="800" alt="Salz nachfüllen: Geräteansicht, 800 px, helles Theme">

Die Integration richtet sich nach der Sprache von Home Assistant: Deutsch, Englisch, Französisch, Italienisch, Portugiesisch, Spanisch oder Ukrainisch. Regionale Varianten von Portugiesisch und Spanisch zeigen die europäischen Texte. Bei jeder anderen Sprache erscheint sie auf Englisch.

### So funktioniert es

- **Regeneration erkennen:** Die Anlage regeneriert nachts (z. B. 2–3 Uhr) und verbraucht dabei Wasser. Die Integration überwacht den Wasserzähler (kumulierter Stand). Wird im Zeitfenster mehr als der Schwellwert (Standard 45 Liter) verbraucht, zählt das als eine Regeneration. Ausgewertet wird eine Minute nach Fensterende. So zählen auch verspätet gemeldete Zählerwerte noch mit. Das Fenster richtet sich nach der Uhr der Anlage. Diese stellt sich nicht selbst auf Sommerzeit um (siehe Einstellung „Uhr der Anlage“). Ein kurzer Ausfall des Zählers oder ein Neustart von Home Assistant im Fenster verliert den Verbrauch dazwischen nicht.
- **Salzbestand rechnen:** Du gibst die Behältergröße in kg und den Salzverbrauch pro Regeneration ein. Jede erkannte Regeneration verringert den rechnerischen Bestand.
- **Warnung:** Erreicht der Restbestand die Warnschwelle (Standard 3 Regenerationen), erscheint eine Meldung. Sie verschwindet erst, wenn du das Nachfüllen mit der Menge in kg bestätigst. Dazu die Menge bei „Nachgefüllte Salzmenge“ eingeben und „Salz nachgefüllt“ drücken oder `water_softener_refill_sensor.refill` mit `kg` aufrufen. Bei ganz vollem Behälter genügt die Taste „Behälter voll“.

### Verhalten der Anlage (Aqmos R2D2-32)

- Regeneriert nachts zwischen 2 und 3 Uhr (Standard), wenn ihre Kapazität verbraucht ist. Eine Regeneration verbraucht meist 52–53 Liter. Der Standard-Schwellwert von 45 Litern erfasst sie sicher.
- Regeneriert außerdem auch ohne Wasserverbrauch spätestens 7 Tage nach der letzten Regeneration (Hygiene). Bei Anlagen mit anderem Abstand änderst du „Regeneration spätestens nach“, 0 schaltet die Prüfung aus. Die Integration zeigt „Nächste Regeneration spätestens“. Wird an diesem Tag keine Regeneration erkannt (z. B. bei ausgefallenem Wasserzähler), erscheint „Regeneration überfällig“. Nachtragen lässt sie sich mit `water_softener_refill_sensor.add_regeneration`. Wird nach der Einrichtung in dieser Zeit keine erkannt, geht ebenfalls „Regeneration überfällig“ an, und eine Meldung bittet, die Einstellungen zu prüfen.
- Der Behälter fasst nominell 25 kg Salz. Davon sind nur etwa 17 kg tatsächlich nutzbar, deshalb ist die Standard-Behältergröße 17 kg. Eine Regeneration verbraucht 1,28 kg. Teilmengen werden zum Bestand addiert. „Regenerationen seit Nachfüllen“ springt erst bei vollem Behälter auf 0.

### Installation

1. Integration im Marketplace öffnen und installieren:

   [![Im Marketplace öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=BeGiBue&repository=home-assistant-water-softener-refill-sensor&category=integration)

   Ohne Button: Einstellungen → Marketplace, nach „Water Softener Refill Sensor“ suchen. Vor Home Assistant 2026.11 führt derselbe Button zu HACS.
2. Home Assistant neu starten, wenn der Marketplace unter Reparaturen dazu auffordert.
3. Integration hinzufügen und die Felder unter Einrichtung ausfüllen:

   [![Integration hinzufügen](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=water_softener_refill_sensor)

### Einrichtung

*Einstellungen → Geräte & Dienste → Integration hinzufügen → „Water Softener Refill Sensor“.*

| Feld | Bedeutung | Standard |
|---|---|---|
| Name | Name des Geräts | Enthärtungsanlage |
| Wasserzähler | Sensor mit dem kumulierten Zählerstand in einer Volumeneinheit: L, mL, m³, gal, ft³, CCF (z. B. der Sensor aus dem Energie-Dashboard). Er sollte alle paar Minuten melden: Bei stündlichen Werten zählt auch Verbrauch vor dem Zeitfenster mit | – |
| Behältergröße | Wie viel kg Salz in den Behälter passen | 17 kg |
| Salzverbrauch pro Regeneration | kg Salz je Regeneration | 1,28 kg |
| Aktueller Salzbestand | Nur beim Einrichten, optional. Leer = Behälter voll | – |
| Schwellwert Wasserverbrauch | Verbrauch im Zeitfenster, ab dem eine Regeneration zählt | 45 Liter |
| Zeitfenster von / bis | Regenerationszeit nach der Uhr der Anlage (volle Stunden, Ende nach Beginn, nicht über Mitternacht) | 2 bis 3 Uhr |
| Uhr der Anlage | Die Anlage stellt ihre Uhr nicht selbst um: **bleibt auf Winterzeit** (Fenster im Sommer in Ortszeit eine Stunde später), **bleibt auf Sommerzeit** oder **wird nach der Zeitumstellung von Hand umgestellt** | Winterzeit |
| Warnung bei Restbestand von | Restbestand in Regenerationen, ab dem die Meldung erscheint | 3 |
| Regeneration spätestens nach | Höchstens so viele Tage zwischen zwei Regenerationen (1 bis 99). 0 = nicht prüfen, kein „Regeneration überfällig“ | 7 |

Alle Werte außer Name und Anfangsbestand lassen sich später über **Konfigurieren** ändern. **Mitten in einer Füllung starten:** nach der Einrichtung am Gerät „Letzte Regeneration korrigieren“ und „Regenerationen seit Nachfüllen korrigieren“ eintragen. „Aktueller Salzbestand“ bleibt dann leer, sonst wird das Salz doppelt abgezogen.

### Entitäten

| Entität | Beschreibung |
|---|---|
| Regenerationen gesamt | Alle erkannten Regenerationen |
| Regenerationen seit Nachfüllen | Seit dem letzten Füllen bis voll |
| Salzbestand / Salzfüllstand | Rechnerischer Bestand in kg / in Prozent |
| Restbestand Regenerationen | Für wie viele Regenerationen das Salz noch reicht |
| Letzte Regeneration | Zeitpunkt der letzten erkannten oder von Hand gesetzten Regeneration (Attribut `history`: letzte 10) |
| Nächste Regeneration spätestens | Eingestellte Zahl von Tagen (Standard 7) nach der letzten Regeneration, zu Beginn des Zeitfensters. Unbekannt, wenn die Prüfung aus ist |
| Letztes Nachfüllen / Verbrauch im Zeitfenster | Diagnose |
| Salz nachfüllen / Regeneration überfällig | Binärsensoren „Problem“ |
| Nachgefüllte Salzmenge | Eingabe in kg, steht nach dem Bestätigen wieder auf 0 |
| Salz nachgefüllt / Behälter voll | Tasten: Nachfüllen mit der eingegebenen Menge bestätigen / Bestand auf voll setzen |
| Letzte Regeneration korrigieren / Regenerationen seit Nachfüllen korrigieren | Eingaben für Korrekturen von Hand |

### Dienste

| Dienst | Zweck |
|---|---|
| `water_softener_refill_sensor.refill` | Nachfüllen bestätigen; `kg` (Pflicht, > 0) wird zum Bestand addiert (höchstens bis voll) |
| `water_softener_refill_sensor.set_salt_stock` | Rechnerischen Bestand in kg setzen; „Regenerationen seit Nachfüllen“ bleibt unverändert |
| `water_softener_refill_sensor.add_regeneration` | Nicht erkannte Regeneration nachtragen (`count`, optional `datetime`, nicht in der Zukunft) |
| `water_softener_refill_sensor.set_last_regeneration` | Zeitpunkt der letzten Regeneration setzen; Zähler und Bestand bleiben unverändert |
| `water_softener_refill_sensor.set_regenerations_since_refill` | Bekannte Regenerationen seit dem letzten Füllen setzen; der Bestand ändert sich relativ dazu |

Bei mehreren Anlagen zusätzlich den Eintrag (`config_entry`) angeben. Benötigt Home Assistant 2024.12 oder neuer.

Unabhängiges Community-Projekt ohne Verbindung zu Aqmos oder Home Assistant. Lizenz: [AGPL-3.0-only](https://github.com/BeGiBue/home-assistant-water-softener-refill-sensor/blob/main/LICENSE).
