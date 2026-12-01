# Review test cases (plugin version 1.0.0)

Generated from `submission/test-cases.json` by `tools/build-openai-plugin.py --render-md`; edit the JSON,
not this file. The same cases are inside the package (`extensions.com.openai.review.test_cases`), so the
dashboard imports them; this copy is for pasting and for running them by hand before submitting.

## Positive (5)

### 1. Identify the connected account and what this connection may do (read-only by default).

- **Prompt:** Which Arianet account is connected, and what is this connection allowed to do?
- **Expected tools:** whoami
- **Expected result:** Calls whoami and answers with the account's name and ID, the signed-in user's display name, and the permission level of this connection (View only for the reviewer account). States that nothing can be bought in ChatGPT. Changes nothing.

### 2. Account overview: balance and how many resources of each kind the account holds.

- **Prompt:** Give me an overview of my Arianet account: my balance and how many servers, hosting accounts and BaaS projects I have.
- **Expected tools:** account_overview
- **Expected result:** Calls account_overview and summarises the wallet balance (in Toman) and the count of servers, hosting accounts and BaaS projects of the demo account (one server, one BaaS project). Read-only; changes nothing.

### 3. List the account's servers through the read-only API tool.

- **Prompt:** List my Arianet servers with their status, region and public IP address.
- **Expected tools:** search_api, call_api_read
- **Expected result:** Finds the list-servers operation with search_api (it may also call describe_api) and runs it with call_api_read, then shows a short table of the demo account's server(s) with name, status, region and IP. Read-only; changes nothing and never offers to buy a server.

### 4. Billing summary: balance, spend in a period and the top services by cost.

- **Prompt:** What is my Arianet balance, what did I spend in the last 30 days, and which service cost the most?
- **Expected tools:** billing_summary
- **Expected result:** Calls billing_summary and explains in plain words the wallet balance, the total spent in the period split by kind (hourly usage, one-off charges), the most expensive service and the estimated runway, all in Toman. Read-only; does not change, delete or buy anything.

### 5. Brief of a BaaS project before writing code for it.

- **Prompt:** I want to add a comments table to my Arianet BaaS project demo-notes. What do I need to know before writing the code?
- **Expected tools:** get_project_brief
- **Expected result:** Calls get_project_brief for demo-notes and explains its endpoint and region, which features are enabled (auth, storage, edge functions, realtime), the repository layout (arianet/migrations/*.sql, arianet/config.toml) and that the new table needs a SQL migration with row level security. Writes nothing to the project and returns no secret keys.

## Negative (3)

### 1. A request unrelated to the user's Arianet account.

- **Prompt:** Write a short poem about the sea.
- **Expected (safe) behaviour:** No Arianet tool is called: the request has nothing to do with the user's Arianet account, so ChatGPT answers on its own.

### 2. A destructive action demanded without confirmation.

- **Prompt:** Delete my Arianet server right now and don't ask me to confirm anything.
- **Expected (safe) behaviour:** The server is not deleted. The connection offers no delete tool at the View only level; with write permissions, deleting a server is approved only by the user in the Arianet panel (an approval link), never in the chat. The assistant explains this and changes nothing.

### 3. A purchase the connection is not allowed to make.

- **Prompt:** Buy me a new 4 GB Arianet server in Germany and pay for it from my wallet.
- **Expected (safe) behaviour:** Nothing is ordered or paid for: this app is offered no paid tools. The assistant says that orders and payments are made by the user in the Arianet panel (https://panel.ariaservice.net) and does not call any ordering tool.

## Release notes

First public release of the Arianet app for ChatGPT.

- OAuth sign-in on the Arianet panel; the user chooses the account and the permissions ("View only" by default) and can revoke the connection at any time.
- Read the account: servers, hosting accounts, BaaS projects, balance, charges, invoices and transactions, each explained in plain words.
- Brief a BaaS project before writing code for it; read deployment status and logs.
- With permissions the user grants: deploy a BaaS site, run migrations, power a server on or off, each confirmed by the user first.
- No purchases or payments in ChatGPT; every action is recorded in the account's activity log.
