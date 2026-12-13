"""Every language has every story and every text."""
import re

from conftest import LANGS, ROOT, load

FIELD = re.compile(r"\{(\w+)\}")


def test_languages_are_emkays():
    assert LANGS == ["ca-ES", "da-DK", "de-DE", "en-US", "es-ES", "eu-ES", "fr-FR", "gl-ES",
                     "it-IT", "nb-NO", "nl-NL", "pt-BR", "pt-PT", "sv-SE"]


def test_every_language_has_every_story_and_text():
    da = load(ROOT / "locale/da-DK/stories.json")
    texts = load(ROOT / "locale/en-US/molbo.json")
    for lang in LANGS:
        stories = load(ROOT / f"locale/{lang}/stories.json")
        assert stories["intro"]
        assert set(stories["stories"]) == set(da["stories"]), lang
        for story_id, story in stories["stories"].items():
            assert story["title"] and story["words"] and len(story["text"].split()) > 80, (lang, story_id)
        mine = load(ROOT / f"locale/{lang}/molbo.json")
        assert set(mine) == set(texts) and set(mine["say"]) == set(texts["say"]), lang
        for key, value in texts["say"].items():
            assert set(FIELD.findall(mine["say"][key])) == set(FIELD.findall(value)), (lang, key)
        for intent in ("tell", "story", "about", "list"):
            assert (ROOT / f"locale/{lang}/{intent}.intent").read_text(encoding="utf-8").strip(), (lang, intent)
        assert "{story}" in (ROOT / f"locale/{lang}/story.intent").read_text(encoding="utf-8"), lang
        assert load(ROOT / f"locale/{lang}/skill.json")["skill_id"] == "ovos-skill-molbo.emkay-voice"


def test_golden_utterances():
    for lang in LANGS:
        lines = (ROOT / f"test/end2end/golden_utterances_{lang}.jsonl").read_text(encoding="utf-8").splitlines()
        assert len([l for l in lines if l.strip()]) >= 8, lang
