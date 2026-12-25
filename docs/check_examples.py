"""Compare the pages with the files that they describe. Exit 1 on a difference.

    python3 docs/check_examples.py

It reads the files as text or as a syntax tree. It imports no code of the package
and runs no command of the pages.
"""
import ast
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


README, INDEX = read("README.md"), read("docs/index.md")
SERVER, VOICES, DOCKER = read("docs/server.md"), read("docs/voices.md"), read("docs/docker.md")
PAGES = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8")
         for p in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]}
errors, compared = [], []


def check(what, source, page):
    compared.append(what)
    if source != page:
        errors.append(f"{what}\n  source: {source}\n  page:   {page}")


def table(text, header):
    """The cells of each row of the table that starts with this header."""
    body = text.split(f"\n{header}\n")[1].split("\n\n")[0]
    return [[c.strip().replace("`", "") for c in row.strip("|").split("|")] for row in body.splitlines()[1:]]


def blocks(text, kind):
    return re.findall(rf"^```{kind}\n(.*?)\n```$", text, re.S | re.M)


plugin = ast.parse(read("ovos_tts_plugin_marytts/__init__.py"))
cls = next(n for n in plugin.body if isinstance(n, ast.ClassDef) and n.name == "MaryTTS")
methods = {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef)}
entry_points = tomllib.loads(read("pyproject.toml"))["project"]["entry-points"]["opm.tts"]
entry_point = next(iter(entry_points))

# config keys and their defaults
keys, defaults = set(), {}
for node in ast.walk(cls):
    if isinstance(node, ast.BoolOp) and isinstance(node.values[0], ast.Call) and \
            ast.unparse(node.values[0].func) == "config.get" and isinstance(node.values[1], ast.Constant):
        defaults[node.values[0].args[0].value] = node.values[1].value
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "config.get":
        keys.add(node.args[0].value)
rows = {r[0]: r[1] for r in table(README, "| Key | Default | Effect |")}
check("README.md: config keys", sorted(keys | {"lang"}), sorted(rows))
check("README.md: default of voice", defaults["voice"], rows.get("voice"))
init = list(ast.walk(methods["__init__"]))
url_required = any(
    isinstance(n, ast.Assign) and ast.unparse(n) == "self.url = config.get('url')" for n in init
) and any(
    isinstance(n, ast.If) and ast.unparse(n.test) == "not self.url" and isinstance(n.body[0], ast.Raise)
    for n in init)
check("README.md: url is required", url_required, rows.get("url") == "none (required)")
check("voices.md: default voice", True, f"or else `{defaults['voice']}`" in VOICES)

# the mycroft.conf block: only the entry point name and keys that the plugin reads
for conf in blocks(README, "json"):
    names = re.findall(r'"(ovos-[\w-]+)"', conf)
    check("README.md: module name in mycroft.conf", [entry_point, entry_point], names)
    check("README.md: keys in mycroft.conf", True, set(re.findall(r'"(\w+)":', conf)) <= keys | {"tts", "module"})

# install line
name = tomllib.loads(read("pyproject.toml"))["project"]["name"].replace("_", "-")
check("README.md: install line", [f"uv pip install --prerelease=allow {name}"],
      [line for line in "\n".join(blocks(README, "bash")).splitlines() if "pip install" in line])

# requests of the plugin
calls = {}
for node in ast.walk(cls):
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "requests.get":
        path = node.args[0].right.value
        calls[path] = next(k.value.value for k in node.keywords if k.arg == "timeout")
check("server.md: requests and timeouts", sorted((f"GET {p}", f"{t} s") for p, t in calls.items()),
      sorted((r[0], r[2]) for r in table(SERVER, "| Request | When | Timeout |")))
params = next(n.value for n in ast.walk(methods["get_tts"])
              if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "params")
sent = {k.value: v.value if isinstance(v, ast.Constant) else None for k, v in zip(params.keys, params.values)}
shown = dict(table(SERVER, "| Parameter | Value |"))
check("server.md: /process parameters", sorted(sent), sorted(shown))
check("server.md: fixed values", {k: v for k, v in sent.items() if v}, {k: shown.get(k) for k, v in sent.items() if v})

# the /voices sample and the matching table come from the test
tests = ast.parse(read("test/test_lang_matching.py"))
sample = next(ast.literal_eval(n.value) for n in tests.body
              if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "UPSTREAM_VOICES")
check("server.md: /voices sample", sample.strip(), blocks(SERVER, "text")[0])
test = next(n for n in tests.body if isinstance(n, ast.FunctionDef) and n.name == "test_matching_follows_the_spec")
cases = ast.literal_eval(test.decorator_list[0].args[1])
check("voices.md: matching table",
      [[lang, ", ".join(locales), expected or "none"] for lang, locales, expected in cases],
      table(VOICES, "| Requested tag | Server locales | `LOCALE` sent |"))

# Python examples: valid syntax, real methods, real arguments of get_tts
arguments = {a.arg for a in methods["get_tts"].args.args}
for page, text in PAGES.items():
    for code in blocks(text, "python"):
        for node in ast.walk(ast.parse(code)):
            if isinstance(node, ast.ImportFrom):
                check(f"{page}: import", ("ovos_tts_plugin_marytts", ["MaryTTS"]),
                      (node.module, [a.name for a in node.names]))
            if isinstance(node, ast.Call) and ast.unparse(node.func).startswith("engine."):
                method = node.func.attr
                check(f"{page}: method {method}", True, method in methods)
                if method == "get_tts":
                    check(f"{page}: get_tts arguments", True, {k.arg for k in node.keywords} <= arguments)
            if isinstance(node, ast.Attribute) and ast.unparse(node.value) == "engine":
                check(f"{page}: attribute {node.attr}", True, node.attr in methods)

# container image
dockerfile, compose = read("Dockerfile"), read("docker-compose.yml")
build_args = dict(re.findall(r"^ARG (\w+)=(\S+)$", dockerfile, re.M))
check("docker.md: build arguments", build_args, dict(table(DOCKER, "| Build argument | Default |")))
images = re.findall(r"^    image: (\S+)$", compose, re.M)
services = re.findall(r"^  (\S+):$", compose, re.M)
ports = re.findall(r'^      - "(\d+):\d+"$', compose, re.M)
check("docker.md: Compose services", [list(row) for row in zip(services, images, ports)],
      table(DOCKER, "| Service | Image | Port |"))
check("server.md: MaryTTS image", True, f" {images[0]}\n" in blocks(SERVER, "bash")[0] + "\n")
commands = "\n".join(blocks(DOCKER, "bash"))
check("docker.md: build tag of the Compose image", True, f"docker build -t {images[1]} ." in commands)
check("docker.md: build arguments in commands", True,
      set(re.findall(r"--build-arg (\w+)=", commands)) <= set(build_args))
check("docker.md: published tag", True,
      "type=raw,value=dev,enable=${{ github.ref == 'refs/heads/dev' }}" in read(".github/workflows/docker.yml"))

check("index.md: page list", sorted(Path(p).name for p in PAGES if p not in ("README.md", "docs/index.md")),
      sorted(re.findall(r"^\| \[[^]]+\]\((\w+\.md)\)", INDEX, re.M)))

print("\n".join(sorted(set(compared))))
print("\n".join(errors) or f"OK: {len(compared)} comparisons")
sys.exit(bool(errors))
