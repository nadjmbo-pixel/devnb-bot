from __future__ import annotations

from bot.services.i18n import LANGUAGE_NAMES, TRANSLATIONS, language_name, t


def test_both_languages_have_the_same_keys() -> None:
    arabic = set(TRANSLATIONS["ar"])
    english = set(TRANSLATIONS["en"])
    assert arabic == english, f"Missing: {arabic ^ english}"


def test_no_empty_translations() -> None:
    for lang, values in TRANSLATIONS.items():
        for key, value in values.items():
            assert value.strip(), f"{lang}.{key} is empty"


def test_formatting_and_fallback() -> None:
    assert "Ahmed" in t("ar", "welcome", name="Ahmed")
    assert "Ahmed" in t("en", "welcome", name="Ahmed")
    assert t("ar", "does_not_exist") == "does_not_exist"
    assert t("xx", "yes") == TRANSLATIONS["ar"]["yes"]


def test_language_names() -> None:
    assert language_name("ar") == "العربية"
    assert language_name("en") == "English"
    assert set(LANGUAGE_NAMES) == {"ar", "en"}
