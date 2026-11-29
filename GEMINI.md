# Arianet

This extension connects the `arianet` MCP server (`https://mcp.ariaservice.net/mcp`) to the user's Arianet
(ariaservice.net) cloud account: cloud servers, VPS, dedicated servers, hosting, domains, SMS and Arianet BaaS.

## Connecting

If the `arianet` tools ask for authentication, tell the user to run `/mcp auth arianet`. The Arianet panel opens in
the browser; they sign in, choose the account and permission level (read-only by default) and approve. They can
narrow or revoke the connection in the panel under **AI connections** (`/users/ai-connections`).

## Working with the account

1. Call `whoami` first to learn the account and the permissions of this connection.
2. `account_overview` summarises services and balance; `estimate_cost` prices something before you suggest it.
3. To find any other operation: `search_api` → `describe_api` → `call_api`.
4. Paid or irreversible actions are approved by the user in the Arianet panel, not in the chat. Pass on the approval
   link the server returns and wait.
5. Secrets (passwords, private keys, service role keys) are never returned. Send the user to the panel instead of
   asking them to paste secrets into the chat.
6. Answer in the user's language; most Arianet users write in Persian.

## Building on Arianet BaaS

Before writing code for an Arianet BaaS app, read https://docs.ariaservice.net/en/baas/llms.txt (Persian:
https://docs.ariaservice.net/baas/llms.txt) and follow it. Start new apps from
https://github.com/ariaservice/arianet-baas-starter (its AGENTS.md has the full rules). Key rules:

- Deploy = git push. Layout: `package.json` (site), `arianet/config.toml`, `arianet/migrations/*.sql`,
  `arianet/functions/<name>/index.ts`.
- Never edit an applied migration; add a new file. Every new table: enable row level security and add policies
  using `(select auth.uid())`.
- The anon key is public; the service role key bypasses RLS and must never be in browser code, a repository, a build
  variable or the chat.
