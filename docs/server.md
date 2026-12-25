# The MaryTTS server
<!-- agent-hint
covers: how to run a server for the plugin, the two HTTP requests that the plugin sends, and other compatible servers
source: ovos_tts_plugin_marytts/__init__.py, docker-compose.yml, test/test_lang_matching.py
generated: no
verify: python3 docs/check_examples.py
see: voices.md, docker.md
-->

The plugin is a client of a server that speaks the MaryTTS HTTP protocol. This page shows how to run one and what the plugin asks of it.

## Run a server

```bash
docker run -it -p 59125:59125 synesthesiam/marytts:5.2
```

Then set `url` to `http://localhost:59125`, or to the address of the machine that runs the container. Ask the server for its voices:

```bash
curl http://localhost:59125/voices
```

A comment in `docker-compose.yml` gives 19 HSMM voices for 8 languages for this image. For the options of the image, see [synesthesiam/docker-marytts](https://github.com/synesthesiam/docker-marytts).

## Requests of the plugin

| Request | When | Timeout |
| :--- | :--- | :--- |
| `GET /voices` | the plugin loads | 5 s |
| `GET /process` | each synthesis | 10 s |

The plugin adds the path to the `url` of the configuration.

### `/voices`

The answer has one voice on each line, as four fields with spaces between them. The plugin reads the first field as the voice and the second as the locale:

```text
cmu-slt-hsmm en_US female hmm
bits1-hsmm de female hmm
dfki-spike-hsmm en_GB male hmm
```

A line with another number of fields, or an empty answer, stops the load with `ValueError`.

### `/process`

| Parameter | Value |
| :--- | :--- |
| `LOCALE` | the server locale that matches the language |
| `VOICE` | the voice |
| `INPUT_TEXT` | the sentence |
| `INPUT_TYPE` | `TEXT` |
| `OUTPUT_TYPE` | `AUDIO` |
| `AUDIO` | `WAVE` |

The plugin writes the body of the answer to the WAV file. An HTTP error status raises `requests.HTTPError`.

The plugin declares no SSML tags, so `ovos-audio` removes the SSML tags before the synthesis.

## When a synthesis fails

`ovos-audio` speaks with the engine that `tts.fallback_module` names when a synthesis of this plugin fails.

## Other servers

Another server must answer the two requests above, with four fields on each line of `/voices`.

[Larynx](https://github.com/rhasspy/larynx#marytts-compatible-api) has a MaryTTS-compatible API with four fields on each line of `/voices`. Set `url` to the address of that API. Set `voice` to the first field of a line, with the quality suffix. The default voice is not a Larynx voice.

[OpenTTS](https://github.com/synesthesiam/opentts#marytts-compatible-endpoint) does not work with this plugin. Its `/voices` answer has only the voice name on each line, so the plugin stops the load with `ValueError`.

---
[Home](index.md) · [Next →](voices.md)
