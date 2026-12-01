# ChatGPT plugin directory submission

The Arianet app for the ChatGPT plugin directory, published by Ariaservice.

| Path | What it is |
|---|---|
| `openai/plugin.json` | Manifest: name, descriptions (en, fa-IR), developer, URLs, icons, brand colors |
| `openai/mcp.json` | The remote MCP server `https://mcp.ariaservice.net/mcp`, OAuth with the pre-registered client `chatgpt-directory` |
| `openai/assets/` | Logo (opaque tile), dark logo and composer icons |
| `submission/test-cases.json` | The 5 positive and 3 negative review cases (source) |
| `submission/TEST-CASES.md` | The same cases, generated, ready to read or paste |
| `submission/release-notes.md` | Release notes of this version |
| `tools/build-openai-plugin.py` | Validates everything and builds `dist/arianet-chatgpt-<version>.zip` |

## Getting the ZIP

Actions → **ChatGPT plugin package** → **Run workflow**, with the demo recording URL (and, optionally, the
availability countries). The ZIP is attached to the release `openai-plugin-v<version>` and kept as a build
artifact. Every push validates the package.

Locally: `DEMO_RECORDING_URL=https://… python3 tools/build-openai-plugin.py`.

## Rules for this package

- No secrets, client secrets, reviewer credentials or reviewer instructions in the package: they are entered
  in the dashboard under **Review details**.
- The listed app is offered no paid tools (the server's `DIRECTORY_LISTING_CLIENTS` holds `chatgpt-directory`):
  orders and payments happen in the Arianet panel only.
- A change of metadata, icons or test cases needs a new `version` and a new upload; a change of the MCP
  server's tools does not (OpenAI rescans the server).
