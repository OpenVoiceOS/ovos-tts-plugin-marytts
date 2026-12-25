# Container image
<!-- agent-hint
covers: the container that serves the plugin with ovos-tts-server, the Compose file and the two build arguments
source: Dockerfile, docker-compose.yml, .github/workflows/docker.yml
generated: no
verify: python3 docs/check_examples.py
see: server.md
-->

The `Dockerfile` puts the plugin behind [ovos-tts-server](https://github.com/OpenVoiceOS/ovos-tts-server), an HTTP server with ElevenLabs-compatible routes, among others. The image contains no MaryTTS server.

## Run with Compose

`docker-compose.yml` starts two services:

| Service | Image | Port |
| :--- | :--- | :--- |
| `marytts` | `synesthesiam/marytts:5.2` | 59125 |
| `marytts-tts` | `ghcr.io/openvoiceos/ovos-tts-plugin-marytts:latest` | 9666 |

From a clone of this repository:

```bash
docker build -t ghcr.io/openvoiceos/ovos-tts-plugin-marytts:latest .
docker compose up
```

The first command builds the image from your clone, with the name that the Compose file uses.

The plugin asks for the voice list when the container starts. If the MaryTTS server does not answer yet, the container stops, and Compose starts it again.

Then ask for speech:

```bash
curl "http://localhost:9666/v2/synthesize?utterance=hello" -o hello.wav
```

The query parameters `lang` and `voice` set the language and the voice of one request.

## Another server or voice

The build writes the server address and the voice into the `mycroft.conf` of the image. Two build arguments set them:

| Build argument | Default |
| :--- | :--- |
| `MARYTTS_URL` | `http://marytts:59125` |
| `MARYTTS_VOICE` | `cmu-slt-hsmm` |

```bash
docker build --build-arg MARYTTS_URL=http://my-marytts:59125 \
             --build-arg MARYTTS_VOICE=dfki-spike-hsmm -t marytts-tts .
docker run -p 9666:9666 marytts-tts
```

The container must reach the address. Inside a container, `localhost` is the container itself.

## Published image

The `docker` workflow publishes images to `ghcr.io/openvoiceos/ovos-tts-plugin-marytts`. A push to the `dev` branch gets the tag `dev`.

---
[← Voices and languages](voices.md) · [Home](index.md)
