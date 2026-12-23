# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""The Molbo stories - Danish folk tales about the wise people of Mols,
retold from V. Fausbøll's 1862 edition (public domain) and told in every
language Emkay speaks, still as Danish Molbo stories.

Two ways in, the same stories:

- **A common reading provider.** With ovos-common-reading-pipeline-plugin
  (Emkay has it) "tell me a Molbo story" goes to the reading pipeline,
  which reads the story with bookmarks, pause and "continue". This skill
  announces its words (the kind of text "Molbo story", the collection,
  the titles), answers a search for a Molbo story with confidence 1.0
  and "tell me a story" with 0.9, like the other story providers.
- **Its own intents**, for an OpenVoiceOS without that pipeline.

Made for Emkay, works on any OpenVoiceOS. See README.md.
"""
import json
import random
from pathlib import Path

from ovos_bus_client.message import Message
from ovos_utils import classproperty
from ovos_utils.parse import match_one
from ovos_utils.process_utils import RuntimeRequirements
from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills import OVOSSkill

LOCALE = Path(__file__).resolve().parent / "locale"
SEARCH = "ovos.common_reading.search"
SEARCH_RESPONSE = "ovos.common_reading.search.response"
FETCH = "ovos.common_reading.fetch_content"
FETCH_RESPONSE = "ovos.common_reading.fetch_content.response"
PING = "ovos.common_reading.ping"
PONG = "ovos.common_reading.pong"
VOCABULARY = "ovos.common_reading.vocabulary"
VOCABULARY_GET = "ovos.common_reading.vocabulary.get"
#: the canonical name of the kind of text this provider reads
CONTENT_TYPE = "molbo"
#: how close a collection_hint must be to one of its names (the pipeline's advice)
HINT_THRESHOLD = 0.85
#: a story asked for by name (or "a Molbo story"), and "tell me a story"
CONFIDENT, ANY_STORY = 1.0, 0.9
#: the original text is Danish; every other language is a translation
ORIGINAL = "da"
#: a story is not told again until this share of them has been told
REPEAT_AFTER = 0.7
#: the face's expressions (ovos-gui-web draws them; other GUIs ignore the message)
FACE = "ovos.face.expression"


def folders():
    """The languages with the stories in them. OVOS Localize sends a new language one
    file at a time, so a folder may have only some of its texts yet."""
    return sorted(p for p in LOCALE.iterdir()
                  if (p / "stories.json").is_file() and (p / "molbo.json").is_file())


def folder_for(lang):
    """locale/<lang> for "da-dk", "da-DK" or "da" - or None."""
    lang = (lang or "").lower().replace("_", "-")
    for p in folders():
        if p.name.lower() == lang:
            return p
    short = lang.split("-")[0]
    return next((p for p in folders() if p.name.lower().split("-")[0] == short), None)


def load(lang):
    """(stories.json, molbo.json) in `lang`, or (None, None)."""
    folder = folder_for(lang)
    if folder is None:
        return None, None
    read = lambda name: json.loads((folder / name).read_text(encoding="utf-8"))
    return read("stories.json"), read("molbo.json")


def normalize(text):
    return " ".join("".join(c if c.isalnum() else " " for c in (text or "").lower()).split())


def find(stories, phrase):
    """The story `phrase` names (its title, or a word of it like "the
    stork"), or None."""
    said = f" {normalize(phrase)} "
    if not said.strip():
        return None
    for story_id, story in stories["stories"].items():
        title = normalize(story["title"])
        if f" {title} " in said or (len(said.strip()) > 3 and said.strip() in title):
            return story_id
    for story_id, story in stories["stories"].items():
        if any(f" {normalize(w)} " in said for w in story["words"]):
            return story_id
    return None


class MolboSkill(OVOSSkill):

    @classproperty
    def runtime_requirements(self):
        return RuntimeRequirements(
            internet_before_load=False, network_before_load=False,
            requires_internet=False, requires_network=False,
            no_internet_fallback=True, no_network_fallback=True)

    def initialize(self):
        self.add_event(SEARCH, self.handle_search)
        self.add_event(f"{FETCH}.{self.skill_id}", self.handle_fetch)
        self.add_event(PING, self.handle_ping)
        self.add_event(VOCABULARY_GET, self.handle_vocabulary_get)
        self.announce()

    def shutdown(self):
        self.bus.emit(Message(VOCABULARY, {"skill_id": self.skill_id, "remove": True}))
        super().shutdown()

    # -- which story ------------------------------------------------------------

    def _recent(self):
        return list(self.settings.get("recent") or [])

    def next_story(self, stories):
        """A story not told lately."""
        ids = list(stories["stories"])
        recent = self._recent()
        fresh = [i for i in ids if i not in recent] or ids
        return random.choice(fresh)

    def told(self, story_id, stories):
        recent = [r for r in self._recent() if r != story_id] + [story_id]
        self.settings["recent"] = recent[-max(1, int(len(stories["stories"]) * REPEAT_AFTER)):]

    # -- by voice (without the reading pipeline) --------------------------------

    @intent_handler("tell.intent")
    def handle_tell(self, message):
        """"Tell me a Molbo story"."""
        self._tell(None)

    @intent_handler("story.intent")
    def handle_story(self, message):
        """"Tell me the Molbo story about the stork"."""
        stories, texts = load(self.lang)
        story_id = find(stories, message.data.get("story", ""))
        if story_id is None:
            self.speak(texts["say"]["not_found"].format(titles=self._titles(stories, texts)))
            return
        self._tell(story_id)

    def _tell(self, story_id):
        stories, texts = load(self.lang)
        say = texts["say"]
        first = not self.settings.get("heard_intro")
        story_id = story_id or self.next_story(stories)
        story = stories["stories"][story_id]
        self.told(story_id, stories)
        self.settings["heard_intro"] = True
        lead = (stories["intro"] + " ") if first else ""
        self.speak(lead + say["title"].format(title=story["title"]) + " " + story["text"], wait=True)
        self._face("laughing")                      # the end of the story
        if self.ask_yesno(say["another"]) == "yes":
            self._tell(None)

    def _face(self, name, seconds=3):
        """The face for a moment - a laugh when a story is over."""
        self.bus.emit(Message(FACE, {"name": name, "seconds": seconds}))

    @intent_handler("about.intent")
    def handle_about(self, message):
        """"Who are the Molboes?"."""
        stories, texts = load(self.lang)
        self.speak(stories["intro"] + " " + texts["say"]["ask_for_one"])

    @intent_handler("list.intent")
    def handle_list(self, message):
        """"Which Molbo stories do you know?"."""
        stories, texts = load(self.lang)
        self.speak(texts["say"]["list"].format(count=len(stories["stories"]),
                                               titles=self._titles(stories, texts)))

    def _titles(self, stories, texts):
        titles = [s["title"] for s in stories["stories"].values()]
        return ", ".join(titles[:-1]) + f" {texts['say']['and']} " + titles[-1]

    # -- the common reading provider ----------------------------------------------

    def announce(self, langs=None):
        """Tell the reading pipeline what this provider reads, per language."""
        for folder in folders():
            if langs and folder.name.lower() not in langs:
                continue
            stories, texts = load(folder.name)
            self.bus.emit(Message(VOCABULARY, {
                "skill_id": self.skill_id, "lang": folder.name.lower(),
                "content_types": {CONTENT_TYPE: texts["content_type"]},
                "collections": texts["collections"],
                "titles": [s["title"] for s in stories["stories"].values()]}))

    def handle_vocabulary_get(self, message):
        langs = [lang.lower() for lang in (message.data.get("langs") or [])]
        self.announce(langs or None)

    def handle_search(self, message):
        """Answer a search for a Molbo story - or, as a story provider, for
        "tell me a story" - in the language it was asked in."""
        data = message.data or {}
        stories, texts = load(data.get("lang"))
        if stories is None:
            return
        hint, content_type, phrase = data.get("collection_hint"), data.get("content_type"), data.get("phrase")
        named = False
        if hint:
            best = match_one(normalize(hint), [normalize(c) for c in texts["collections"]])
            if best[1] < HINT_THRESHOLD:
                return
            named = True
        if content_type not in (None, "story", CONTENT_TYPE):
            return
        named = named or content_type == CONTENT_TYPE
        story_id = find(stories, phrase) if phrase else None
        if phrase and story_id is None and not named:
            return
        confidence = CONFIDENT if story_id or named else ANY_STORY
        story_id = story_id or self.next_story(stories)
        self.bus.emit(message.reply(SEARCH_RESPONSE, {
            "skill_id": self.skill_id, "content_id": story_id,
            "title": stories["stories"][story_id]["title"],
            "collection": texts["collection"], "source": texts["source"],
            "confidence": confidence,
            "machine_translated": folder_for(data.get("lang")).name.split("-")[0] != ORIGINAL}))

    def handle_fetch(self, message):
        """The story, as paragraphs - the first time with who the Molboes are."""
        data = message.data or {}
        stories, _ = load(data.get("lang"))
        story = (stories or {"stories": {}})["stories"].get(data.get("content_id"))
        if story is None:
            self.bus.emit(message.reply(FETCH_RESPONSE, {"paragraphs": []}))
            return
        self.told(data["content_id"], stories)
        paragraphs = [story["text"]]
        if not self.settings.get("heard_intro"):
            self.settings["heard_intro"] = True
            paragraphs.insert(0, stories["intro"])
        self.bus.emit(message.reply(FETCH_RESPONSE, {"paragraphs": paragraphs}))

    def handle_ping(self, message):
        _, texts = load((message.data or {}).get("lang"))
        if texts is not None:
            self.bus.emit(message.reply(PONG, {"skill_id": self.skill_id, "collection": texts["collection"]}))
