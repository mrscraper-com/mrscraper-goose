#!/usr/bin/env python3
"""Repository checks for MrScraper for goose.

Validates the JSON and YAML files, the recipes and example configurations,
the install links in the Markdown files, and the recipe links in README.md.
With --deeplinks DIR, also compares README.md's recipe links with links that
`goose recipe deeplink` wrote to DIR/<recipe>.txt.

Requires Python 3.9+ and PyYAML.
"""

import argparse
import base64
import json
import re
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import yaml

ROOT = Path(__file__).resolve().parents[2]
ENDPOINT = "https://mcp.mrscraper.com/mcp"
EXTENSION_PARAMS = {
    "type": "streamable_http",
    "url": ENDPOINT,
    "id": "mrscraper",
    "name": "MrScraper",
    "timeout": "360",
}
API_KEY_HEADER = "Authorization=Bearer ${MRSCRAPER_API_KEY}"
TOOLS = {
    "status": "Return the raw account status API response without summarizing, redacting body fields, or adding calculated fields.",
    "scrapeHtml": "Retrieve the raw HTML of a page. Browser rendering is optional.",
    "scrapeMarkdown": "Retrieve a page as clean Markdown. Browser rendering is optional.",
    "getScreenshot": "Capture a base64 PNG screenshot of the full page, the first viewport, or a custom viewport. Browser rendering is always enabled.",
    "scrapeBrand": "Extract a website's colors, typography, logos, and social links as JSON.",
    "scrapeJson": "Extract structured JSON from a page using a natural-language prompt.",
    "webSearch": "Search the web and return ranked results with titles, URLs, descriptions, and sources.",
}
SKILLS = ("mrscraper", "mrscraper-fetch", "mrscraper-serp")
# Values that are allowed after "Bearer " because they are placeholders. The
# whole value must match, so "YOUR_Xsecret" or "token123realkey" still fails.
BEARER_PLACEHOLDERS = re.compile(r"\$\{MRSCRAPER_API_KEY\}|YOUR_[A-Z_]+|<[^<>\s]+>|token123")

errors = []


def fail(message):
    errors.append(message)


def load_yaml(path):
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as error:
        fail(f"{path.relative_to(ROOT)}: invalid YAML: {error}")
        return None


def check_manifest():
    path = ROOT / "plugin.json"
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        fail(f"plugin.json: invalid JSON: {error}")
        return
    if manifest.get("name") != "mrscraper":
        fail("plugin.json: name must be 'mrscraper'")
    version = manifest.get("version", "")
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        fail("plugin.json: version must be MAJOR.MINOR.PATCH")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    first = re.search(r"^## (\S+) - \d{4}-\d{2}-\d{2}$", changelog, re.M)
    if not first or first.group(1) != version:
        fail("CHANGELOG.md: the newest entry must match plugin.json's version")
    for skill in SKILLS:
        skill_file = ROOT / "skills" / skill / "SKILL.md"
        if not skill_file.is_file():
            fail(f"skills/{skill}/SKILL.md is missing")
            continue
        front = skill_file.read_text(encoding="utf-8").split("---", 2)
        meta = yaml.safe_load(front[1]) if len(front) == 3 else None
        if not isinstance(meta, dict) or meta.get("name") != skill or not meta.get("description"):
            fail(f"skills/{skill}/SKILL.md: frontmatter needs name '{skill}' and a description")


def check_extension(where, ext, allow_api_key):
    if ext.get("type") != "streamable_http":
        fail(f"{where}: type must be streamable_http")
    if ext.get("uri") != ENDPOINT:
        fail(f"{where}: uri must be {ENDPOINT}")
    if ext.get("envs"):
        fail(f"{where}: envs must not hold values; use env_keys")
    headers = ext.get("headers") or {}
    env_keys = ext.get("env_keys") or []
    if not allow_api_key and (headers or env_keys):
        fail(f"{where}: must not set headers or env_keys (OAuth)")
    if allow_api_key:
        if env_keys != ["MRSCRAPER_API_KEY"]:
            fail(f"{where}: env_keys must be [MRSCRAPER_API_KEY]")
        if headers != {"Authorization": "Bearer ${MRSCRAPER_API_KEY}"}:
            fail(f"{where}: header must be 'Authorization: Bearer ${{MRSCRAPER_API_KEY}}'")


def normalized_recipe(recipe):
    """Drop the empty defaults goose adds when it serializes a recipe."""
    recipe = json.loads(json.dumps(recipe))
    for ext in recipe.get("extensions") or []:
        for key in list(ext):
            if ext[key] in (None, {}, []):
                del ext[key]
    return recipe


def check_recipes():
    recipes = {}
    for path in sorted((ROOT / "recipes").glob("*.yaml")):
        recipe = load_yaml(path)
        if not isinstance(recipe, dict):
            continue
        where = path.relative_to(ROOT)
        for field in ("title", "description", "prompt", "instructions"):
            if not recipe.get(field):
                fail(f"{where}: missing {field}")
        exts = recipe.get("extensions") or []
        mrscraper = [e for e in exts if e.get("name") == "mrscraper"]
        if len(mrscraper) != 1:
            fail(f"{where}: needs exactly one extension named mrscraper")
        for ext in mrscraper:
            check_extension(f"{where} extension mrscraper", ext, allow_api_key=False)
        recipes[path.stem] = normalized_recipe(recipe)
    if not {"mrscraper-web-research", "mrscraper-page-extract"} <= set(recipes):
        fail("recipes/: mrscraper-web-research.yaml and mrscraper-page-extract.yaml are required")
    return recipes


def check_examples():
    for name, api_key in (("config-oauth.yaml", False), ("config-api-key.yaml", True)):
        path = ROOT / "examples" / name
        data = load_yaml(path)
        ext = ((data or {}).get("extensions") or {}).get("mrscraper")
        if not isinstance(ext, dict):
            fail(f"examples/{name}: needs extensions.mrscraper")
            continue
        if ext.get("enabled") is not True or ext.get("name") != "mrscraper":
            fail(f"examples/{name}: mrscraper must be enabled and named mrscraper")
        check_extension(f"examples/{name}", ext, allow_api_key=api_key)


def check_workflows():
    for path in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
        if not isinstance(load_yaml(path), dict):
            fail(f"{path.relative_to(ROOT)}: workflow must be a mapping")


def decode_recipe_link(link):
    config = parse_qs(urlsplit(link).query).get("config", [""])[0]
    padded = config + "=" * (-len(config) % 4)
    return json.loads(base64.urlsafe_b64decode(padded))


def check_links(recipes, deeplink_dir):
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for path in sorted(ROOT.rglob("*.md")):
        if ".git" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        where = path.relative_to(ROOT)
        if re.search(r"\]\(\s*goose://", text):
            fail(f"{where}: GitHub strips goose:// link targets; link to goose-docs.ai/extension instead")
        for match in re.finditer(r"Bearer ([^\s`\"')]+)", text):
            if not BEARER_PLACEHOLDERS.fullmatch(match.group(1)):
                fail(f"{where}: possible credential after 'Bearer'")
        for url in re.findall(r"\]\((https?://[^)\s]+)\)", text):
            if " " in url or not urlsplit(url).netloc:
                fail(f"{where}: malformed link {url}")

    web_links = re.findall(r"https://goose-docs\.ai/extension\?[^)\s`]+", readme)
    raw_links = re.findall(r"goose://extension\?[^)\s`]+", readme)
    if not web_links or not raw_links:
        fail("README.md: needs the goose-docs.ai/extension button and the raw goose://extension link")
    for link in web_links + raw_links:
        params = parse_qs(urlsplit(link).query)
        for key, value in EXTENSION_PARAMS.items():
            if params.get(key) != [value]:
                fail(f"README.md: extension link needs {key}={value}: {link[:80]}")
        if not params.get("description", [""])[0].strip():
            fail("README.md: extension link needs a description")
        header = params.get("header")
        if header and (header != [API_KEY_HEADER] or params.get("env") != ["MRSCRAPER_API_KEY"]):
            fail("README.md: API-key extension link must use env=MRSCRAPER_API_KEY and the ${MRSCRAPER_API_KEY} header")
    oauth_web = [l for l in web_links if "header=" not in l]
    if raw_links and oauth_web and raw_links[0].split("?", 1)[1] != oauth_web[0].split("?", 1)[1]:
        fail("README.md: the raw goose:// link and the button must carry the same parameters")

    readme_recipes = {}
    for link in re.findall(r"goose://recipe\?config=[A-Za-z0-9_-]+", readme):
        try:
            decoded = decode_recipe_link(link)
        except (ValueError, json.JSONDecodeError):
            fail("README.md: a recipe link does not decode")
            continue
        matches = [name for name, recipe in recipes.items() if recipe.get("title") == decoded.get("title")]
        if not matches:
            fail(f"README.md: recipe link for unknown recipe {decoded.get('title')!r}")
            continue
        name = matches[0]
        readme_recipes[name] = link
        if normalized_recipe(decoded) != recipes[name]:
            fail(f"README.md: the {name} recipe link is stale; regenerate it with goose recipe deeplink")
    for name in recipes:
        if name not in readme_recipes:
            fail(f"README.md: no recipe link for {name}")

    if deeplink_dir:
        for name in recipes:
            generated = Path(deeplink_dir) / f"{name}.txt"
            links = re.findall(r"goose://recipe\?config=[A-Za-z0-9_-]+", generated.read_text(encoding="utf-8"))
            if not links:
                fail(f"{generated}: no goose://recipe link")
            elif name in readme_recipes and decode_recipe_link(links[0]) != decode_recipe_link(readme_recipes[name]):
                fail(f"README.md: the {name} recipe link differs from goose recipe deeplink output")

    rows = dict(re.findall(r"^\| `(\w+)` \| (.+?) \|$", readme, re.M))
    for tool, description in TOOLS.items():
        if rows.get(tool) != description:
            fail(f"README.md: tool table row for {tool} must use the Standard Service Reference v1.3 description")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--deeplinks", help="directory with goose recipe deeplink output per recipe")
    args = parser.parse_args()
    check_manifest()
    recipes = check_recipes()
    check_examples()
    check_workflows()
    check_links(recipes, args.deeplinks)
    if errors:
        for message in errors:
            print(f"error: {message}", file=sys.stderr)
        return 1
    print(f"ok: plugin.json, {len(recipes)} recipes, examples, workflows, and links")
    return 0


if __name__ == "__main__":
    sys.exit(main())
