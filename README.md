# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-molbo/main/icon.png' card_color='#B5651D' width='50' height='50' style='vertical-align:bottom'/> Molbo stories

The old Danish Molbo stories about the wise people of Mols – who sink the church bell to hide it from the enemy and cut a notch in the boat to find it again – retold from the 1862 edition and told in every language Emkay speaks, still as Danish Molbo stories. Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

> **Alpha** – out and in the store, still young. Tell us what you think.

## Examples

- "Tell me a Molbo story"
- "Tell me the Molbo story about the stork"
- "Who are the Molboes?"
- "Which Molbo stories do you know?"

## The stories

Ten of the seventeen stories in V. Fausbøll's edition, the ones that suit the whole family:

| | Danish title | English title |
|---|---|---|
| 1 | Spegesilden og ålen | The herring and the eel |
| 2 | Pølsen bag kisten | The sausage behind the chest |
| 3 | Bøssen og månen | The gun and the moon |
| 4 | Kirkeklokken | The church bell |
| 5 | Storken i kornet | The stork in the corn |
| 6 | Det tørstige træ | The thirsty tree |
| 7 | Næserne | The noses |
| 8 | Benene | The legs |
| 9 | Lommeuret | The pocket watch |
| 10 | Ham uden hoved | The man without a head |

The first time, a story starts with who the Molboes are: they live on Mols in eastern Jutland, near Ebeltoft, and Danes have told stories about them since the first collection was printed in 1771. It doesn't tell a story again until most of the others have been told.

## How it works

**With the reading pipeline** ([ovos-common-reading-pipeline-plugin](https://github.com/andlo/ovos-common-reading-pipeline-plugin), which Emkay has), "tell me a Molbo story" starts with a reading verb, so the pipeline takes it – and reads the story with a bookmark, *pause* and *continue*, like the Andersen and Grimm tales. This skill is a provider for it:

- it announces its words in every language: the kind of text *Molbo story* (`molbo`), the collection (*the Molboes*, *Mols*) and the titles, so "tell me the thirsty tree" works too
- a Molbo story asked for by kind, collection or title is answered with confidence 1.0; "tell me a story" with 0.9, like the other story providers, so a Molbo story is sometimes the story you get
- it answers *ping* and *fetch* as the protocol says; the end of a story names the source

**Without the pipeline** it has its own intents for the same sentences, tells the story itself and asks if you want another. When a story is over the face laughs for a moment (`ovos.face.expression`, drawn by [ovos-gui-web](https://github.com/emkay-voice/ovos-gui-web); a GUI without faces ignores it). "Who are the Molboes?" is facts, so it gets none.

No settings, nothing to set up, nothing fetched from the net.

## Languages

ca-ES, da-DK, de-DE, en-US, es-ES, eu-ES, fr-FR, gl-ES, it-IT, nb-NO, nl-NL, pt-BR, pt-PT and sv-SE – the stories, the titles and everything it says and hears. They stay Danish stories in every language: Mols, Aarhus and Ebeltoft keep their names.

The Danish stories are retold in modern Danish from the 1862 text. Every other language is a machine translation of them, and the reading pipeline says so before a story. Corrections are very welcome, via [OVOS Localize](https://openvoiceos.github.io/ovos-localize/) or a pull request.

## Where the stories come from

*Beretning om de vidtbekjendte Molboers vise Gjerninger og tappre Bedrifter*, edited by V. Fausbøll (Copenhagen, 1862), digitised by the Royal Danish Library (Det Kgl. Bibliotek), which marks it free of copyright ([Public Domain Mark](https://creativecommons.org/publicdomain/mark/1.0/)). The stories here are new retellings of that text, not copies of later retellings.

## Development

```
pip install -e ".[test]"
pytest tests
python tools/golden.py     # test/end2end/golden_utterances_<lang>.jsonl from the .intent files
```

A request for a story goes through the reading pipeline in Emkay, not to this skill's own intent, so those golden rows name only the skill, as the other reading providers' rows do.

## Category

**Entertainment**

## Tags

#stories #molbo #denmark #folktales #kids #family #offline #commonreading

## Questions and ideas

Ask, share an idea or show what you made in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-molbo/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.

The stories are retold from V. Fausbøll's 1862 edition, digitised by the Royal Danish Library and free of copyright.
