# Changelog

## 2.4.0

- New languages: French, Spanish, Portuguese, Italian and Ukrainian for setup, entities, notices and actions. Existing setups in these languages show the new entity names after the update; device name and entity IDs stay the same. / Neue Sprachen: Französisch, Spanisch, Portugiesisch, Italienisch und Ukrainisch für Einrichtung, Entitäten, Meldungen und Aktionen. Bestehende Einrichtungen in diesen Sprachen zeigen nach dem Update die neuen Entitätsnamen. Gerätename und Entitäts-IDs bleiben gleich.

## 2.3.0

- Fixed: with a water meter that reports more often than every 30 seconds, nothing was saved while Home Assistant was running. After a crash or power failure, refills and regenerations were missing. Changes are now saved within a second, and meter readings are only written during the time window. / Behoben: Meldete der Wasserzähler öfter als alle 30 Sekunden, wurde im laufenden Betrieb nichts gespeichert. Nach Absturz oder Stromausfall fehlten Nachfüllungen und Regenerationen. Änderungen werden jetzt innerhalb einer Sekunde gespeichert, Zählerstände nur noch im Zeitfenster geschrieben.
- Fixed: correcting a mistyped "Regenerations since refill" gives the right salt stock again. / Behoben: Wer eine vertippte Zahl bei „Regenerationen seit Nachfüllen“ berichtigt, bekommt wieder den richtigen Salzbestand.
- Fixed: a water meter that briefly reports 0 or a lower reading during the time window no longer counts as a regeneration. / Behoben: Meldet der Wasserzähler im Zeitfenster kurz 0 oder einen kleineren Stand, zählt das nicht mehr als Regeneration.
- New setting "Regeneration at the latest after": number of days until "Regeneration overdue" appears (default 7, as before). 0 turns the check off. / Neue Einstellung „Regeneration spätestens nach“: Zahl der Tage, bis „Regeneration überfällig“ erscheint (Standard 7, wie bisher). 0 schaltet die Prüfung aus.
- New: a notice appears and "Regeneration overdue" turns on if no regeneration has been detected within this interval after setup. / Neu: Wird nach der Einrichtung in dieser Zeit keine Regeneration erkannt, erscheint eine Meldung und „Regeneration überfällig“ geht an.
- Documentation: the water meter should report every few minutes. / Dokumentation: Der Wasserzähler sollte alle paar Minuten melden.

## 2.2.1

- Maintenance: test and build tools updated, no functional changes. / Wartung: Test- und Build-Werkzeuge aktualisiert, keine Änderungen an der Funktion.

## 2.2.0

- New setting "Softener clock": stays on standard (winter) time, stays on daylight saving time, or adjusted by hand. / Neue Einstellung „Uhr der Anlage“: bleibt auf Winterzeit, bleibt auf Sommerzeit oder wird von Hand umgestellt.
- **Changed default:** the softener clock is assumed to stay on standard time, also for existing setups. If you adjust the clock by hand, choose that once under Configure, otherwise the window is one hour off during daylight saving time. / **Geänderter Standard:** Die Anlagenuhr bleibt auf Winterzeit, auch bei bestehenden Einrichtungen. Wer die Uhr von Hand umstellt, wählt das einmal unter Konfigurieren, sonst liegt das Fenster in der Sommerzeit eine Stunde daneben.
- A short meter outage or a restart inside the time window no longer loses the water used meanwhile. / Kurzer Zählerausfall oder Neustart im Zeitfenster verliert den Verbrauch dazwischen nicht mehr.
- Fixed: a time window changed on the same day is evaluated correctly. / Behoben: Ein am selben Tag geändertes Zeitfenster wird richtig ausgewertet.
- Fixed: an error during evaluation no longer stops the schedule; a failed start leaves no listeners behind. / Behoben: Ein Fehler bei der Auswertung stoppt den Zeitplan nicht mehr; ein gescheiterter Start hinterlässt keine Listener.
- "Correct last regeneration" also updates the history. / „Letzte Regeneration korrigieren“ pflegt auch den Verlauf.
- Notification texts moved to the translations, English dates as YYYY-MM-DD, log messages in English. / Meldungstexte in den Übersetzungen, englisches Datum als JJJJ-MM-TT, Log-Meldungen auf Englisch.

## 2.1.0

- English by default, German when Home Assistant is set to German: also the default device name ("Water softener" / „Enthärtungsanlage“) and the device model. Existing devices keep their name. / Standardmäßig Englisch, Deutsch bei deutscher Sprache von Home Assistant: jetzt auch Standardname des Geräts und Gerätemodell. Bestehende Geräte behalten ihren Namen.
- Default brine tank capacity for new setups is 17 kg (usable amount of a nominal 25 kg tank). Existing setups are unchanged. / Standard-Behältergröße für neue Einrichtungen ist 17 kg (nutzbare Menge eines nominell 25-kg-Behälters). Bestehende Einrichtungen bleiben unverändert.
- README shortened and available in English and German. / README gekürzt und auf Englisch und Deutsch verfügbar.

## 2.0.2

- Brand-Bilder für Home Assistant und HACS: `logo.png` und `logo@2x.png` im `brand`-Ordner ergänzt, damit Icon und Logo in der HACS-Liste und in Home Assistant erscheinen.
- Keine Funktionsänderung.

## 2.0.1

- Aufräumen: Dokumentation und Release-Workflow bereinigt.
- Ungenutzter Code entfernt.
- Keine Funktionsänderung.

## 2.0.0

- Aufnahme in den offiziellen HACS-Katalog: Installation über die HACS-Suche ist jetzt der Standardweg.
- Migration vorhandener Custom-Repository-Installationen dokumentiert: erst die Katalogverfügbarkeit prüfen, nur den Eintrag unter „Benutzerdefinierte Repositories“ entfernen, die Installation nicht deinstallieren, HACS aktualisieren und bestehende Einrichtung sowie Dashboards prüfen.
- Sicherheitskorrektur: nicht endliche und negative Wasserzählerwerte sowie Überläufe bei der Einheitenumrechnung werden verworfen; nach einer Datenlücke wird ein neuer Bezugswert gesetzt.
- Nicht endliche Salzangaben werden vor einer Zustandsänderung abgelehnt. Beschädigte numerische Speicherwerte verhindern den Start nicht mehr; ein ungültiger gespeicherter Salzbestand wird vorsichtig mit 0 kg wiederhergestellt.
- Regressionstests für nicht endliche Sensorwerte, Dienste, Formulare und gespeicherte Werte ergänzt.

Die Major-Version markiert den HACS-Katalog-Meilenstein und bedeutet **nicht automatisch Breaking Changes**. Bestehende Konfigurationen, Dienste, Entity-IDs und Dashboard-Karten können weiterverwendet werden. Konfigurations- und Speicherformat bleiben auf Version 1.

## 1.2.3

- Neue, im Browser erstellte Vorschauen aus dem unveränderten Original-Code in der README.
- Vorschau-Bilder über absolute Raw-URLs für die Anzeige in GitHub und HACS eingebunden.
- Versionsangaben für das Patch-Release aktualisiert.

Keine Änderungen an der Funktionsweise der Karte oder Integration.

## 1.2.2

Bezeichnungen und Repository-Verweise konsolidiert.

- GitHub- und HACS-Installationslinks auf den neuen Repository-Namen `home-assistant-water-softener-refill-sensor` umgestellt.
- Verweis auf die ergänzende Karte unter dem neuen Projektnamen **Boiler Room Scheme Card** aktualisiert.
- Dokumentations- und Issue-Tracker-Adressen in den Integrationsmetadaten korrigiert.
- Keine Änderungen an Entitäten, Diensten oder bestehenden Konfigurationen.

## 1.2.1

Korrekturen aus einem Code-Review.

- Zeitumstellung: Das Zeitfenster wird in echter Zeit gerechnet (Beginn zur eingestellten Ortszeit, Länge in echten
  Stunden, Vergleiche in UTC); die Auswertung läuft zum echten Fensterende + 1 Minute. Bisher war das Fenster 2 bis 3 Uhr
  in der Nacht der Umstellung auf Sommerzeit nur eine Minute lang, und bei der Umstellung auf Winterzeit wurde die
  doppelte Stunde zweimal erfasst. Jetzt: im März 03:00 bis 04:00 Uhr Sommerzeit, im Oktober die erste Stunde 02:00
  bis 03:00 (Sommerzeit). Die Uhr der Anlage stellt sich nicht selbst um und läuft in der Umstellungsnacht noch auf der
  alten Zeit; das Fenster entspricht damit genau 02:00 bis 03:00 der Anlage. Die Anlagenuhr erst nach der
  Umstellungsnacht umstellen.
- „Regenerationen seit Nachfüllen korrigieren“ (und der Dienst `set_regenerations_since_refill`) ändert den Salzbestand
  jetzt relativ zur bisherigen Anzahl. Erneutes Bestätigen desselben Werts ändert nichts, Teil-Nachfüllungen gehen nicht
  mehr verloren.
- Einheiten des Wasserzählers über die Umrechnung von Home Assistant: zusätzlich gal, ft³, CCF. Unbekannte oder fehlende
  Einheit wird nicht mehr als Liter gewertet: Der Zählerstand wird nicht gezählt, es erscheint die Meldung „Einheit des
  Wasserzählers unbekannt“. Wechselt die Einheit, wird nur ein neuer Bezugswert gesetzt.
- Meldung „Regeneration überfällig“: Text nennt den Fälligkeitstag statt „seit mehr als 7 Tagen“.
- `add_regeneration` hat ein optionales Feld `datetime` (Zeitpunkt der Regeneration, Standard jetzt). Ein älterer
  Zeitpunkt verschiebt die letzte Regeneration nicht zurück.
- Fehlermeldungen der Dienste sind übersetzt (Deutsch/Englisch).
- Beim Entladen oder Deaktivieren werden die Meldungen entfernt (beim Laden bei Bedarf neu angelegt).
- `homeassistant.update_entity` schreibt keinen Fehler mehr ins Protokoll.
- Scheitert die Einrichtung der Plattformen, werden Zeitplan und Listener wieder abgemeldet.
- Dienst `refill`: kleinste Menge in der Oberfläche 0,01 kg (vorher 0,5 kg), wie im Schema „größer als 0“.
- Einstellungen: Beschreibungen im Optionsdialog, ungenutzte Fehlermeldung entfernt.
- Gespeicherter Zustand wird robuster geladen (fehlende oder als Text gespeicherte Werte).
- Tests mit echtem Home Assistant (2024.12 und 2026.2) in der CI; das Release wird erst nach erfolgreicher Validierung
  angelegt.

## 1.2.0

Zustand von Hand eintragen, z. B. beim Einrichten mitten in einer Füllung.

- Neue Eingabe „Letzte Regeneration korrigieren“ (Datum und Uhrzeit, unter „Konfiguration“ am Gerät) und Dienst
  `water_softener_refill_sensor.set_last_regeneration`: setzt den Zeitpunkt der letzten Regeneration. Danach richten sich
  „Nächste Regeneration spätestens“ und „Regeneration überfällig“. Es wird keine Regeneration gezählt; Zeitpunkte in der
  Zukunft werden abgelehnt.
- Neue Eingabe „Regenerationen seit Nachfüllen korrigieren“ (Zahl, unter „Konfiguration“) und Dienst
  `water_softener_refill_sensor.set_regenerations_since_refill`: setzt die bekannten Regenerationen seit dem letzten Füllen
  bis voll. Der Salzbestand wird daraus berechnet (Behältergröße − Anzahl × Salzverbrauch pro Regeneration), die Meldung
  „Salz nachfüllen“ passt sich sofort an. Der Gesamtzähler wird bei Bedarf auf mindestens diese Anzahl angehoben.
- Mit einem echten Home Assistant (2026.2) geprüft.

## 1.1.1

- Fehler behoben: Beim Hinzufügen der Integration brach der Einrichtungsdialog mit „Der Konfigurationsfluss konnte nicht
  geladen werden: 400: Bad Request“ ab. Ursache: Das Feld „Warnung bei Restbestand von“ übergab Home Assistant eine leere
  Einheit (`unit_of_measurement: None`), die Home Assistant ablehnt. Felder ohne Einheit übergeben jetzt keine Einheit mehr.
- Einrichtung, Optionen, Entitäten, Tasten und Dienste wurden zusätzlich mit einem echten Home Assistant (2026.2) geprüft.
- Neuer Test, der leere Einheiten im Formular erkennt.

## 1.1.0

Die Integration heißt jetzt „Water Softener Refill Sensor“ (Domain `water_softener_refill_sensor`, Repository
`BeGiBue/water-softener-refill-sensor`). Das Quittieren der Salzmeldung verlangt jetzt die nachgefüllte Menge.
Weil sich die Domain geändert hat, werden Einträge und gespeicherte Daten der Version 1.0.0 nicht übernommen: Die
Integration muss neu eingerichtet werden.

- Dienst `water_softener_refill_sensor.refill`: `kg` ist Pflicht (größer als 0). Die Menge wird zum Bestand addiert, höchstens bis zur
  Behältergröße. Ohne Menge gibt es eine Fehlermeldung; „Behälter voll“ ohne Angabe entfällt.
- Neue Eingabe „Nachgefüllte Salzmenge“ (Zahlenfeld in kg). Die Taste „Salz nachgefüllt“ bestätigt mit dieser Menge; bei
  Menge 0 wird nicht quittiert. Nach dem Bestätigen springt die Eingabe auf 0 zurück.
- Die Meldung endet erst, wenn der Bestand nach dem Nachfüllen wieder über der Warnschwelle liegt; reicht die Menge nicht,
  bleibt sie mit dem neuen Stand bestehen.
- „Regenerationen seit Nachfüllen“ wird nur zurückgesetzt, wenn der Behälter nach dem Nachfüllen voll ist; bei einer
  Teilmenge zählt er weiter.
- Neue Taste „Behälter voll“: setzt den Bestand mit einem Knopfdruck auf voll, setzt den Zähler seit Nachfüllen zurück und
  beendet die Meldung, ohne Mengeneingabe.
- Standardwert Salzverbrauch pro Regeneration: 1,28 kg (Schrittweite im Formular 0,01 kg).
- 7-Tage-Regel der Anlage (Hygieneregeneration): neuer Sensor „Nächste Regeneration spätestens“, Binärsensor und Meldung
  „Regeneration überfällig“, wenn am Fälligkeitstag keine Regeneration erkannt wurde (Hinweis auf Zählerausfall oder
  Störung). Die Regeneration wird dabei nicht automatisch gezählt; Nachtragen mit `water_softener_refill_sensor.add_regeneration`.
- Meldungstext und Übersetzungen angepasst.

## 1.0.0

Erstes Release der Home-Assistant-Integration „Water Softener Refill Sensor“.

- Zählt die Regenerationen einer Enthärtungsanlage über den Wasserzähler: Wird im Zeitfenster (Standard 2 bis 3 Uhr) mehr
  Wasser als der Schwellwert (Standard 45 Liter) verbraucht, zählt das als eine Regeneration.
- Rechnerischer Salzbestand aus Behältergröße (kg) und Salzverbrauch pro Regeneration (kg); Anzeige in kg, in Prozent und
  als Restbestand in Regenerationen.
- Meldung in Home Assistant, sobald der Restbestand die einstellbare Warnschwelle (Standard 3 Regenerationen) erreicht.
  Sie bleibt bestehen, bis das Nachfüllen bestätigt wird (Taste „Salz nachgefüllt“ oder Dienst `water_softener_refill_sensor.refill`).
- Einrichtung und Änderung aller Werte über die Oberfläche (Konfigurations- und Optionsfluss), Deutsch und Englisch.
- Entitäten: Regenerationen gesamt und seit dem Nachfüllen, Salzbestand, Salzfüllstand, Restbestand, letzte Regeneration,
  letztes Nachfüllen, Verbrauch im Zeitfenster, „Salz nachfüllen“ (Problem) und die Bestätigungstaste.
- Dienste: `refill`, `set_salt_stock`, `add_regeneration`.
- Zustand bleibt über Neustarts erhalten; ein während eines Neustarts beendetes Zeitfenster wird nachträglich ausgewertet.
