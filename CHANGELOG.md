# Changelog

All notable changes to MrScraper for goose are documented here. The project
follows [Semantic Versioning](https://semver.org/).

## 0.1.0 - 2026-12-01

- Added install instructions for the hosted MrScraper MCP server
  (`https://mcp.mrscraper.com/mcp`, OAuth 2.1) as a goose extension named
  `mrscraper`: a one-click goose Desktop link through goose-docs.ai, the raw
  `goose://extension` link, `goose configure` steps, `config.yaml` entries for
  OAuth and API-key connections (`MRSCRAPER_API_KEY` sent as
  `Authorization: Bearer`), and `goose plugin import-server` from the official
  MCP Registry entry `io.github.mrscraper-com/mrscraper-mcp` (goose CLI 1.61.0
  or later).
- Added an Open Plugins manifest (`plugin.json`) so `goose plugin install`
  (goose CLI 1.37.0 or later) adds the `mrscraper`, `mrscraper-fetch`, and
  `mrscraper-serp` skills, which goose loads as `mrscraper:mrscraper`,
  `mrscraper:mrscraper-fetch`, and `mrscraper:mrscraper-serp`. The skills follow MrScraper MCP server 0.7.0 and
  the MrScraper Standard Service Reference v1.3, and are identical to the
  MrScraper Claude 0.6.0, Cursor 0.7.0, Grok 0.6.0, Antigravity 0.6.0, and
  OpenCode 0.7.0 plugins.
- Added the `mrscraper-web-research` recipe (`webSearch`, then
  `scrapeMarkdown`, with a cited URL for every finding) and the
  `mrscraper-page-extract` recipe (one page to a JSON object, retrieve-first
  or `scrapeJson`), each with a goose recipe link.
