# ovos-tts-plugin-marytts

OpenVoiceOS text-to-speech plugin that is an HTTP client of a MaryTTS server.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_tts_plugin_marytts/__init__.py` | the whole plugin, class `MaryTTS` |
| `ovos_tts_plugin_marytts/version.py` | the version, written by the release workflows |
| `test/test_lang_matching.py` | the match of language tags to server locales, with a mocked server |
| `Dockerfile`, `docker-compose.yml` | the plugin behind `ovos-tts-server`, with a MaryTTS service |
| `docs/` | user pages, index in `docs/index.md`, and the script that checks them |

The entry point is `ovos-tts-plugin-marytts` in the group `opm.tts` (`pyproject.toml`).

## Setup, test and lint

```bash
uv venv && uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
.venv/bin/pytest test -v      # .github/workflows/build-tests.yml
uvx ruff check                # .github/workflows/lint.yml
python3 docs/check_examples.py
```

The lint job reports ruff findings and does not fail on them. It fails when actionlint finds a problem in `.github/workflows/`.

Other pull request checks: `opm-check.yml` (the entry point loads), `license_check.yml`, `pip_audit.yml`, `repo-health.yml` and `release-preview.yml`. `docker.yml` builds the image when `Dockerfile`, `.dockerignore`, `pyproject.toml` or the workflow changes.

## Rules

- Open pull requests against `dev`.
- Do not edit the version in `version.py`. Keep its `START_VERSION_BLOCK` and `END_VERSION_BLOCK` lines.
- A match of a language tag prefers the exact tag, then the nearest locale, and returns the server spelling. `test/test_lang_matching.py` enforces this.
- `docs/check_examples.py` compares the pages with the source, the test, the `Dockerfile` and the Compose file. Change the page in the same commit as the code.
