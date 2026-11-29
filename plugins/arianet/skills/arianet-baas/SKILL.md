---
name: arianet-baas
description: Build, change and deploy a web or mobile app backend on Arianet BaaS (Postgres with row level security, Auth, Storage, Realtime, Edge Functions and static Sites deployed with git push). Use when the user wants to create or work on an app hosted on Arianet BaaS, a repository with an arianet/ folder (config.toml, migrations, functions), a *.baas.arianet.app project or a *.site.arianet.app site.
---

# Building on Arianet BaaS

Arianet BaaS is a backend for web and mobile apps: a Postgres database with row level security (RLS) and an instant
REST API, Auth, Storage, Realtime, Edge Functions (Deno) and static Sites, deployed from a GitHub or GitLab repository
on every git push. Each project lives at `https://<ref>.baas.arianet.app`; sites at `https://<site>.site.arianet.app`.

## Read the current rules first

Before writing code, fetch the documentation written for coding assistants and follow it over anything below:

- English: https://docs.ariaservice.net/en/baas/llms.txt (every BaaS page in one file: https://docs.ariaservice.net/en/baas/llms-full.txt)
- Persian (the site's default language): https://docs.ariaservice.net/baas/llms.txt
- Whole platform (cloud, VPS, hosting, CLI, API): https://docs.ariaservice.net/en/llms.txt

Any page is also available as Markdown by adding `.md` to its URL.

## Start from the template

For a new app, start from https://github.com/ariaservice/arianet-baas-starter. Its `AGENTS.md` contains the full rules
with working examples of auth, RLS, storage, realtime and an Edge Function.

## Repository layout and deploy

- `package.json`: the site, built with `npm run build` (Node.js 22; pnpm 9 or yarn 1 chosen by lock file). Output in
  `dist`, `build`, `out` or `public`. Static output only, no server-side rendering.
- `arianet/config.toml`: auth, storage buckets, cron and function settings. Unknown keys fail the deploy
  (`invalid_config`). Only differences are applied; removing an entry deletes nothing.
- `arianet/migrations/*.sql`: applied in name order (`0001_init.sql`, `0002_...`), all pending files in one
  transaction (do not write BEGIN/COMMIT), each file once.
- `arianet/functions/<name>/index.ts`: Edge Functions (`Deno.serve(handler)`), shared code in `arianet/functions/_shared/`.

Deploy = git push to the production branch. The pipeline builds the site, runs new migrations, applies config
differences, deploys changed functions and publishes the site last. The first failing step stops it and the project
keeps what it had. Other branches and merge requests get a preview at `https://<branch>--<site>.site.arianet.app`
that applies no backend changes but uses the same database.

## Rules you must not break

1. **Never edit an applied migration** (`migration_changed`); write a new file.
2. **Every new table gets RLS**: `alter table ... enable row level security;` plus one policy per action using
   `(select auth.uid())`, with `with check` on writes. File access is controlled by policies on `storage.objects`.
3. **The anon key is public** and may ship in browser code; RLS is what protects the data.
4. **The service role key bypasses RLS.** Use it only inside Edge Functions or servers. Never put it in browser code,
   a repository, a build variable or the chat. If you need it, ask the user to set it as a project secret in the
   Arianet panel.
5. Realtime on a table: `alter publication baas_realtime add table public.<table>;`
6. Build variables are not secret. Frameworks that only expose prefixed variables need `ARIANET_BAAS_URL` and
   `ARIANET_BAAS_ANON_KEY` mapped (for example Vite `envPrefix`).

## Using the Arianet MCP server

This plugin connects the `arianet` MCP server (`https://mcp.ariaservice.net/mcp`). The first time a tool is used,
Claude Code asks the user to sign in: run `/mcp`, pick `arianet` and choose **Authenticate**; the Arianet panel opens
and the user picks the account and the permission level. Nothing is shared until they approve.

- `whoami` and `account_overview` show which account and permissions the connection has.
- `search_api`, `describe_api` and `call_api` reach the rest of the Arianet API within those permissions.
- When the server offers task tools (for example deploy status and logs), prefer them to raw API calls.
- Paid or irreversible actions are approved by the user in the Arianet panel, never in the chat. Give the user the
  approval link the server returns and wait; never try to work around a refusal.

## When something fails

Read the deploy's error code and logs first, then the matching section of
https://docs.ariaservice.net/en/baas/git.md (troubleshooting by error code). Fix the cause in a new commit; do not
force-push over the production branch.
