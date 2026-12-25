# Voices and languages
<!-- agent-hint
covers: how the plugin reads the voice list, picks the voice and matches a language tag to a server locale
source: ovos_tts_plugin_marytts/__init__.py, test/test_lang_matching.py
generated: no
verify: python3 docs/check_examples.py
see: server.md
-->

The server decides which voices and languages exist. This page shows how the plugin picks one of each for a request.

## The voice list

```bash
curl http://localhost:59125/voices
```

Use the first field of a line as the value of `voice`. The second field is the locale of that voice.

The plugin reads this list when it loads. Restart OpenVoiceOS after you change the voices of the server.

## Voice

The voice of a request is the `voice` argument of `get_tts`, or else the `voice` of the configuration, or else `cmu-slt-hsmm`.

A voice that the server does not list raises `ValueError` at synthesis. The plugin loads without this check.

The plugin does not compare the voice with the locale. It sends the configured voice for each language. For a language other than English, set `voice` to a voice with a locale of that language.

## Language

The language of a request is the `lang` argument of `get_tts`. `ovos-audio` gives the language of the session. A request with no language uses the `lang` of the configuration.

The plugin finds the server locale for that tag:

1. It takes the locale that is the same tag. Letter case and the `-` or `_` separator make no difference.
2. If there is none, `closest_lang` from [ovos-spec-tools](https://github.com/OpenVoiceOS/ovos-spec-tools) picks the nearest locale within its default distance limit.
3. If no locale is near enough, `get_tts` raises `ValueError`.

The tests of this repository fix these results:

| Requested tag | Server locales | `LOCALE` sent |
| :--- | :--- | :--- |
| `EN-us` | `en_US` | `en_US` |
| `en-AU` | `en_US`, `en_GB`, `de` | `en_GB` |
| `pt` | `pt_BR`, `en_US` | `pt_BR` |
| `pt-PT` | `pt_BR`, `en_US` | `pt_BR` |
| `en-US` | `en` | `en` |
| `fr-FR` | `en_US`, `de` | none |

## From Python

```python
from ovos_tts_plugin_marytts import MaryTTS

engine = MaryTTS(config={"url": "http://localhost:59125"})
print(engine.available_languages)
print(engine.match_lang("en-AU"))
engine.get_tts("hello world", "hello.wav", lang="en-GB", voice="dfki-spike-hsmm")
```

`available_languages` is the set of locales as the server spells them. `match_lang` returns one of them, or `None`. `update_voice_list` reads `/voices` again and adds each voice and locale that it finds.

---
[← The MaryTTS server](server.md) · [Home](index.md) · [Next →](docker.md)
