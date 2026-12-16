"""The face laughs when a story is over - and nowhere else."""
from ovos_bus_client.message import Message

from conftest import sent
from ovos_skill_molbo import FACE


def test_a_laugh_when_the_story_is_over(skill):
    skill.lang = "en-US"
    log = []
    skill.speak = lambda text, *a, **k: log.append(("say", text, k.get("wait")))
    skill.ask_yesno = lambda prompt, *a, **k: (log.append(("ask", prompt, None)), "no")[1]
    emit = skill.bus.emit
    skill.bus.emit = lambda m: (log.append(("face", m.data["name"], m.data["seconds"])) if m.msg_type == FACE
                                else None, emit(m))[1]
    skill.handle_story(Message("x", {"story": "the stork"}))
    kinds = [k for k, *_ in log]
    assert kinds == ["say", "face", "ask"]                 # after the story, before "another?"
    assert log[0][2] is True                               # the story is over before the laugh
    assert log[1][1:] == ("laughing", 3)


def test_one_laugh_per_story(skill):
    skill.lang = "da-DK"
    skill.replies = ["yes", "no"]
    skill.handle_tell(None)
    assert [m.data["name"] for m in sent(skill, FACE)] == ["laughing", "laughing"]


def test_who_the_molboes_are_is_facts(skill):
    skill.lang = "en-US"
    skill.handle_about(None)
    skill.handle_list(None)
    skill.handle_story(Message("x", {"story": "an elephant"}))       # not found
    assert sent(skill, FACE) == []
