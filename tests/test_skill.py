"""The skill by voice, and as a common reading provider."""
from ovos_bus_client.message import Message

from conftest import sent
from ovos_skill_molbo import find, load


def search(skill, **data):
    data.setdefault("lang", "da-DK")
    skill.handle_search(Message("ovos.common_reading.search", data))
    return [m.data for m in sent(skill, "ovos.common_reading.search.response")]


def test_find_a_story_by_its_words():
    stories, _ = load("da-dk")
    assert find(stories, "storken") == "stork"
    assert find(stories, "kirkeklokken") == "bell"
    assert find(stories, "det tørstige træ") == "tree"
    assert find(stories, "en elefant") is None
    en, _ = load("en")
    assert find(en, "the stork") == "stork"


def test_first_story_comes_with_who_the_molboes_are(skill):
    skill.lang = "da-DK"
    skill.replies = ["no"]
    skill.handle_tell(None)
    assert skill.said[0].startswith("Molboerne bor på Mols")
    assert skill.said[1] == "Skal jeg fortælle en til?"
    skill.said.clear()
    skill.replies = ["yes", "no"]
    skill.handle_tell(None)
    assert not skill.said[0].startswith("Molboerne bor på Mols")
    assert len(skill.said) == 4          # a story, "another?", a second story, "another?"
    assert skill.said[0] != skill.said[2]


def test_named_story(skill):
    skill.lang = "en-US"
    skill.settings["heard_intro"] = True
    skill.replies = ["no"]
    skill.handle_story(Message("x", {"story": "the stork"}))
    assert skill.said[0].startswith("The stork in the corn.")
    skill.handle_story(Message("x", {"story": "an elephant"}))
    assert skill.said[-1].startswith("I don't know that Molbo story. I know The herring and the eel,")


def test_about_and_list(skill):
    skill.lang = "en-US"
    skill.handle_about(None)
    assert skill.said[-1].endswith("Say: tell me a Molbo story.")
    skill.handle_list(None)
    assert skill.said[-1].startswith("I know 10 Molbo stories: ")


def test_vocabulary_for_every_language(skill):
    words = {m.data["lang"]: m.data for m in sent(skill, "ovos.common_reading.vocabulary")}
    assert len(words) == 14
    assert "molbohistorie" in words["da-dk"]["content_types"]["molbo"]
    assert "Storken i kornet" in words["da-dk"]["titles"]
    skill.bus.sent.clear()
    skill.handle_vocabulary_get(Message("ovos.common_reading.vocabulary.get", {"langs": ["en-us"]}))
    assert [m.data["lang"] for m in sent(skill, "ovos.common_reading.vocabulary")] == ["en-us"]


def test_search_a_molbo_story(skill):
    answer = search(skill, content_type="molbo")[-1]
    assert answer["confidence"] == 1.0 and answer["collection"] == "Molbohistorierne"
    assert answer["machine_translated"] is False
    answer = search(skill, content_type="molbo", phrase="storken")[-1]
    assert answer["content_id"] == "stork" and answer["title"] == "Storken i kornet"


def test_search_by_collection_and_title(skill):
    assert search(skill, collection_hint="molboerne")[-1]["confidence"] == 1.0
    assert len(search(skill, collection_hint="grimm")) == 1         # not ours: no new answer
    assert search(skill, phrase="kirkeklokken")[-1]["content_id"] == "bell"
    assert len(search(skill, phrase="den lille havfrue")) == 2


def test_any_story_and_other_kinds(skill):
    assert search(skill, content_type="story")[-1]["confidence"] == 0.9
    before = len(sent(skill, "ovos.common_reading.search.response"))
    search(skill, content_type="horoscope")
    search(skill, content_type="story", lang="ja-JP")
    assert len(sent(skill, "ovos.common_reading.search.response")) == before


def test_translated_languages_say_so(skill):
    assert search(skill, content_type="molbo", lang="en-US")[-1]["machine_translated"] is True


def test_fetch_and_ping(skill):
    skill.handle_fetch(Message(f"ovos.common_reading.fetch_content.{skill.skill_id}",
                               {"content_id": "stork", "lang": "en-US"}))
    paragraphs = sent(skill, "ovos.common_reading.fetch_content.response")[-1].data["paragraphs"]
    assert paragraphs[0].startswith("The Molboes live on Mols") and paragraphs[1].startswith("One summer")
    skill.handle_fetch(Message(f"ovos.common_reading.fetch_content.{skill.skill_id}",
                               {"content_id": "stork", "lang": "en-US"}))
    assert len(sent(skill, "ovos.common_reading.fetch_content.response")[-1].data["paragraphs"]) == 1
    skill.handle_fetch(Message("x", {"content_id": "nope", "lang": "en-US"}))
    assert sent(skill, "ovos.common_reading.fetch_content.response")[-1].data["paragraphs"] == []
    skill.handle_ping(Message("ovos.common_reading.ping", {"lang": "sv-SE"}))
    assert sent(skill, "ovos.common_reading.pong")[-1].data["collection"] == "Molbohistorierna"


def test_a_language_with_only_some_texts_is_left_out(skill, tmp_path, monkeypatch):
    """OVOS Localize sends a new language one file at a time: the skill still starts, without it."""
    import shutil

    import ovos_skill_molbo as molbo
    shutil.copytree(molbo.LOCALE, tmp_path / "locale")
    (tmp_path / "locale" / "xx").mkdir()
    (tmp_path / "locale" / "xx" / "tell.intent").write_text("x\n", encoding="utf-8")
    monkeypatch.setattr(molbo, "LOCALE", tmp_path / "locale")
    skill.bus.sent.clear()
    skill.announce()
    told = {m.data["lang"] for m in sent(skill, molbo.VOCABULARY)}
    assert "da-dk" in told and "xx" not in told
    assert molbo.load("xx") == (None, None)
