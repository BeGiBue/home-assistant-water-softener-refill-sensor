"""Abläufe der Anbindung mit echtem Home Assistant: Meldungen, Eingaben, ungültige Werte, Neustart und Fehlerfälle."""
from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import patch

import pytest
from homeassistant.config_entries import ConfigEntryState
from homeassistant.exceptions import ServiceValidationError
from pytest_homeassistant_custom_component.common import MockConfigEntry
from test_integration import (  # noqa: F401
    DATA,
    DOMAIN,
    LAST,
    STOCK,
    TOTAL,
    USAGE,
    W,
    berlin,
    meter,
    notifications,
    setup_entry,
    state,
    tick,
)

from custom_components.water_softener_refill_sensor import config_flow
from custom_components.water_softener_refill_sensor.manager import SoftenerManager, settings_from_entry

AMOUNT = "number.enthartungsanlage_nachgefullte_salzmenge"
SINCE = "sensor.enthartungsanlage_regenerationen_seit_nachfullen"
LEFT = "sensor.enthartungsanlage_restbestand_regenerationen"
DUE = "sensor.enthartungsanlage_nachste_regeneration_spatestens"
REFILL = "binary_sensor.enthartungsanlage_salz_nachfullen"
OVERDUE = "binary_sensor.enthartungsanlage_regeneration_uberfallig"
SMALL = {"capacity_kg": 17.0, "per_regen_kg": 4.0}  # Restbestand 4, Warnung ab 3


async def call(hass, service, domain=DOMAIN, **data):
    await hass.services.async_call(domain, service, data, blocking=True)
    await hass.async_block_till_done()


async def amount(hass, value):
    await call(hass, "set_value", "number", entity_id=AMOUNT, value=value)


async def press(hass, name):
    await call(hass, "press", "button", entity_id=f"button.enthartungsanlage_{name}")


# ---------------------------------------------------------------- Meldungen und Bestätigung
async def test_low_salt_notice_stays_until_enough_is_refilled(berlin, freezer):  # noqa: F811
    entry = await setup_entry(berlin, freezer, "2026-10-05 22:00:00+02:00", **SMALL)
    key = f"{DOMAIN}_{entry.entry_id}_low_salt"
    assert state(berlin, LEFT) == "4" and not notifications(berlin)
    for when, value in (("02:05", "1010"), ("02:20", "1040"), ("02:40", "1070"), ("02:58", "1085")):
        await meter(berlin, freezer, f"2026-10-06 {when}:00+02:00", value)
    await tick(berlin, freezer, "2026-10-06 03:01:00+02:00")
    message = notifications(berlin)[key]["message"]
    assert "3 Regenerationen" in message and "13.0 kg von 17.0 kg" in message
    assert float(state(berlin, STOCK)) == 13.0
    assert float(state(berlin, "sensor.enthartungsanlage_salzfullstand")) == 76.5
    assert state(berlin, LEFT) == "3" and state(berlin, REFILL) == "on"
    assert state(berlin, LAST) == "2026-10-06T00:40:00+00:00"  # Schwellwert überschritten um 02:40
    assert state(berlin, DUE) == "2026-10-13T00:00:00+00:00"
    assert berlin.states.get(AMOUNT).attributes["max"] == 17.0
    await amount(berlin, 2)  # 15 kg reichen für 3 Regenerationen: weiter Warnung
    assert float(state(berlin, AMOUNT)) == 2
    await press(berlin, "salz_nachgefullt")
    assert float(state(berlin, STOCK)) == 15.0 and float(state(berlin, AMOUNT)) == 0
    assert key in notifications(berlin) and state(berlin, SINCE) == "1"
    await amount(berlin, 4)  # auf 17 kg begrenzt, damit voll
    await press(berlin, "salz_nachgefullt")
    assert float(state(berlin, STOCK)) == 17.0
    assert key not in notifications(berlin) and state(berlin, REFILL) == "off"
    assert state(berlin, SINCE) == "0" and state(berlin, TOTAL) == "1"


async def test_full_button_and_single_regeneration_text(berlin, freezer):  # noqa: F811
    entry = await setup_entry(berlin, freezer, "2026-10-05 22:00:00+02:00", **SMALL)
    key = f"{DOMAIN}_{entry.entry_id}_low_salt"
    await call(berlin, "add_regeneration", count=3)
    assert "nur noch für 1 Regeneration (" in notifications(berlin)[key]["message"]
    await amount(berlin, 3)
    await press(berlin, "behalter_voll")
    assert float(state(berlin, STOCK)) == 17.0 and float(state(berlin, AMOUNT)) == 0
    assert state(berlin, SINCE) == "0" and state(berlin, TOTAL) == "3"
    assert state(berlin, "sensor.enthartungsanlage_letztes_nachfullen") == "2026-10-05T20:00:00+00:00"
    assert key not in notifications(berlin)


async def test_overdue_notice_after_the_due_night(berlin, freezer):  # noqa: F811
    entry = await setup_entry(berlin, freezer, "2026-10-05 22:00:00+02:00")
    key = f"{DOMAIN}_{entry.entry_id}_overdue"
    await meter(berlin, freezer, "2026-10-06 02:30:00+02:00", "1090")
    for day in range(6, 13):
        await tick(berlin, freezer, f"2026-10-{day:02} 03:01:00+02:00")
        assert key not in notifications(berlin) and state(berlin, OVERDUE) == "off"
    await tick(berlin, freezer, "2026-10-13 03:01:00+02:00")
    assert state(berlin, OVERDUE) == "on"
    assert "06.10.2026 02:30" in notifications(berlin)[key]["message"]
    await call(berlin, "add_regeneration")
    assert state(berlin, OVERDUE) == "off" and key not in notifications(berlin)


async def test_english_notices(berlin, freezer):  # noqa: F811
    berlin.config.language = "en"
    entry = await setup_entry(berlin, freezer, "2026-10-12 12:00:00+02:00", capacity_kg=8.0, per_regen_kg=4.0)
    low = notifications(berlin)[f"{DOMAIN}_{entry.entry_id}_low_salt"]
    assert low["title"] == "Refill salt" and "2 more regenerations" in low["message"]
    await call(berlin, "set_last_regeneration", datetime="2026-10-05 02:30:00")
    overdue = notifications(berlin)[f"{DOMAIN}_{entry.entry_id}_overdue"]
    assert overdue["title"] == "Regeneration overdue"
    assert "on the due day (2026-10-12)" in overdue["message"]
    assert "last detected regeneration: 2026-10-05 02:30" in overdue["message"]


# ---------------------------------------------------------------- Korrekturen über die Eingaben
async def test_correction_inputs(berlin, freezer):  # noqa: F811
    entry = await setup_entry(berlin, freezer, "2026-10-13 12:00:00+02:00", **SMALL)
    low, overdue = (f"{DOMAIN}_{entry.entry_id}_{name}" for name in ("low_salt", "overdue"))
    last = "datetime.enthartungsanlage_letzte_regeneration_korrigieren"
    since = "number.enthartungsanlage_regenerationen_seit_nachfullen_korrigieren"
    await call(berlin, "set_value", "datetime", entity_id=last, datetime="2026-10-05T00:30:00+00:00")
    assert state(berlin, LAST) == "2026-10-05T00:30:00+00:00" == state(berlin, last)
    assert overdue in notifications(berlin) and state(berlin, TOTAL) == "0"  # das Datum allein zählt nichts
    with pytest.raises(ServiceValidationError) as err:
        await call(berlin, "set_value", "datetime", entity_id=last, datetime="2026-10-20T00:00:00+00:00")
    assert err.value.translation_key == "datetime_in_future"
    await call(berlin, "set_last_regeneration", datetime="2026-10-12 02:40:00")  # Ortszeit
    assert state(berlin, LAST) == "2026-10-12T00:40:00+00:00" and overdue not in notifications(berlin)
    await call(berlin, "set_value", "number", entity_id=since, value=3)
    assert float(state(berlin, STOCK)) == 5.0 and state(berlin, LEFT) == "1" and low in notifications(berlin)
    await call(berlin, "set_regenerations_since_refill", count=1)
    assert float(state(berlin, STOCK)) == 13.0 and float(state(berlin, since)) == 1
    assert state(berlin, TOTAL) == "3" and low in notifications(berlin)  # 3 = Warnschwelle
    await call(berlin, "set_value", "number", entity_id=since, value=0)
    assert float(state(berlin, STOCK)) == 17.0 and not notifications(berlin)


async def test_errors_name_the_reason(berlin, freezer):  # noqa: F811
    entry = await setup_entry(berlin, freezer, "2026-10-13 12:00:00+02:00")
    manager = berlin.data[DOMAIN][entry.entry_id]
    before = manager.model.to_dict()
    for invalid in (float("nan"), float("inf"), -float("inf")):
        for action in (manager.async_refill, manager.async_set_stock):
            with pytest.raises(ServiceValidationError) as err:
                await action(invalid)
            assert err.value.translation_key == "invalid_amount"
        with pytest.raises(ServiceValidationError) as err:
            manager.set_refill_input(invalid)
        assert err.value.translation_key == "invalid_amount"
    with pytest.raises(ServiceValidationError) as err:
        await manager.async_set_regens_since_refill(-1)
    assert err.value.translation_key == "negative_count"
    assert manager.model.to_dict() == before and manager.refill_input_kg == 0
    with pytest.raises(ServiceValidationError) as err:
        await call(berlin, "add_regeneration", config_entry="gibt-es-nicht")
    assert err.value.translation_key == "unknown_entry"
    assert err.value.translation_placeholders == {"entry_id": "gibt-es-nicht"}
    assert await berlin.config_entries.async_unload(entry.entry_id)
    with pytest.raises(ServiceValidationError) as err:
        await call(berlin, "add_regeneration")
    assert err.value.translation_key == "no_entry"


# ---------------------------------------------------------------- Zählerwerte und Neustart
@pytest.mark.parametrize(
    ("invalid", "unit"), [("nan", "L"), ("inf", "L"), ("-inf", "L"), ("-1", "L"), ("abc", "L"), ("1e308", "m³")]
)
async def test_invalid_reading_only_sets_a_new_baseline(berlin, freezer, invalid, unit):  # noqa: F811
    await setup_entry(berlin, freezer, "2026-10-06 02:01:00+02:00")
    await meter(berlin, freezer, "2026-10-06 02:02:00+02:00", invalid, unit)
    await meter(berlin, freezer, "2026-10-06 02:03:00+02:00", "1100")  # nur Bezugswert
    await meter(berlin, freezer, "2026-10-06 02:04:00+02:00", "1101")
    assert float(state(berlin, USAGE)) == 1.0


@pytest.mark.parametrize("unit", ["Eimer", None])
async def test_unit_lost_inside_the_window_only_sets_a_new_baseline(berlin, freezer, unit):  # noqa: F811
    await setup_entry(berlin, freezer, "2026-10-06 01:50:00+02:00")
    await meter(berlin, freezer, "2026-10-06 02:05:00+02:00", "1010")
    await meter(berlin, freezer, "2026-10-06 02:10:00+02:00", "2000", unit)
    await meter(berlin, freezer, "2026-10-06 02:30:00+02:00", "2200")  # nur Bezugswert
    await meter(berlin, freezer, "2026-10-06 02:40:00+02:00", "2250")
    assert float(state(berlin, USAGE)) == 60.0


async def test_outage_that_began_before_the_window_is_not_counted(berlin, freezer):  # noqa: F811
    await setup_entry(berlin, freezer, "2026-10-06 01:40:00+02:00")
    await meter(berlin, freezer, "2026-10-06 01:50:00+02:00", "unavailable")
    await meter(berlin, freezer, "2026-10-06 02:10:00+02:00", "1300")
    await meter(berlin, freezer, "2026-10-06 02:15:00+02:00", "1310")
    await tick(berlin, freezer, "2026-10-06 03:01:00+02:00")
    assert float(state(berlin, USAGE)) == 10.0 and state(berlin, TOTAL) == "0"


async def test_restart_inside_the_window_keeps_consumption(berlin, freezer):  # noqa: F811
    entry = await setup_entry(berlin, freezer, "2026-10-05 22:00:00+02:00")
    await meter(berlin, freezer, "2026-10-06 02:05:00+02:00", "1010")
    assert await berlin.config_entries.async_unload(entry.entry_id)
    await meter(berlin, freezer, "2026-10-06 02:40:00+02:00", "1052")
    assert await berlin.config_entries.async_setup(entry.entry_id)
    await tick(berlin, freezer, "2026-10-06 03:01:00+02:00")
    assert float(state(berlin, USAGE)) == 52.0 and state(berlin, TOTAL) == "1"


async def test_threshold_changed_during_the_window(berlin, freezer):  # noqa: F811
    entry = await setup_entry(berlin, freezer, "2026-10-05 22:00:00+02:00")
    await meter(berlin, freezer, "2026-10-06 02:10:00+02:00", "1030")
    berlin.config_entries.async_update_entry(entry, options={"threshold_l": 25})
    await berlin.async_block_till_done()
    assert float(state(berlin, USAGE)) == 30.0
    await tick(berlin, freezer, "2026-10-06 03:01:00+02:00")
    assert state(berlin, TOTAL) == "1"


# ---------------------------------------------------------------- Fehlerfälle
async def test_failed_evaluation_keeps_the_schedule(berlin, freezer, caplog):  # noqa: F811
    entry = await setup_entry(berlin, freezer, "2026-10-05 22:00:00+02:00")
    model = berlin.data[DOMAIN][entry.entry_id].model
    with patch.object(model, "evaluate_pending", side_effect=RuntimeError("kaputt")):
        await tick(berlin, freezer, "2026-10-06 03:01:00+02:00")
    assert "Evaluation of the time window failed" in caplog.text
    await meter(berlin, freezer, "2026-10-07 02:30:00+02:00", "1052")
    await tick(berlin, freezer, "2026-10-07 03:01:00+02:00")
    assert state(berlin, TOTAL) == "1"


async def test_failed_start_leaves_no_listeners_and_saves_nothing(berlin, freezer, hass_storage):  # noqa: F811
    freezer.move_to("2026-10-05 22:00:00+02:00")
    berlin.states.async_set(W, "1000", {"unit_of_measurement": "L"})
    entry = MockConfigEntry(domain=DOMAIN, data=DATA, title="Enthärtungsanlage")
    entry.add_to_hass(berlin)
    started = []

    def broken(self):
        started.append(self)
        raise RuntimeError("kaputt")

    with patch.object(SoftenerManager, "_publish", broken):
        assert not await berlin.config_entries.async_setup(entry.entry_id)
    assert entry.state is ConfigEntryState.SETUP_ERROR
    assert started[0]._unsubs == [] and started[0]._unsub_timer is None
    assert not berlin.data.get(DOMAIN) and f"{DOMAIN}.{entry.entry_id}" not in hass_storage


async def test_removing_the_entry_deletes_its_data(berlin, freezer, hass_storage):  # noqa: F811
    entry = await setup_entry(berlin, freezer, "2026-10-05 22:00:00+02:00")
    assert await berlin.config_entries.async_unload(entry.entry_id)
    assert f"{DOMAIN}.{entry.entry_id}" in hass_storage
    assert await berlin.config_entries.async_remove(entry.entry_id)
    assert f"{DOMAIN}.{entry.entry_id}" not in hass_storage


# ---------------------------------------------------------------- Prüfung der Einstellungen
@pytest.mark.parametrize("key", ["capacity_kg", "per_regen_kg", "initial_stock_kg", "threshold_l", "window_start_hour",
                                 "window_end_hour", "warn_remaining", "max_interval_days"])
@pytest.mark.parametrize("invalid", ["nan", "inf", "-inf", "1e999"])
def test_settings_reject_nonfinite_numbers(key, invalid):
    with pytest.raises(ValueError):
        config_flow._normalize({key: invalid})


def test_settings_are_converted_and_checked():
    data = config_flow._normalize({**DATA, "capacity_kg": "25", "threshold_l": 45.0, "window_start_hour": 2.0})
    assert data["capacity_kg"] == 25.0
    assert type(data["threshold_l"]) is int and type(data["window_start_hour"]) is int
    assert config_flow._validate(data) == {}
    for change, error in (
        ({"window_end_hour": 2}, "window_invalid"),
        ({"per_regen_kg": 30.0}, "per_regen_too_large"),
        ({"initial_stock_kg": 99.0}, "stock_too_large"),
        ({"clock_mode": "unsinn"}, "clock_mode_invalid"),
    ):
        assert config_flow._validate({**data, **change}) == {"base": error}


def test_missing_or_unknown_clock_mode_means_standard_time():
    data = {k: v for k, v in DATA.items() if k != "clock_mode"}
    for options, expected in (({}, "standard"), ({"clock_mode": "unsinn"}, "standard"), ({"clock_mode": "dst"}, "dst")):
        assert settings_from_entry(SimpleNamespace(data=data, options=options)).clock_mode == expected
