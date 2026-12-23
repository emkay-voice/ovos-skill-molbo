"""Shared fixtures. The package is installed (pip install -e .), so it is
imported as ovos_skill_molbo."""
import itertools
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

_TMP = tempfile.mkdtemp(prefix="molbo-tests-")
os.environ["XDG_CONFIG_HOME"] = os.path.join(_TMP, "config")
os.environ["XDG_DATA_HOME"] = os.path.join(_TMP, "data")

import pytest  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
#: Emkay's languages (emkay-voice/design's languages.json) have every text. Other
#: languages come one file at a time from OVOS Localize, so they may be partial.
LANGS = ["ca-ES", "da-DK", "de-DE", "en-US", "es-ES", "eu-ES", "fr-FR", "gl-ES", "it-IT", "nb-NO", "nl-NL",
         "pt-BR", "pt-PT", "sv-SE"]
_ids = itertools.count(1)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


@pytest.fixture
def skill():
    from ovos_utils.fakebus import FakeBus
    from ovos_skill_molbo import MolboSkill
    MolboSkill.__del__ = lambda self: None
    # the language normally comes with what was said; here a test sets it
    MolboSkill.lang = property(lambda self: getattr(self, "_test_lang", "en-US"),
                               lambda self, value: setattr(self, "_test_lang", value))
    bus = FakeBus()
    bus.sent = []
    original_emit = bus.emit

    def emit(message):
        bus.sent.append(message)
        return original_emit(message)
    bus.emit = emit
    s = MolboSkill(bus=bus, skill_id=f"ovos-skill-molbo.test{next(_ids)}")
    s.settings.clear()
    s.said, s.replies = [], []
    s.speak = lambda text, *a, **k: s.said.append(text)
    s.ask_yesno = lambda prompt, *a, **k: (s.said.append(prompt), s.replies.pop(0) if s.replies else None)[1]
    yield s
    s.shutdown()


def sent(skill, msg_type):
    return [m for m in skill.bus.sent if m.msg_type == msg_type]
