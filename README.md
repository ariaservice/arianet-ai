<p align="center"><img src="assets/arianet-128.png" width="96" height="96" alt="Arianet"></p>

# Arianet for AI assistants

Official integrations that connect AI assistants to your [Arianet](https://ariaservice.net) cloud account through the
**Arianet remote MCP server**:

```text
https://mcp.ariaservice.net/mcp
```

- **OAuth sign-in.** You never paste a token or password into the assistant. When you connect, the Arianet panel
  opens; you sign in, pick the account and the permission level (read-only by default) and approve.
- **Your permissions, your choice.** Narrow or revoke a connection at any time in the panel under
  **AI connections** (`https://cloud.ariaservice.net/users/ai-connections`).
- **Logged.** Everything an assistant does appears in your account's activity log, marked as done through an AI
  assistant.
- **Paid or irreversible actions are approved by you in the Arianet panel**, never in the chat.

Full guide: [English](https://docs.ariaservice.net/en/ai-assistants) · [فارسی](https://docs.ariaservice.net/ai-assistants)

## Install

### Claude Code (plugin: MCP server + skills)

```text
/plugin marketplace add ariaservice/arianet-ai
/plugin install arianet@arianet
```

Then run `/mcp`, pick `arianet` and choose **Authenticate**. The plugin also adds two skills: building and deploying
on Arianet BaaS (`arianet-baas`) and working with your Arianet account (`arianet-account`).

Only the MCP server, without the plugin:

```bash
claude mcp add --transport http arianet https://mcp.ariaservice.net/mcp
```

### Claude (web, desktop, mobile)

**Settings → Connectors → Add custom connector**, name `Arianet`, URL `https://mcp.ariaservice.net/mcp`, then
**Connect**. A connector added on the web is also available in the mobile apps.

### ChatGPT

**Settings → Plugins → Add → Add custom MCP server**, URL `https://mcp.ariaservice.net/mcp`, authentication
**OAuth**. Depending on your plan you may need to turn on developer mode first.

### Cursor

[![Add to Cursor](https://cursor.com/deeplink/mcp-install-dark.svg)](https://cursor.com/en/install-mcp?name=arianet&config=eyJ1cmwiOiJodHRwczovL21jcC5hcmlhc2VydmljZS5uZXQvbWNwIn0%3D)

Or add to `~/.cursor/mcp.json` (all projects) or `.cursor/mcp.json` (one project):

```json
{
  "mcpServers": {
    "arianet": { "url": "https://mcp.ariaservice.net/mcp" }
  }
}
```

### VS Code

[![Install in VS Code](https://img.shields.io/badge/VS_Code-Install_Arianet_MCP-0098FF?logo=visualstudiocode&logoColor=white)](https://vscode.dev/redirect/mcp/install?name=arianet&config=%7B%22type%22%3A%22http%22%2C%22url%22%3A%22https%3A%2F%2Fmcp.ariaservice.net%2Fmcp%22%7D)
[![Install in VS Code Insiders](https://img.shields.io/badge/VS_Code_Insiders-Install_Arianet_MCP-24bfa5?logo=visualstudiocode&logoColor=white)](https://insiders.vscode.dev/redirect/mcp/install?name=arianet&config=%7B%22type%22%3A%22http%22%2C%22url%22%3A%22https%3A%2F%2Fmcp.ariaservice.net%2Fmcp%22%7D&quality=insiders)

Or run **MCP: Add Server → HTTP** and enter the URL, or put this in `.vscode/mcp.json`:

```json
{
  "servers": {
    "arianet": { "type": "http", "url": "https://mcp.ariaservice.net/mcp" }
  }
}
```

Command line: `code --add-mcp '{"name":"arianet","type":"http","url":"https://mcp.ariaservice.net/mcp"}'`

### Gemini CLI (extension: MCP server + context)

```bash
gemini extensions install https://github.com/ariaservice/arianet-ai
```

Then run `/mcp auth arianet` inside Gemini CLI to sign in.

### Windsurf

In Cascade open the MCP config file (**Open MCP config file**) and add:

```json
{
  "mcpServers": {
    "arianet": { "serverUrl": "https://mcp.ariaservice.net/mcp" }
  }
}
```

### Codex CLI

```bash
codex mcp add arianet --url https://mcp.ariaservice.net/mcp
codex mcp login arianet
```

### Any other MCP client

Use the URL `https://mcp.ariaservice.net/mcp` with the **Streamable HTTP** transport and OAuth. Client registration is
automatic (dynamic client registration or a client ID metadata document); no client ID or secret is needed.

## What is in this repository

| Path | What it is |
|---|---|
| `.claude-plugin/marketplace.json` | Claude Code plugin marketplace `arianet` |
| `plugins/arianet/` | The `arianet` Claude Code plugin: `.mcp.json` (remote server) and skills |
| `gemini-extension.json`, `GEMINI.md` | Gemini CLI extension |
| `server.json` | Entry for the official MCP Registry (`net.ariaservice/arianet`) |
| `openai/`, `submission/` | The package for the ChatGPT plugin directory and its review material ([submission/README.md](submission/README.md)) |
| `assets/` | Arianet logo in square PNG sizes |

## Support and policies

- Support: support@ariaservice.net · [ariaservice.net/contact](https://www.ariaservice.net/contact)
- Terms: [ariaservice.net/terms](https://ariaservice.net/terms) · Privacy: [ariaservice.net/privacy](https://ariaservice.net/privacy)
- Security reports: support@ariaservice.net

---

## آریانت برای دستیارهای هوش مصنوعی

این مخزن اتصال‌های رسمی دستیارهای هوش مصنوعی (Claude، ChatGPT، Cursor، VS Code، Gemini CLI، Windsurf و هر کلاینت
MCP) به حساب آریانت شماست. آدرس سرور MCP آریانت `https://mcp.ariaservice.net/mcp` است؛ ورود با OAuth انجام می‌شود و
توکن یا رمز عبور به دستیار نمی‌دهید. هنگام اتصال، صفحهٔ تأیید پنل آریانت باز می‌شود و حساب و سطح دسترسی را خودتان
انتخاب می‌کنید (پیش‌فرض «فقط مشاهده»). هر وقت بخواهید اتصال را در پنل، بخش «اتصال‌های هوش مصنوعی» محدود یا قطع کنید.

نصب در Claude Code:

```text
/plugin marketplace add ariaservice/arianet-ai
/plugin install arianet@arianet
```

راهنمای کامل فارسی: [docs.ariaservice.net/ai-assistants](https://docs.ariaservice.net/ai-assistants)

## License

MIT
