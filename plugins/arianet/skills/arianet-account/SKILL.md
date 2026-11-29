---
name: arianet-account
description: Answer questions about and work with the user's Arianet (ariaservice.net) cloud account through the Arianet MCP server - servers (cloud, VPS, dedicated), hosting, domains, BaaS projects, balance, invoices and costs. Use when the user mentions Arianet, Ariaservice, آریانت or their Arianet servers, bills or resources.
---

# Working with an Arianet account

Arianet (ariaservice.net) is a cloud provider: cloud servers, VPS, dedicated servers, shared hosting, domains, SMS
and Arianet BaaS. This plugin connects the `arianet` MCP server at `https://mcp.ariaservice.net/mcp`.

## Connecting

If the `arianet` tools are not available or answer that authentication is needed, tell the user to run `/mcp`, pick
`arianet` and choose **Authenticate**. The Arianet panel opens in the browser; they sign in, choose the account and
the permission level («فقط مشاهده» / read-only is the default) and approve. They can narrow or revoke the connection
at any time in the panel under **AI connections** (`/users/ai-connections`).

## How to work

1. Start with `whoami` to learn the account and the permissions of this connection. Do not assume more.
2. Use `account_overview` for a summary of services and balance.
3. To find an operation, call `search_api` with a few words (for example `list cloud servers`, `invoice`), then
   `describe_api` for its inputs, then `call_api`.
4. Use `estimate_cost` before suggesting anything that costs money and show the user the price.
5. Paid or irreversible actions are approved by the user in the Arianet panel, not in the chat. Pass on the approval
   link the server gives and wait for the user.
6. Passwords, private keys and service-role keys are never returned by the server. Point the user to the panel page
   instead of asking them to paste a secret into the chat.

## Language

Most Arianet users write in Persian. Answer in the user's language. Always state prices with the currency
the tool returns.

## Documentation

- https://docs.ariaservice.net/en/llms.txt (English) and https://docs.ariaservice.net/llms.txt (Persian)
- Connecting AI assistants: https://docs.ariaservice.net/en/ai-assistants
