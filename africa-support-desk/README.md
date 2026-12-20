# africa-support-desk

An open customer support chat desk you can run yourself. Businesses get an agent inbox. Their customers get a chat page they can link to or embed on a website. Messages arrive live.

Built with **Vue 3, Vuetify 3, Vite, Pinia, vue-i18n** on the front, **Node + Express + SQLite** on the back, and **Centrifugo** for live messages. English, Kiswahili and French are included.

> **How AI is used here.** The AI only writes a *draft* for a human agent. The agent edits it and presses send. Replies that began as an AI draft carry an "AI-assisted" label, and the customer page tells people up front that some replies are drafted with AI. There is no auto-reply and no way to make an agent look like a different person. Keep it that way: customers should know who and what they are talking to.

## What you get

| Piece | What it does |
|---|---|
| Agent inbox | Waiting, Mine and Resolved tabs. An agent takes ("claims") a chat so two people never answer the same customer. Give back and resolve are one tap. |
| Customer chat page | `/chat/<businessId>`. Remembers the visitor, so they return to the same conversation. Works as a link or in an iframe. |
| Live messages | Centrifugo over WebSocket. If it is down or the network drops, both screens quietly refresh every few seconds instead. |
| AI draft button | Any OpenAI-style endpoint: Groq, OpenRouter, Gemini, Cloudflare Workers AI, your own Ollama, or your FreeLLMAPI gateway. See [docs/FREE-AI.md](docs/FREE-AI.md). |
| Multi-business | Every chat belongs to a `businessId`. Agents only see their own business. |
| Low-data friendly | Tree-shaken Vuetify, inline SVG icons, system fonts, lazy-loaded screens. |

## Run it on your laptop

You need Node 22.13 or newer, and Docker for Centrifugo (or any other way to run it).

```bash
npm install

# 1. Centrifugo (live messages). The values match the development defaults in server/src/config.js.
docker run --rm -p 8000:8000 \
  -e CENTRIFUGO_CLIENT_TOKEN_HMAC_SECRET_KEY=dev-hmac-secret-change-me-please \
  -e CENTRIFUGO_HTTP_API_KEY=dev-api-key-change-me-please \
  -e CENTRIFUGO_CLIENT_ALLOWED_ORIGINS=http://localhost:5173 \
  centrifugo/centrifugo:v6 centrifugo

# 2. API server (port 3000)
npm run dev:server

# 3. Web app (port 5173)
npm run dev:web
```

- Agent: <http://localhost:5173/login> with `agent@example.com` / `change-me-now` (development only).
- Customer: <http://localhost:5173/chat/demo>. Open it in a private window.

No Docker? Skip step 1. Everything still works, it just refreshes every few seconds instead of instantly.

## Put it on a server

```bash
cp .env.example .env     # fill in the secrets and your domain, see the comments inside
docker compose up -d --build
```

This starts Caddy (automatic HTTPS, gzip and zstd), the desk, and Centrifugo. Where to host it in Africa, and what to expect, is in [docs/AFRICA-DEPLOY.md](docs/AFRICA-DEPLOY.md).

## Put the chat on a customer's website

```html
<iframe
  src="https://desk.example.com/chat/demo"
  title="Chat with us"
  style="position:fixed;right:16px;bottom:16px;width:360px;height:520px;border:0;border-radius:12px;box-shadow:0 4px 24px rgba(0,0,0,.2)">
</iframe>
```

Set `EMBED_ORIGINS` to the sites allowed to frame the chat page. By default nobody can.

## Settings

All through environment variables (see `.env.example`).

| Variable | Meaning |
|---|---|
| `APP_JWT_SECRET` | Signs login tokens. Required in production. |
| `CENTRIFUGO_HMAC_SECRET` | Must equal Centrifugo's client token secret. Required in production. |
| `CENTRIFUGO_API_KEY` | Must equal Centrifugo's HTTP API key. Required in production. |
| `CENTRIFUGO_API_URL` | Where the server publishes events. Default `http://localhost:8000/api`. |
| `CENTRIFUGO_PUBLIC_URL` | WebSocket address the browser connects to, such as `wss://desk.example.com/connection/websocket`. |
| `BUSINESSES_JSON` | `[{"id":"demo","name":"Demo Shop"}]`. Ids use a-z, 0-9, `_` and `-`. |
| `AGENTS_JSON` | `[{"id":"a1","name":"Amina","email":"...","password":"...","businessId":"demo"}]`. Required in production. |
| `EMBED_ORIGINS` | Space or comma separated sites allowed to embed `/chat/<id>`. |
| `AI_BASE_URL`, `AI_MODEL`, `AI_API_KEY` | Turn on the AI draft button. Leave empty to hide it. |
| `DATABASE_FILE` | SQLite file. Default `./data/desk.db`. Back this file up. |
| `TRUST_PROXY` | Set to `1` behind Caddy or Nginx so rate limits see real visitor addresses. |

## Tests

```bash
npm test          # 15 API tests (node:test): claim rules, business isolation, token scoping, AI fallback
npm run build     # production build of the web app
```

What has been checked, and what has not:

- Checked: the API tests above, the production build, and a headless Chrome run of the whole story (customer writes, agent signs in, claims, requests an AI draft, sends, customer sees the reply and the AI-assisted label, resolve, Swahili switch, returning customer). That run used the polling fallback and a stand-in for Centrifugo's publish API.
- **Not checked here:** a real Centrifugo server (Docker and release downloads were blocked in the build sandbox), the `Dockerfile`, and `docker-compose.yml`. The Centrifugo settings follow its v6 documentation, but run it once on your side and tell me if anything is off. The first thing to check is that the "Reconnecting" chip turns into "Live".

## Layout

```
server/        Express API, SQLite store, Centrifugo publishing, AI drafts, tests
web/           Vue 3 + Vuetify app: login, inbox, customer chat page
docs/          Which GitHub repos to learn from, free AI options, African hosting, Postgres schema
Dockerfile, docker-compose.yml, Caddyfile, .env.example
```

## Not built yet

WhatsApp, SMS and USSD channels, payments (M-Pesa), file uploads, typing indicators and read receipts, per-agent unread counts, an admin screen for agents and businesses, and Postgres. [docs/MATERIALS.md](docs/MATERIALS.md) lists the open-source repos to borrow ideas from for each.

The root of this repository is CC0. This folder follows that.
