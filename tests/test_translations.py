"""Übersetzungen: alle Sprachen deckungsgleich, Fehlermeldungen und Meldungstexte vorhanden."""
import json
import os
import re
import unittest

# Home Assistant lädt nur genau passende Dateien: Diese Varianten sind Kopien der europäischen Texte
VARIANTS = {"es-419": "es", "pt-BR": "pt"}
LANGUAGES = ("de", "en", "es", "fr", "it", "pt", "uk")
BASE = os.path.join(os.path.dirname(__file__), "..", "custom_components", "water_softener_refill_sensor")


def _load(lang):
    with open(os.path.join(BASE, "translations", f"{lang}.json"), encoding="utf-8") as fh:
        return json.load(fh)


def _keys(node, prefix=""):
    for key, value in node.items():
        if isinstance(value, dict):
            yield from _keys(value, f"{prefix}{key}.")
        else:
            yield f"{prefix}{key}"


def _source():
    text = ""
    for name in os.listdir(BASE):
        if name.endswith(".py"):
            with open(os.path.join(BASE, name), encoding="utf-8") as fh:
                text += fh.read()
    return text


class Translations(unittest.TestCase):
    def test_all_files_are_checked(self):
        files = os.listdir(os.path.join(BASE, "translations"))
        self.assertEqual(sorted(files), sorted(f"{lang}.json" for lang in (*LANGUAGES, *VARIANTS)))

    def test_variants_equal_the_european_texts(self):
        for variant, lang in VARIANTS.items():
            self.assertEqual(_load(variant), _load(lang), variant)

    def test_same_keys(self):
        for lang in LANGUAGES:
            self.assertEqual(sorted(_keys(_load(lang))), sorted(_keys(_load("en"))), lang)

    def test_same_placeholders(self):
        english = dict(zip(_keys(_load("en")), _values(_load("en"))))
        for lang in LANGUAGES:
            data = _load(lang)
            for key, value in zip(_keys(data), _values(data)):
                self.assertTrue(value.strip(), f"{lang}: {key}")
                for pattern in (r"{(\w+)}", r"`([^`]+)`"):  # Platzhalter und Namen der Aktionen
                    self.assertEqual(
                        set(re.findall(pattern, value)), set(re.findall(pattern, english[key])), f"{lang}: {key}"
                    )

    def test_notifications_can_be_filled(self):
        values = dict.fromkeys(("name", "entity", "unit", "left", "stock", "capacity", "days", "due", "last"), "x")
        for lang in LANGUAGES:
            for key, issue in _load(lang)["issues"].items():
                self.assertNotRegex(issue["description"].format(**values), r"[{}]", f"{lang}: {key}")

    def test_notifications_name_the_entities_as_shown(self):
        entities = {
            "low_salt": [("number", "refill_amount"), ("button", "confirm_refill"), ("button", "confirm_full")],
            "no_regeneration": [("datetime", "last_regeneration_input")],
        }
        for lang in LANGUAGES:
            data = _load(lang)
            for issue, names in entities.items():
                for platform, key in names:
                    self.assertIn(data["entity"][platform][key]["name"], data["issues"][issue]["description"], lang)

    def test_every_service_error_has_a_text(self):
        used = set(re.findall(r'service_error\(\s*"(\w+)"', _source()))
        self.assertTrue(used)
        for lang in LANGUAGES:
            self.assertEqual(used, set(_load(lang)["exceptions"]), lang)

    def test_notification_texts(self):
        used = set(re.findall(r'"(unknown_unit|low_salt_one|low_salt|no_regeneration|regeneration_overdue)"', _source()))
        self.assertEqual(used, {"unknown_unit", "low_salt", "low_salt_one", "no_regeneration", "regeneration_overdue"})
        for lang in LANGUAGES:
            issues = _load(lang)["issues"]
            self.assertEqual(set(issues), used, lang)
            for issue in issues.values():
                self.assertEqual(set(issue), {"title", "description"})

    def test_clock_mode_options_match_logic(self):
        with open(os.path.join(BASE, "logic.py"), encoding="utf-8") as fh:
            modes = set(re.findall(r'^CLOCK_\w+ = "(\w+)"', fh.read(), re.M))
        self.assertEqual(modes, {"standard", "dst", "manual"})
        for lang in LANGUAGES:
            data = _load(lang)
            self.assertEqual(set(data["selector"]["clock_mode"]["options"]), modes, lang)
            for section, step in (("config", "user"), ("options", "init")):
                self.assertIn("clock_mode", data[section]["step"][step]["data"])
                self.assertIn("clock_mode", data[section]["step"][step]["data_description"])

    def test_config_errors_are_reachable(self):
        source = _source()
        for lang in LANGUAGES:
            data = _load(lang)
            for section in ("config", "options"):
                for key in data[section].get("error", {}):
                    self.assertIn(f'"{key}"', source, f"{lang}: {section}.error.{key}")
            # Fehler, die der Optionsfluss nicht erzeugen kann, stehen dort nicht
            self.assertNotIn("stock_too_large", data["options"]["error"])


def _values(node):
    for value in node.values():
        if isinstance(value, dict):
            yield from _values(value)
        else:
            yield value


if __name__ == "__main__":
    unittest.main()
