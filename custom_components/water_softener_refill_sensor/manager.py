"""Verwaltung der Regenerationszählung: Zählerstand überwachen, Zustand speichern, benachrichtigen."""
from __future__ import annotations

import logging
from datetime import datetime
from typing import Any, Callable

from homeassistant.components import persistent_notification
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import Event, HomeAssistant, State, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.event import async_track_point_in_utc_time, async_track_state_change_event
from homeassistant.helpers.storage import Store
from homeassistant.helpers.translation import async_get_translations
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.util import dt as dt_util
from homeassistant.util.unit_conversion import VolumeConverter

from .const import (
    CONF_CAPACITY_KG,
    CONF_CLOCK_MODE,
    CONF_INITIAL_STOCK_KG,
    CONF_MAX_INTERVAL,
    CONF_PER_REGEN_KG,
    CONF_THRESHOLD_L,
    CONF_WARN_REMAINING,
    CONF_WATER_ENTITY,
    CONF_WINDOW_END,
    CONF_WINDOW_START,
    DEFAULT_CAPACITY_KG,
    DEFAULT_CLOCK_MODE,
    DEFAULT_MAX_INTERVAL_DAYS,
    DEFAULT_PER_REGEN_KG,
    DEFAULT_THRESHOLD_L,
    DEFAULT_WARN_REMAINING,
    DEFAULT_WINDOW_END,
    DEFAULT_WINDOW_START,
    DOMAIN,
    METER_SAVE_DELAY,
    SAVE_DELAY,
    STORAGE_VERSION,
    is_german,
    notification_id,
    overdue_notification_id,
    storage_key,
    unit_notification_id,
)
from .logic import CLOCK_MODES, Settings, SoftenerModel, finite_float

_LOGGER = logging.getLogger(__name__)

LITERS = "L"
# Schreibweisen, die Home Assistant nicht als Volumeneinheit kennt, die aber eindeutig sind (Kleinschreibung)
UNIT_ALIASES = {"l": "L", "ℓ": "L", "liter": "L", "liters": "L", "ml": "mL", "m3": "m³", "m³": "m³"}


def normalize_volume_unit(unit: Any) -> str | None:
    """Einheit des Wasserzählers als Volumeneinheit von Home Assistant (L, mL, m³, gal, ft³, CCF …), sonst None."""
    if not isinstance(unit, str) or not unit.strip():
        return None
    unit = unit.strip()
    if unit in VolumeConverter.VALID_UNITS:
        return unit
    if (alias := UNIT_ALIASES.get(unit.lower())) is not None:
        return alias
    for valid in VolumeConverter.VALID_UNITS:
        if valid.lower() == unit.lower():
            return valid
    return None


def service_error(key: str, **placeholders: Any) -> ServiceValidationError:
    """Übersetzte Fehlermeldung (Texte unter „exceptions“ in translations/*.json)."""
    return ServiceValidationError(
        translation_domain=DOMAIN,
        translation_key=key,
        translation_placeholders={k: str(v) for k, v in placeholders.items()} or None,
    )



def settings_from_entry(entry: ConfigEntry) -> Settings:
    cfg = {**entry.data, **entry.options}
    clock_mode = cfg.get(CONF_CLOCK_MODE, DEFAULT_CLOCK_MODE)
    return Settings(
        capacity_kg=float(cfg.get(CONF_CAPACITY_KG, DEFAULT_CAPACITY_KG)),
        per_regen_kg=float(cfg.get(CONF_PER_REGEN_KG, DEFAULT_PER_REGEN_KG)),
        threshold_l=float(cfg.get(CONF_THRESHOLD_L, DEFAULT_THRESHOLD_L)),
        start_hour=int(cfg.get(CONF_WINDOW_START, DEFAULT_WINDOW_START)),
        end_hour=int(cfg.get(CONF_WINDOW_END, DEFAULT_WINDOW_END)),
        warn_remaining=int(cfg.get(CONF_WARN_REMAINING, DEFAULT_WARN_REMAINING)),
        max_interval_days=int(cfg.get(CONF_MAX_INTERVAL, DEFAULT_MAX_INTERVAL_DAYS)),
        clock_mode=clock_mode if clock_mode in CLOCK_MODES else DEFAULT_CLOCK_MODE,
    )


class SoftenerManager:
    """Beobachtet den Wasserzähler, führt das Rechenmodell und stellt die Werte für die Entitäten bereit."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        self.hass = hass
        self.entry = entry
        cfg = {**entry.data, **entry.options}
        self.water_entity: str = cfg[CONF_WATER_ENTITY]
        self._initial_stock = cfg.get(CONF_INITIAL_STOCK_KG)
        self.settings = settings_from_entry(entry)
        self.model = SoftenerModel(self.settings, initial_stock_kg=self._initial_stock)
        self._store = Store(hass, STORAGE_VERSION, storage_key(entry.entry_id))
        # update_method liefert nur den aktuellen Schnappschuss (kein Polling); so schreibt
        # homeassistant.update_entity keinen Fehler ins Protokoll
        self.coordinator: DataUpdateCoordinator = DataUpdateCoordinator(
            hass,
            _LOGGER,
            config_entry=entry,
            name=f"{DOMAIN}_{entry.entry_id}",
            update_method=self._async_update_data,
        )
        self._unsubs: list[Callable[[], None]] = []
        self._unsub_timer: Callable[[], None] | None = None
        self._need_baseline = True  # nach dem Start zuerst nur einen Bezugswert setzen
        # Lücke überbrücken, wenn der letzte Wert im selben Fenster lag (Neustart, Zähler kurz nicht verfügbar);
        # nicht nach ungültigen Werten oder Problemen mit der Einheit
        self._bridge_gap = True
        self._last_unit: str | None = None  # Einheit des letzten gezählten Werts
        self._unit_problem: str | None = None  # unbekannte Einheit, für die eine Meldung besteht
        self._issue_texts: dict[str, str] = {}
        self._save_due = 0.0  # Zeitpunkt des vorgemerkten Speicherns (Uhr der Ereignisschleife)
        self.refill_input_kg: float = 0.0  # Eingabe der Nachfüllmenge für die Taste (nicht gespeichert)

    # ------------------------------------------------------------------ Start / Stopp
    async def async_start(self) -> None:
        stored = await self._store.async_load()
        if stored:
            self.model = SoftenerModel.from_dict(self.settings, stored)
        self._issue_texts = await async_get_translations(self.hass, self.hass.config.language, "issues", {DOMAIN})
        now = dt_util.now()
        if self.model.state.monitoring_since is None:
            self.model.state.monitoring_since = now

        # Ein während der Abwesenheit beendetes Zeitfenster nachträglich auswerten
        events = self.model.evaluate_pending(now)
        if events:
            self._log_events(events)

        self._unsubs.append(async_track_state_change_event(self.hass, [self.water_entity], self._handle_state_event))
        self._schedule_evaluation(now)

        # aktuellen Zählerstand als Bezugswert übernehmen
        current = self.hass.states.get(self.water_entity)
        if current is not None:
            self._process_state(current, now)

        self._publish()
        self._update_notification()
        self._save_later()

    def async_abort(self) -> None:
        """Listener und Zeitplan abmelden, ohne zu speichern."""
        self._cancel_timer()
        for unsub in self._unsubs:
            unsub()
        self._unsubs.clear()

    async def async_stop(self) -> None:
        self.async_abort()
        await self._store.async_save(self.model.to_dict())

    # ------------------------------------------------------------------ Zeitplan
    def _schedule_evaluation(self, now: datetime) -> None:
        """Auswertung zum nächsten Fensterende + 1 Minute in echter Zeit (UTC), auch in den Umstellungsnächten."""
        self._cancel_timer()
        point = self.model.next_evaluation(dt_util.as_local(now))
        self._unsub_timer = async_track_point_in_utc_time(self.hass, self._handle_window_end, dt_util.as_utc(point))

    def _cancel_timer(self) -> None:
        if self._unsub_timer is not None:
            self._unsub_timer()
            self._unsub_timer = None

    # ------------------------------------------------------------------ Wasserzähler
    def _process_state(self, state: State, now: datetime) -> bool:
        """Zählerwert verarbeiten. Wahr, wenn dabei ein Zeitfenster ausgewertet wurde."""
        if state.state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            self._need_baseline = True
            return False
        try:
            value = finite_float(state.state)
            if value < 0:
                raise ValueError("Negative meter reading")
        except (TypeError, ValueError, OverflowError):
            self._need_baseline, self._bridge_gap = True, False
            return False
        raw_unit = state.attributes.get("unit_of_measurement")
        unit = normalize_volume_unit(raw_unit)
        if unit is None:
            # Unbekannte oder fehlende Einheit: nichts zählen; der nächste Wert mit bekannter Einheit ist Bezugswert
            self._need_baseline, self._bridge_gap = True, False
            self._report_unit_problem(str(raw_unit) if raw_unit else "–")
            return False
        self._clear_unit_problem()
        unit_changed = self._last_unit is not None and unit != self._last_unit
        baseline = self._need_baseline or unit_changed
        bridge = baseline and self._bridge_gap and not unit_changed
        self._last_unit = unit
        liters = VolumeConverter.convert(value, unit, LITERS)
        try:
            liters = finite_float(liters)
        except (TypeError, ValueError, OverflowError):
            self._need_baseline, self._bridge_gap = True, False
            return False
        events = self.model.on_meter(liters, now, baseline_only=baseline, bridge_gap=bridge)
        self._need_baseline, self._bridge_gap = False, True
        if events:
            self._log_events(events)
            self._update_notification()
        return bool(events)

    def _report_unit_problem(self, unit: str) -> None:
        if self._unit_problem == unit:
            return
        self._unit_problem = unit
        _LOGGER.warning(
            "Unit %r of %s is not a known volume unit; the meter reading is not counted", unit, self.water_entity
        )
        self._notify(
            unit_notification_id(self.entry.entry_id),
            "unknown_unit",
            name=self.entry.title,
            entity=self.water_entity,
            unit=unit,
        )

    def _clear_unit_problem(self) -> None:
        if self._unit_problem is not None:
            self._unit_problem = None
            persistent_notification.async_dismiss(self.hass, unit_notification_id(self.entry.entry_id))

    @callback
    def _handle_state_event(self, event: Event) -> None:
        new_state = event.data.get("new_state")
        if new_state is None:
            return
        now = dt_util.as_local(new_state.last_updated)
        evaluated = self._process_state(new_state, now)
        self._publish()
        if evaluated:
            self._save_later()
        elif self.model.window_day(now) is not None:
            # Außerhalb des Fensters braucht ein Neustart den Zählerstand nicht: Er setzt nur einen neuen Bezugswert
            self._save_later(METER_SAVE_DELAY)

    @callback
    def _handle_window_end(self, now: datetime) -> None:
        """Planmäßige Auswertung kurz nach dem Ende des Zeitfensters; danach den nächsten Termin setzen."""
        self._unsub_timer = None
        # Löst der Zeitplan verspätet aus, zählt die tatsächliche Zeit (sonst bliebe ein jüngeres Fenster offen)
        local = max(dt_util.as_local(now), dt_util.now())
        try:
            events = self.model.evaluate_pending(local, scheduled=True)
            if events:
                self._log_events(events)
            self._update_notification()
            self._publish()
            self._save_later()
        except Exception:  # noqa: BLE001 - ein Fehler darf den Zeitplan nicht dauerhaft beenden
            _LOGGER.exception("Evaluation of the time window failed")
        finally:
            self._schedule_evaluation(local)

    def _log_events(self, events: list[dict[str, Any]]) -> None:
        for event in events:
            if event["type"] == "regeneration":
                _LOGGER.info(
                    "Regeneration detected (%s: %.1f L within the time window), %s regenerations left",
                    event["date"],
                    event["usage_l"],
                    self.model.remaining_regens,
                )
            elif event["type"] == "window_closed":
                _LOGGER.debug("Time window %s closed: %.1f L", event["date"], event["usage_l"])

    # ------------------------------------------------------------------ Eingriffe (Tasten und Dienste)
    async def async_refill(self, kg: float | None) -> None:
        """Nachfüllen bestätigen: die Menge (kg) ist Pflicht und wird zum Bestand addiert."""
        try:
            amount = finite_float(kg)
        except (TypeError, ValueError, OverflowError) as err:
            raise service_error("invalid_amount") from err
        if not amount > 0:
            raise service_error("refill_amount_required")
        added = self.model.refill(dt_util.now(), amount)
        if added < amount - 1e-6:
            _LOGGER.warning(
                "Refilled %.2f kg, but the tank only had room for %.2f kg; the stock was limited to the tank capacity",
                amount,
                added,
            )
        self.refill_input_kg = 0.0
        self._after_manual_change()

    async def async_refill_full(self) -> None:
        """Behälter ist voll: Bestand auf die Behältergröße setzen (ohne Mengeneingabe)."""
        self.model.refill_full(dt_util.now())
        self.refill_input_kg = 0.0
        self._after_manual_change()

    def set_refill_input(self, kg: float) -> None:
        try:
            amount = finite_float(kg)
        except (TypeError, ValueError, OverflowError) as err:
            raise service_error("invalid_amount") from err
        self.refill_input_kg = max(0.0, amount)
        self._publish()

    async def async_set_stock(self, kg: float) -> None:
        try:
            amount = finite_float(kg)
        except (TypeError, ValueError, OverflowError) as err:
            raise service_error("invalid_amount") from err
        self.model.set_stock(amount)
        self._after_manual_change()

    @staticmethod
    def _past_local(at: datetime) -> datetime:
        """Zeitpunkt als Ortszeit (ohne Zeitzone: Ortszeit von Home Assistant); Zukunft wird abgelehnt."""
        if at.tzinfo is None:
            at = at.replace(tzinfo=dt_util.get_default_time_zone())
        at = dt_util.as_local(at)
        if at > dt_util.now():
            raise service_error("datetime_in_future")
        return at

    async def async_add_regeneration(self, count: int = 1, at: datetime | None = None) -> None:
        """Regeneration(en) nachtragen; at = Zeitpunkt (Standard: jetzt, nicht in der Zukunft)."""
        when = dt_util.now() if at is None else self._past_local(at)
        self.model.add_manual_regeneration(when, count)
        self._after_manual_change()

    async def async_set_last_regeneration(self, at: datetime) -> None:
        """Zeitpunkt der letzten Regeneration korrigieren (ohne Zeitzone: Ortszeit von Home Assistant)."""
        when = self._past_local(at)
        self.model.set_last_regeneration(when, dt_util.now())
        self._after_manual_change()

    async def async_set_regens_since_refill(self, count: int) -> None:
        """Bekannte Regenerationen seit dem letzten Füllen setzen; der Salzbestand ändert sich relativ dazu."""
        try:
            self.model.set_regens_since_refill(count)
        except ValueError as err:
            raise service_error("negative_count") from err
        self._after_manual_change()

    def _after_manual_change(self) -> None:
        self._update_notification()
        self._publish()
        self._save_later()

    # ------------------------------------------------------------------ Benachrichtigung
    def _notify(self, nid: str, issue: str, **placeholders: Any) -> None:
        """Meldung mit den Texten „issues.<issue>“ aus translations/*.json anlegen oder aktualisieren."""
        prefix = f"component.{DOMAIN}.issues.{issue}"
        persistent_notification.async_create(
            self.hass,
            self._issue_texts.get(f"{prefix}.description", issue).format(**placeholders),
            title=self._issue_texts.get(f"{prefix}.title", issue).format(**placeholders),
            notification_id=nid,
        )

    def _format_local(self, when: datetime | None, with_time: bool) -> str:
        """Datum (und Uhrzeit) in Ortszeit: deutsch TT.MM.JJJJ, sonst JJJJ-MM-TT."""
        if when is None:
            return "–"
        pattern = "%d.%m.%Y" if is_german(self.hass.config.language) else "%Y-%m-%d"
        return dt_util.as_local(when).strftime(f"{pattern} %H:%M" if with_time else pattern)

    def _update_notification(self) -> None:
        self._update_overdue_notification()
        nid = notification_id(self.entry.entry_id)
        if not self.model.needs_refill:
            persistent_notification.async_dismiss(self.hass, nid)
            return
        left = self.model.remaining_regens
        self._notify(
            nid,
            "low_salt_one" if left == 1 else "low_salt",
            name=self.entry.title,
            left=left,
            stock=f"{self.model.state.stock_kg:.1f}",
            capacity=f"{self.settings.capacity_kg:.1f}",
        )

    def _update_overdue_notification(self) -> None:
        nid = overdue_notification_id(self.entry.entry_id)
        now = dt_util.now()
        if not self.model.regen_overdue(now):
            persistent_notification.async_dismiss(self.hass, nid)
            return
        if self.model.state.last_regen_at is None:
            self._notify(nid, "no_regeneration", name=self.entry.title, days=self.settings.max_interval_days)
            return
        self._notify(
            nid,
            "regeneration_overdue",
            name=self.entry.title,
            days=self.settings.max_interval_days,
            last=self._format_local(self.model.state.last_regen_at, with_time=True),
            due=self._format_local(self.model.next_regen_due(now.tzinfo), with_time=False),
        )

    # ------------------------------------------------------------------ Daten für die Entitäten
    def snapshot(self) -> dict[str, Any]:
        m, s = self.model, self.model.state
        return {
            "total_regenerations": s.total_regens,
            "regenerations_since_refill": s.regens_since_refill,
            "salt_stock_kg": round(s.stock_kg, 2),
            "salt_percent": round(m.salt_percent, 1),
            "regenerations_left": m.remaining_regens,
            "last_regeneration": s.last_regen_at,
            "last_refill": s.last_refill_at,
            "window_usage_l": round(s.window_usage_l, 1) if s.window_date is not None else None,
            "refill_needed": m.needs_refill,
            "next_regeneration_due": m.next_regen_due(dt_util.now().tzinfo),
            "regeneration_overdue": m.regen_overdue(dt_util.now()),
            "refill_input_kg": self.refill_input_kg,
            "history": [h.isoformat() for h in (s.history or [])],
            "capacity_kg": self.settings.capacity_kg,
            "per_regen_kg": self.settings.per_regen_kg,
            "warn_remaining": self.settings.warn_remaining,
        }

    def _publish(self) -> None:
        self.coordinator.async_set_updated_data(self.snapshot())

    async def _async_update_data(self) -> dict[str, Any]:
        return self.snapshot()

    def _save_later(self, delay: float = SAVE_DELAY) -> None:
        """Speichern vormerken. Ein früher vorgemerkter Termin bleibt: Store würde ihn sonst immer weiter verschieben."""
        now = self.hass.loop.time()
        if now < self._save_due <= now + delay:
            return
        self._save_due = now + delay
        self._store.async_delay_save(self.model.to_dict, delay)
