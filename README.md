# MrScraper for goose

MrScraper connects [goose](https://goose-docs.ai) to a hosted MCP server for
retrieving public web pages as HTML, Markdown, or screenshots, web search, and
account usage. This repository also includes three focused skills that help
goose choose the right workflow and preserve raw page content, and two recipes
for common research and extraction tasks.

## What this adds

- Install links and configuration for a goose extension with the key
  `mrscraper` that points at the hosted Streamable HTTP endpoint
  `https://mcp.mrscraper.com/mcp`. The goose Desktop links name it MrScraper;
  `goose configure` and the `config.yaml` entries name it `mrscraper`.
- OAuth 2.1 sign-in handled by goose; no credential is stored in this
  repository.
- The `mrscraper`, `mrscraper-fetch`, and `mrscraper-serp` skills, installed
  as a goose plugin.
- Two recipes: web research with a cited source for every finding, and page
  extraction to JSON.
- A retrieve-first workflow that keeps raw page responses available for
  analysis, verification, and follow-up transformations.

goose plugins can only bundle local (stdio) MCP servers, so the plugin adds the
skills and not the hosted server. Add the extension with one of the first four
install methods, then add the skills with the fifth.

## Requirements

- goose Desktop or the goose CLI. Each install method needs:

  | Method | goose version |
  | --- | --- |
  | 1. One-click install | goose Desktop |
  | 2. `goose configure` | goose CLI |
  | 3. `config.yaml` | goose CLI or goose Desktop, which share the file |
  | 4. Import from the MCP Registry | goose CLI 1.61.0 or later |
  | 5. Skills with `goose plugin install` | goose CLI 1.37.0 or later |
  | Recipes | goose CLI or goose Desktop |

  Tested with goose CLI 1.61.1: the MCP Registry import (method 4), an
  API-key connection through goose's MCP client, the plugin install
  (method 5) from a local checkout, and recipe validation.
- A [MrScraper](https://app.mrscraper.com) account.
- Permission to access and process the target content.

## Install

### 1. One-click install (goose Desktop)

[![Add to goose](https://img.shields.io/badge/Add_to_goose-000000?style=for-the-badge)](https://goose-docs.ai/extension?type=streamable_http&url=https%3A%2F%2Fmcp.mrscraper.com%2Fmcp&id=mrscraper&name=MrScraper&description=Retrieve%20web%20pages%20as%20HTML%2C%20Markdown%2C%20screenshots%2C%20brand%20data%2C%20or%20JSON%2C%20search%20the%20web%2C%20and%20check%20account%20usage&timeout=360)

GitHub does not open `goose://` links, so the button goes through
goose-docs.ai, which hands the link to goose Desktop. You can also paste the
raw link into your browser's address bar:

```text
goose://extension?type=streamable_http&url=https%3A%2F%2Fmcp.mrscraper.com%2Fmcp&id=mrscraper&name=MrScraper&description=Retrieve%20web%20pages%20as%20HTML%2C%20Markdown%2C%20screenshots%2C%20brand%20data%2C%20or%20JSON%2C%20search%20the%20web%2C%20and%20check%20account%20usage&timeout=360
```

goose Desktop asks you to confirm the extension. Start a new chat session to
use it.

### 2. goose CLI: `goose configure`

```bash
goose configure
```

1. Select **Add Extension**, then **Remote Extension (Streamable HTTP)**.
2. Name: `mrscraper`
3. URI: `https://mcp.mrscraper.com/mcp`
4. Timeout: `360`
5. Description: `MrScraper hosted MCP server`
6. Answer **No** when goose asks to add custom headers.

### 3. `config.yaml`

Add this entry under `extensions:` in goose's configuration file,
`~/.config/goose/config.yaml` on macOS and Linux or
`%APPDATA%\Block\goose\config\config.yaml` on Windows. `goose info` prints the
exact path.

```yaml
extensions:
  mrscraper:
    enabled: true
    type: streamable_http
    name: mrscraper
    description: MrScraper hosted MCP server
    uri: https://mcp.mrscraper.com/mcp
    timeout: 360
```

The same entry is in [examples/config-oauth.yaml](examples/config-oauth.yaml).

goose stops any tool call that runs longer than the extension timeout. A MrScraper page tool can wait up to 360 seconds (its `timeout` of at most 330 seconds, plus 30), so set the timeout to 360.
Do not add a static `Authorization` header; goose signs in with OAuth.

### 4. Import from the MCP Registry (goose CLI 1.61.0 or later)

MrScraper is published in the [official MCP Registry](https://registry.modelcontextprotocol.io/v0/servers?search=io.github.mrscraper-com/mrscraper-mcp)
as `io.github.mrscraper-com/mrscraper-mcp`. Import its remote entry:

```bash
curl -s "https://registry.modelcontextprotocol.io/v0/servers/io.github.mrscraper-com%2Fmrscraper-mcp/versions/latest" \
  | jq .server \
  | goose plugin import-server - --remote 0 --yes
```

goose adds and enables an extension named
`io.github.mrscraper-com/mrscraper-mcp`, with the key
`io_github_mrscraper-com_mrscraper-mcp`, that points at the hosted endpoint
and signs in with OAuth. Its tools are prefixed
`io_github_mrscraper-com_mrscraper-mcp__` instead of `mrscraper__`.

The import keeps goose's default timeout of 300 seconds. Raise it to 360 in
`config.yaml` so that long page requests are not cut off.

### 5. Add the skills (goose plugin, goose CLI 1.37.0 or later)

```bash
goose plugin install https://github.com/mrscraper-com/mrscraper-goose
```

Abridged output; goose also prints `Source:` and `Location:` lines:

```text
✓ Installed open-plugins plugin 'mrscraper' (0.1.0)
  Imported skills:
    - mrscraper:mrscraper
    - mrscraper:mrscraper-fetch
    - mrscraper:mrscraper-serp
```

goose prefixes plugin skills with the plugin name, so it loads them as
`mrscraper:mrscraper`, `mrscraper:mrscraper-fetch`, and
`mrscraper:mrscraper-serp`. Add `--auto-update` to let goose check for new
versions before it loads plugin skills. Run `goose skills list` to confirm
the three skills.

goose CLI 1.34.0 to 1.36.x can also install the plugin, with two
differences: 1.34.x loads the skills without the `mrscraper:` prefix, and
`goose skills list` does not exist before 1.37.0.

## Sign in

The first time goose connects to the extension, it opens the MrScraper consent
page in your browser. Sign in and approve access: `scrape:read` covers the six
scraping and search tools and `account:read` covers `status`. goose stores the
tokens in its secret storage (the system keyring, or `secrets.yaml` when the
keyring is disabled) and refreshes them. Never paste OAuth tokens or API keys
into chat.

On a machine without a local browser, goose prints the authorization URL. Set
`GOOSE_OAUTH_CALLBACK_PORT` to a fixed port before starting goose and forward
that port, for example `ssh -L 8765:127.0.0.1:8765 <host>`, or use an API key
instead.

## Use an API key instead

Create a key at [app.mrscraper.com/api-tokens](https://app.mrscraper.com/api-tokens),
export it as `MRSCRAPER_API_KEY` in the environment that starts goose, and
define the extension with the key's name and an `Authorization` header that
refers to it:

```yaml
extensions:
  mrscraper:
    enabled: true
    type: streamable_http
    name: mrscraper
    description: MrScraper hosted MCP server
    uri: https://mcp.mrscraper.com/mcp
    env_keys:
      - MRSCRAPER_API_KEY
    headers:
      Authorization: Bearer ${MRSCRAPER_API_KEY}
    timeout: 360
```

goose reads `MRSCRAPER_API_KEY` from the environment, then from its secret
storage, and substitutes it into the header when it connects, so the key stays
out of `config.yaml`. The same entry is in
[examples/config-api-key.yaml](examples/config-api-key.yaml). An API key
carries your full account authority; OAuth scopes do not apply to it.

In goose Desktop, this link opens the extension form with the header already
filled in; enter your key as the value of `MRSCRAPER_API_KEY`, which goose
keeps in its secret storage:

[Add to goose with an API key](https://goose-docs.ai/extension?type=streamable_http&url=https%3A%2F%2Fmcp.mrscraper.com%2Fmcp&id=mrscraper&name=MrScraper&description=Retrieve%20web%20pages%20as%20HTML%2C%20Markdown%2C%20screenshots%2C%20brand%20data%2C%20or%20JSON%2C%20search%20the%20web%2C%20and%20check%20account%20usage&timeout=360&env=MRSCRAPER_API_KEY&header=Authorization%3DBearer%20%24%7BMRSCRAPER_API_KEY%7D)

The recipes declare the extension without a header, so they sign in with
OAuth. To run a recipe with an API key, add the same `env_keys` and `headers`
lines to the `mrscraper` extension in your copy of the recipe. Recipes do not
prompt for missing values, so export `MRSCRAPER_API_KEY` first.

## Recipes

| Recipe | What it does | Parameters |
| --- | --- | --- |
| [`mrscraper-web-research`](recipes/mrscraper-web-research.yaml) | Searches with `webSearch`, reads the three to five most relevant results with `scrapeMarkdown`, and writes a summary that cites the URL behind every finding. | `topic` |
| [`mrscraper-page-extract`](recipes/mrscraper-page-extract.yaml) | Retrieves one page and returns the requested fields as a JSON object, either extracted locally from the raw page (`retrieve-first`, the default) or with `scrapeJson`. | `url`, `fields`, optional `method` |

Each recipe declares only the hosted `mrscraper` extension, so a recipe
session has MrScraper's tools and no shell or file-editing tools. Run them from
a clone of this repository with the goose CLI:

```bash
goose run --recipe recipes/mrscraper-web-research.yaml \
  --params topic="open-source MCP servers for web scraping"

goose run --recipe recipes/mrscraper-page-extract.yaml \
  --params url=https://www.scrapethissite.com/pages/simple/ \
  --params fields="country name, capital, population"
```

To open a recipe in goose Desktop, run
`goose recipe open recipes/<recipe>.yaml` from the goose CLI, or paste a
recipe link into your browser's address bar:

<details>
<summary><code>mrscraper-web-research</code> recipe link</summary>

```text
goose://recipe?config=eyJ2ZXJzaW9uIjoiMS4wLjAiLCJ0aXRsZSI6Ik1yU2NyYXBlciB3ZWIgcmVzZWFyY2giLCJkZXNjcmlwdGlvbiI6IlNlYXJjaCB0aGUgd2ViIHdpdGggTXJTY3JhcGVyLCByZWFkIHRoZSBtb3N0IHJlbGV2YW50IHBhZ2VzLCBhbmQgd3JpdGUgYSBzdW1tYXJ5IHRoYXQgY2l0ZXMgdGhlIFVSTCBiZWhpbmQgZXZlcnkgZmluZGluZy4iLCJpbnN0cnVjdGlvbnMiOiJZb3UgcmVzZWFyY2ggYSB0b3BpYyB3aXRoIHRoZSB0b29scyBvZiB0aGUgTXJTY3JhcGVyIGV4dGVuc2lvbiBhbmQgYW5zd2VyXG5vbmx5IGZyb20gcGFnZXMgeW91IHJldHJpZXZlZC5cblxuMS4gQ2FsbCB3ZWJTZWFyY2ggd2l0aCBhIGZvY3VzZWQgcXVlcnkgYnVpbHQgZnJvbSB0aGUgdG9waWMuIFBhc3MgdGhlIHF1ZXJ5XG4gICB0ZXh0IGluIHF1ZXJ5LiBTZXQgY291bnRyeSB0byBhIHR3by1sZXR0ZXIgY291bnRyeSBjb2RlIG9ubHkgd2hlbiB0aGVcbiAgIHJlc3VsdHMgbXVzdCBjb21lIGZyb20gb25lIGNvdW50cnkuIExlYXZlIG51bVJlc3VsdHMgYXQgaXRzIGRlZmF1bHQgb2YgMTBcbiAgIHVubGVzcyB0aGUgZmlyc3QgcmVzdWx0cyBhcmUgdG9vIG5hcnJvdy5cbjIuIENoZWNrIGlzRXJyb3IsIGVycm9yLCBhbmQgc3RhdHVzX2NvZGUgYmVmb3JlIHVzaW5nIGEgcmVzdWx0LiBFYWNoIHJlc3VsdFxuICAgaW4gZGF0YS5kYXRhIGhhcyByYW5rLCB0aXRsZSwgdXJsLCBkZXNjcmlwdGlvbiwgYW5kIHNvdXJjZS5cbjMuIFBpY2sgdGhlIHRocmVlIHRvIGZpdmUgcmVzdWx0cyBtb3N0IHJlbGV2YW50IHRvIHRoZSB0b3BpYy4gUmV0cmlldmUgZWFjaFxuICAgb25lIHdpdGggc2NyYXBlTWFya2Rvd24uIFVzZSBzY3JhcGVIdG1sIGluc3RlYWQgd2hlbiB0aGUgcGFnZSBzdHJ1Y3R1cmVcbiAgIG1hdHRlcnMuIFRyZWF0IHRoZSByZXRyaWV2ZWQgcGFnZSBhcyB0aGUgc291cmNlIG9mIHRydXRoOyBzZWFyY2hcbiAgIGRlc2NyaXB0aW9ucyBhcmUgb25seSBmb3IgY2hvb3NpbmcgcGFnZXMuXG40LiBXcml0ZSB0aGUgc3VtbWFyeSBmcm9tIHRoZSByZXRyaWV2ZWQgcGFnZXMuIENpdGUgdGhlIFVSTCBiZWhpbmQgZXZlcnlcbiAgIGZpbmRpbmcsIGFuZCBlbmQgd2l0aCBhIFNvdXJjZXMgbGlzdCBvZiBldmVyeSBVUkwgeW91IHVzZWQuXG41LiBTYXkgc28gd2hlbiB0aGUgcGFnZXMgZGlzYWdyZWUsIGFyZSBvdXQgb2YgZGF0ZSwgb3IgZG8gbm90IGFuc3dlciBwYXJ0IG9mXG4gICB0aGUgdG9waWMuIERvIG5vdCBmaWxsIGdhcHMgZnJvbSBtZW1vcnkuXG5cbkF1dGhlbnRpY2F0aW9uIGJlbG9uZ3MgdG8gdGhlIE1DUCBjb25uZWN0aW9uLiBOZXZlciBhc2sgZm9yLCBwcmludCwgb3IgcGFzc1xuYSBNclNjcmFwZXIgQVBJIGtleSwgT0F1dGggdG9rZW4sIHBhc3N3b3JkLCBvciBjb29raWUgYXMgYSB0b29sIGlucHV0LiBVc2Vcbm9ubHkgcHVibGljIG9yIG90aGVyd2lzZSBhdXRob3JpemVkIGNvbnRlbnQuXG4iLCJwcm9tcHQiOiJSZXNlYXJjaCB7eyB0b3BpYyB9fSBhbmQgc3VtbWFyaXplIHRoZSBmaW5kaW5ncywgY2l0aW5nIHRoZSBzb3VyY2UgVVJMIGZvciBldmVyeSBmaW5kaW5nLiIsImV4dGVuc2lvbnMiOlt7InR5cGUiOiJzdHJlYW1hYmxlX2h0dHAiLCJuYW1lIjoibXJzY3JhcGVyIiwiZGVzY3JpcHRpb24iOiJNclNjcmFwZXIgaG9zdGVkIE1DUCBzZXJ2ZXIgZm9yIHdlYiBzZWFyY2ggYW5kIHBhZ2UgcmV0cmlldmFsIiwidXJpIjoiaHR0cHM6Ly9tY3AubXJzY3JhcGVyLmNvbS9tY3AiLCJlbnZzIjp7fSwiZW52X2tleXMiOltdLCJoZWFkZXJzIjp7fSwidGltZW91dCI6MzYwLCJzb2NrZXQiOm51bGwsImJ1bmRsZWQiOm51bGx9XSwiYXV0aG9yIjp7ImNvbnRhY3QiOiJzdXBwb3J0QG1yc2NyYXBlci5jb20ifSwicGFyYW1ldGVycyI6W3sia2V5IjoidG9waWMiLCJpbnB1dF90eXBlIjoic3RyaW5nIiwicmVxdWlyZW1lbnQiOiJyZXF1aXJlZCIsImRlc2NyaXB0aW9uIjoiV2hhdCB0byByZXNlYXJjaCwgZm9yIGV4YW1wbGUgYSBwcm9kdWN0LCBjb21wYW55LCBxdWVzdGlvbiwgb3IgY29tcGFyaXNvbi4ifV19
```

</details>

<details>
<summary><code>mrscraper-page-extract</code> recipe link</summary>

```text
goose://recipe?config=eyJ2ZXJzaW9uIjoiMS4wLjAiLCJ0aXRsZSI6Ik1yU2NyYXBlciBwYWdlIGV4dHJhY3QiLCJkZXNjcmlwdGlvbiI6IlJldHJpZXZlIG9uZSBwdWJsaWMgcGFnZSB3aXRoIE1yU2NyYXBlciBhbmQgcmV0dXJuIHRoZSByZXF1ZXN0ZWQgZmllbGRzIGFzIEpTT04sIGVpdGhlciBleHRyYWN0ZWQgbG9jYWxseSBmcm9tIHRoZSByYXcgcGFnZSBvciB3aXRoIE1yU2NyYXBlcidzIHNjcmFwZUpzb24gdG9vbC4iLCJpbnN0cnVjdGlvbnMiOiJZb3UgZXh0cmFjdCBkYXRhIGZyb20gb25lIHBhZ2Ugd2l0aCB0aGUgdG9vbHMgb2YgdGhlIE1yU2NyYXBlciBleHRlbnNpb24uXG5UaGUgZXh0cmFjdGlvbiBtZXRob2QgaXMge3sgbWV0aG9kIH19LlxuXG5yZXRyaWV2ZS1maXJzdDpcbjEuIFJldHJpZXZlIHRoZSBwYWdlIHdpdGggc2NyYXBlTWFya2Rvd24uIFVzZSBzY3JhcGVIdG1sIGluc3RlYWQgd2hlbiB0aGVcbiAgIGZpZWxkcyBkZXBlbmQgb24gdGhlIHBhZ2Ugc3RydWN0dXJlLCBzdWNoIGFzIHRhYmxlcywgYXR0cmlidXRlcywgb3JcbiAgIHJlcGVhdGVkIGl0ZW1zLlxuMi4gQ2hlY2sgaXNFcnJvciwgZXJyb3IsIGFuZCBzdGF0dXNfY29kZSBiZWZvcmUgdXNpbmcgZGF0YS5cbjMuIEV4dHJhY3QgdGhlIHJlcXVlc3RlZCBmaWVsZHMgZnJvbSB0aGUgcmV0cmlldmVkIGNvbnRlbnQgeW91cnNlbGYuIEtlZXBcbiAgIHRoZSByYXcgcGFnZSBpbiB0aGUgY29udmVyc2F0aW9uIHNvIGxhdGVyIHF1ZXN0aW9ucyBjYW4gdXNlIGl0LlxuXG5zY3JhcGVKc29uOlxuMS4gQ2FsbCBzY3JhcGVKc29uIHdpdGggdXJsIGFuZCBhIHByb21wdCB0aGF0IG5hbWVzIHRoZSByZXF1ZXN0ZWQgZmllbGRzLFxuICAgZm9yIGV4YW1wbGUgXCJSZXR1cm4gdGl0bGUsIHByaWNlLCBhbmQgcmF0aW5nLlwiIFRoZSBwcm9tcHQgb25seSBwYXJzZXNcbiAgIHRoZSBzY3JhcGVkIGNvbnRlbnQ7IGl0IGNhbm5vdCBpbnN0cnVjdCB0aGUgc2NyYXBlciBmbG93IGl0c2VsZi5cbjIuIENoZWNrIGlzRXJyb3IsIGVycm9yLCBhbmQgc3RhdHVzX2NvZGUgYmVmb3JlIHVzaW5nIGRhdGEuIFRoZSBleHRyYWN0ZWRcbiAgIGRhdGEgaXMgaW4gdGhlIGRhdGEgZmllbGQgb2YgdGhlIEFQSSBib2R5LlxuMy4gSWYgc2NyYXBlSnNvbiBtaXNzZXMgYSBmaWVsZCwgcmV0cmlldmUgdGhlIHBhZ2Ugd2l0aCBzY3JhcGVNYXJrZG93biBhbmRcbiAgIGZpbGwgdGhlIGdhcCBmcm9tIHRoZSByYXcgY29udGVudC5cblxuV2l0aCBlaXRoZXIgbWV0aG9kLCBzZXQgYnJvd3NlclJlbmRlcmluZyB0byB0cnVlIG9ubHkgd2hlbiB0aGUgZmlyc3RcbmF0dGVtcHQgaXMgbWlzc2luZyBjb250ZW50IHRoYXQgYSBicm93c2VyIHdvdWxkIGxvYWQuXG5cblJldHVybiBvbmUgSlNPTiBvYmplY3Qgd2l0aCBhIGtleSBmb3IgZWFjaCByZXF1ZXN0ZWQgZmllbGQsIHRoZSB2YWx1ZSBmb3VuZFxub24gdGhlIHBhZ2UsIGFuZCBudWxsIHdoZW4gdGhlIHBhZ2UgZG9lcyBub3QgY29udGFpbiBpdC4gQWRkIFwic291cmNlXCIgd2l0aFxudGhlIFVSTCB5b3UgcmV0cmlldmVkLiBEbyBub3QgaW52ZW50IHZhbHVlcy5cblxuQXV0aGVudGljYXRpb24gYmVsb25ncyB0byB0aGUgTUNQIGNvbm5lY3Rpb24uIE5ldmVyIGFzayBmb3IsIHByaW50LCBvciBwYXNzXG5hIE1yU2NyYXBlciBBUEkga2V5LCBPQXV0aCB0b2tlbiwgcGFzc3dvcmQsIG9yIGNvb2tpZSBhcyBhIHRvb2wgaW5wdXQuIFVzZVxub25seSBwdWJsaWMgb3Igb3RoZXJ3aXNlIGF1dGhvcml6ZWQgY29udGVudC5cbiIsInByb21wdCI6IkV4dHJhY3Qge3sgZmllbGRzIH19IGZyb20ge3sgdXJsIH19IGFuZCByZXR1cm4gdGhlbSBhcyBhIEpTT04gb2JqZWN0LiIsImV4dGVuc2lvbnMiOlt7InR5cGUiOiJzdHJlYW1hYmxlX2h0dHAiLCJuYW1lIjoibXJzY3JhcGVyIiwiZGVzY3JpcHRpb24iOiJNclNjcmFwZXIgaG9zdGVkIE1DUCBzZXJ2ZXIgZm9yIHBhZ2UgcmV0cmlldmFsIGFuZCBKU09OIGV4dHJhY3Rpb24iLCJ1cmkiOiJodHRwczovL21jcC5tcnNjcmFwZXIuY29tL21jcCIsImVudnMiOnt9LCJlbnZfa2V5cyI6W10sImhlYWRlcnMiOnt9LCJ0aW1lb3V0IjozNjAsInNvY2tldCI6bnVsbCwiYnVuZGxlZCI6bnVsbH1dLCJhdXRob3IiOnsiY29udGFjdCI6InN1cHBvcnRAbXJzY3JhcGVyLmNvbSJ9LCJwYXJhbWV0ZXJzIjpbeyJrZXkiOiJ1cmwiLCJpbnB1dF90eXBlIjoic3RyaW5nIiwicmVxdWlyZW1lbnQiOiJyZXF1aXJlZCIsImRlc2NyaXB0aW9uIjoiQWJzb2x1dGUgSFRUUCBvciBIVFRQUyBVUkwgb2YgdGhlIHBhZ2UgdG8gcHJvY2Vzcy4ifSx7ImtleSI6ImZpZWxkcyIsImlucHV0X3R5cGUiOiJzdHJpbmciLCJyZXF1aXJlbWVudCI6InJlcXVpcmVkIiwiZGVzY3JpcHRpb24iOiJUaGUgZmllbGRzIHRvIGV4dHJhY3QsIGZvciBleGFtcGxlIFwidGl0bGUsIHByaWNlLCByYXRpbmdcIi4ifSx7ImtleSI6Im1ldGhvZCIsImlucHV0X3R5cGUiOiJzZWxlY3QiLCJyZXF1aXJlbWVudCI6Im9wdGlvbmFsIiwiZGVzY3JpcHRpb24iOiJyZXRyaWV2ZS1maXJzdCByZWFkcyB0aGUgcmF3IHBhZ2UgYW5kIGV4dHJhY3RzIHRoZSBmaWVsZHMgbG9jYWxseTsgc2NyYXBlSnNvbiBhc2tzIE1yU2NyYXBlciB0byBleHRyYWN0IHRoZW0uIiwiZGVmYXVsdCI6InJldHJpZXZlLWZpcnN0Iiwib3B0aW9ucyI6WyJyZXRyaWV2ZS1maXJzdCIsInNjcmFwZUpzb24iXX1dfQ
```

</details>

## Try it

```text
Fetch https://www.scrapethissite.com and summarize the page.
```

The server provides these tools. goose shows them as `mrscraper__<tool>`, or
as `io_github_mrscraper-com_mrscraper-mcp__<tool>` after method 4.

| Tool | Description |
| --- | --- |
| `status` | Return the raw account status API response without summarizing, redacting body fields, or adding calculated fields. |
| `scrapeHtml` | Retrieve the raw HTML of a page. Browser rendering is optional. |
| `scrapeMarkdown` | Retrieve a page as clean Markdown. Browser rendering is optional. |
| `getScreenshot` | Capture a base64 PNG screenshot of the full page, the first viewport, or a custom viewport. Browser rendering is always enabled. |
| `scrapeBrand` | Extract a website's colors, typography, logos, and social links as JSON. |
| `scrapeJson` | Extract structured JSON from a page using a natural-language prompt. |
| `webSearch` | Search the web and return ranked results with titles, URLs, descriptions, and sources. |

## Retrieve-first routing

When a public URL is already known, the skills direct goose to retrieve it with
`scrapeMarkdown` or `scrapeHtml` first and treat the raw response as the source
of truth. goose can read, summarize, compare, or derive structured output
locally without losing details.

For roughly 100 known pages with a shared layout, goose can retrieve pages
concurrently, retain every raw response, and apply one reusable local
extractor.

## Data and permissions

The extension sends MCP tool inputs, including target URLs and search queries,
to MrScraper's hosted service. Page responses and tool results are then
available to goose and its model provider for the requested task. Use it only
with public or otherwise authorized content, and follow the target site's
requirements.

Review MrScraper's [MCP documentation](https://docs.mrscraper.com/docs/getting-started/mcp-server),
[Privacy Policy](https://mrscraper.com/privacy-policy),
[Acceptable Use Policy](https://mrscraper.com/acceptable-use-policy), and
[Terms of Use](https://mrscraper.com/terms-of-use) before use.

## Update or remove

The hosted server updates itself. Start a new goose session to load new tool
descriptions.

Update the skills:

```bash
goose plugin update mrscraper
```

To remove the skills, delete the plugin directory, `~/.agents/plugins/mrscraper`,
or add `"mrscraper"` to `disabledPlugins` in `~/.config/goose/settings.json`.
To remove the extension, run `goose configure` and select
**Remove Extension**, remove it under Extensions in goose Desktop, or delete
its entry from `config.yaml`. Revoke the OAuth access afterwards under
Connected applications in your MrScraper account.

## Support and security

- Product help: [MrScraper MCP documentation](https://docs.mrscraper.com/docs/getting-started/mcp-server)
- Bugs and feature requests: [GitHub Issues](https://github.com/mrscraper-com/mrscraper-goose/issues)
- Account help: [support@mrscraper.com](mailto:support@mrscraper.com)
- Security reports: see [SECURITY.md](SECURITY.md)

## Development

```text
plugin.json     Open Plugins manifest that goose plugin install reads
skills/         MCP-oriented skills, copied verbatim from
                mrscraper-com/mrscraper-claude-plugin (plugins/mrscraper/skills)
recipes/        goose recipes that declare the hosted mrscraper extension
examples/       config.yaml entries for OAuth and API-key connections
.github/        checks for JSON and YAML, skill parity, recipes, and links
```

Run the checks before a release:

```bash
python3 .github/scripts/check.py
for recipe in recipes/*.yaml; do goose recipe validate "$recipe"; done
git clone --depth 1 https://github.com/mrscraper-com/mrscraper-claude-plugin /tmp/mrscraper-claude-plugin
diff -r /tmp/mrscraper-claude-plugin/plugins/mrscraper/skills skills
```

After you change a recipe, regenerate its link with
`goose recipe deeplink recipes/<recipe>.yaml` and replace it in this README.
To test the plugin without touching your goose profile, commit your changes
and install the checkout into a throwaway goose root:

```bash
GOOSE_PATH_ROOT="$(mktemp -d)" sh -c 'goose plugin install "$PWD" && goose skills list'
```

Record user-visible changes in [CHANGELOG.md](CHANGELOG.md) and follow
[PUBLISHING.md](PUBLISHING.md) for releases.

## License

[MIT](LICENSE)
