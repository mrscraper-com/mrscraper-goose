# Publishing MrScraper for goose

Use this checklist for every public release of
`mrscraper-com/mrscraper-goose`. goose installs the plugin straight from the
Git repository, so a release is a reviewed commit on `main`, a tag, and a
GitHub release.

## Release gate

- [ ] Merge only reviewed changes into `main`.
- [ ] Bump `version` in `plugin.json` and record user-visible changes in
      `CHANGELOG.md`.
- [ ] Keep the skills identical to the canonical MCP-oriented skills. This
      must print nothing:

  ```bash
  git clone --depth 1 https://github.com/mrscraper-com/mrscraper-claude-plugin /tmp/mrscraper-claude-plugin
  diff -r /tmp/mrscraper-claude-plugin/plugins/mrscraper/skills skills
  ```

- [ ] Confirm that the repository contains no credentials or private target
      data. Recipes and example configurations may name `MRSCRAPER_API_KEY`
      but must never contain a key.
- [ ] Run the checks from a clean checkout and confirm the GitHub workflow
      passes:

  ```bash
  python3 .github/scripts/check.py
  for recipe in recipes/*.yaml; do goose recipe validate "$recipe"; done
  ```

  `check.py` fails when a recipe link in `README.md` no longer matches its
  recipe. Regenerate it with `goose recipe deeplink recipes/<recipe>.yaml`.

- [ ] Test with the current goose CLI in a clean goose root
      (`export GOOSE_PATH_ROOT="$(mktemp -d)"`), so your own configuration is
      not touched:
  - the registry import in README method 4 adds an enabled
    `streamable_http` extension named `io.github.mrscraper-com/mrscraper-mcp`
    with `uri: https://mcp.mrscraper.com/mcp` and no headers;
  - `goose plugin install <release commit or URL>` reports
    `mrscraper:mrscraper`, `mrscraper:mrscraper-fetch`, and
    `mrscraper:mrscraper-serp`, and `goose skills list` shows them;
  - with `examples/config-oauth.yaml`, a `goose session` opens the MrScraper
    consent page, completes sign-in, and the prompt
    `Fetch https://www.scrapethissite.com and summarize the page.` calls
    `scrapeMarkdown` or `scrapeHtml` and summarizes the page;
  - with `examples/config-api-key.yaml` and `MRSCRAPER_API_KEY` exported,
    the `status` tool returns `status_code` 200;
  - each recipe runs with `goose run --recipe` and the parameters shown in
    the README.
- [ ] In goose Desktop, the one-click button opens goose through
      goose-docs.ai and installs the extension, and the API-key link opens the
      extension form with the `Authorization` header filled in.

## Publish

First release only: create the public repository and push `main`.

```bash
gh repo create mrscraper-com/mrscraper-goose --public \
  --description "MrScraper for goose: hosted MCP extension setup, skills, and recipes" \
  --homepage https://docs.mrscraper.com/docs/getting-started/mcp-server
git remote add origin https://github.com/mrscraper-com/mrscraper-goose.git
git push -u origin main
```

Every release:

```bash
git tag v<version>
git push origin v<version>
gh release create v<version> --title "v<version>" --notes "See CHANGELOG.md for changes in v<version>."
```

Then confirm that
`goose plugin install https://github.com/mrscraper-com/mrscraper-goose`
installs the new version in a clean goose root, and that users with
`--auto-update` receive it (`goose plugin update mrscraper`).

## Listings

- **goose extensions directory and MCP tutorial pages: not accepted.** goose
  retired its own directory in favor of the official MCP Registry
  ([discussion #10830](https://github.com/aaif-goose/goose/discussions/10830)).
  New entries in `documentation/static/servers.json` and new
  `documentation/docs/mcp/` tutorials are no longer accepted, and an issue
  bot closes such requests. Do not open issues or pull requests for them; the
  earlier request, aaif-goose/goose#13074, was closed for this reason. The
  goose recipe cookbook is also closed to community submissions.
- **Official MCP Registry: the supported listing.** MrScraper is published as
  `io.github.mrscraper-com/mrscraper-mcp`, and goose CLI 1.61.0 or later
  imports it with `goose plugin import-server`. goose Desktop and the
  goose-docs.ai extensions page are expected to read the registry later
  (aaif-goose/goose#10839); MrScraper then appears there without a
  submission. Keep the entry current from `mrscraper-com/mrscraper-mcp`:
  - on each server release, bump `version` in its `server.json`; the
    `publish-mcp-registry.yml` workflow publishes it through GitHub OIDC;
  - confirm the live entry:

    ```bash
    curl -s "https://registry.modelcontextprotocol.io/v0/servers/io.github.mrscraper-com%2Fmrscraper-mcp/versions/latest" | jq '.server.version, .server.remotes'
    ```

  - keep `remotes[0]` free of required headers so goose signs in with OAuth.
    goose turns a required header into an environment variable named after
    the header and rejects `{variable}` templates in remotes.
- **MrScraper's own pages:** the Add to goose button in the One-click setup
  table of `mrscraper-com/mrscraper-mcp` `LISTING.md`, the goose section of its
  `README.md`, and a goose section on
  https://docs.mrscraper.com/docs/getting-started/mcp-server.
