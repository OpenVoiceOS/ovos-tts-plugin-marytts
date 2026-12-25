# ovos-tts-plugin-marytts
<!-- agent-hint
covers: what the MaryTTS TTS plugin does, how to install it, its mycroft.conf keys and one Python example
source: ovos_tts_plugin_marytts/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

An [OpenVoiceOS](https://github.com/OpenVoiceOS) text-to-speech plugin that uses a [MaryTTS](https://github.com/marytts/marytts) server. The plugin sends the text to the server over HTTP and writes the WAV audio that the server returns. It synthesizes no audio itself, so you need a MaryTTS server on this machine or on your network.

## Install

```bash
uv pip install --prerelease=allow ovos-tts-plugin-marytts
```

Run the command in the environment that runs OpenVoiceOS. The flag is necessary because the stable release does not match a language tag such as `en-US` to a server locale such as `en_US`.

## Configuration

Start a [MaryTTS server](docs/server.md) first. Then add this block to `mycroft.conf` and restart OpenVoiceOS:

```json
{
  "tts": {
    "module": "ovos-tts-plugin-marytts",
    "ovos-tts-plugin-marytts": {
      "url": "http://localhost:59125"
    }
  }
}
```

The plugin asks the server for its voice list when it loads. It does not load if `url` is missing or the server does not answer.

| Key | Default | Effect |
| :--- | :--- | :--- |
| `url` | none (required) | The address of the server. The plugin adds `/voices` and `/process` to it, so write no `/` at the end. |
| `voice` | `cmu-slt-hsmm` | The voice for each request. The server must list it. |
| `lang` | the `lang` of `mycroft.conf` | The language of a request that gives none. |

The default voice is an American English voice. The plugin sends the configured voice for each language, so for another language set `voice` to a voice of that language. See [Voices and languages](docs/voices.md).

## Example

This example needs a server at the address, with the default voice.

```python
from ovos_tts_plugin_marytts import MaryTTS

engine = MaryTTS(config={"url": "http://localhost:59125"})
engine.get_tts("hello world", "hello.wav", lang="en-US")
```

`get_tts` writes `hello.wav`.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [The MaryTTS server](docs/server.md) | how to run a server, the requests that the plugin sends, and other servers |
| [Voices and languages](docs/voices.md) | how the plugin picks the voice and the locale |
| [Container image](docs/docker.md) | the plugin behind an HTTP server, with Docker Compose |
| [OpenVoiceOS technical manual](https://openvoiceos.github.io/beta-technical-manual/tts-plugins-reference/) | the reference of the OpenVoiceOS text-to-speech plugins |

## License

[Apache License 2.0](LICENSE).
