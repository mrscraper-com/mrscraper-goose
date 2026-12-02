# Security Policy

Please report suspected vulnerabilities privately to
[support@mrscraper.com](mailto:support@mrscraper.com). Include the affected
component, reproduction steps, and potential impact. Do not open a public issue
for an unpatched vulnerability or include credentials, tokens, customer data,
or private target content in a report.

This repository contains no MrScraper credentials. Authentication is handled by
goose's OAuth 2.1 connection to the hosted MCP server, or by an API key that
the user supplies through the `MRSCRAPER_API_KEY` environment variable or
goose's secret storage. The recipes and example configurations refer to the
key only by name. If a credential may have been exposed, revoke it through the
relevant account or client immediately and then contact support.
