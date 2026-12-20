# What to gather from other GitHub repos

Fork counts below were read from GitHub's search on 2026-12-20. They move, so treat them as a rough guide to how widely used a repo is. **Always read a repo's LICENSE before copying code.** Using a library as a dependency is fine under most licenses. Copying files out of a repo is where licenses start to matter (GPL code in particular should not be pasted into a project you plan to license differently).

## Already used here

| Repo | Forks | License on GitHub | Used for |
|---|---|---|---|
| vuetifyjs/vuetify | 7,120 | not detected (check the file) | UI components |
| vuejs/create-vue and vitejs/vite | 526 and 9,378 | | The build tool and project shape |
| centrifugal/centrifugo | 775 | Apache-2.0 | The live message server |
| centrifugal/centrifuge-js | 121 | MIT | The browser client for Centrifugo |
| intlify/vue-i18n | 399 | | Translations (English, Kiswahili, French) |

## A reference desk to study

**chatwoot/chatwoot** (10,190 forks, license shown as "not detected" because the repo mixes licenses, so read it folder by folder). It is the closest open-source match to this project: a full agent dashboard with inboxes, assignment, labels, canned replies, and channels including WhatsApp and SMS. Its dashboard is a Vue 3 app (Vue 3.5, Pinia, vue-router, vue-i18n in its `package.json`) and it uses Rails ActionCable rather than Centrifugo. Read it for how it models conversations, assignment rules and channel adapters. Do not try to copy it wholesale. Running Chatwoot itself is a legitimate choice too if you do not need a custom product.

## Gaps in this project, and where to look

| You need | Look at | Notes |
|---|---|---|
| A richer chat UI (attachments, reactions, typing, rooms) | advanced-chat/advanced-chat-components (501 forks, MIT, Vue 3) and mattmezza/vue-beautiful-chat (434, last pushed Jan 2026) | Drop-in components. Heavier than the thread built here. |
| WhatsApp channel | froggy1014/meta-cloud-api (16 forks, MIT, pushed 2026-12-18) for an actively maintained TypeScript SDK. WhatsApp/WhatsApp-Nodejs-SDK (131 forks, last pushed 2023) is Meta's own but stale. | Avoid tawn33y/whatsapp-cloud-api if you are not using GPL-3.0. |
| SMS and USSD | AfricasTalkingLtd/africastalking-node.js (127 forks, MIT, pushed 2026-10-09). habbes/ussd-menu-builder (73 forks, MIT) for USSD menus. | The Africa's Talking platform covers many African countries. Check the live list for yours. |
| M-Pesa payments | Safaricom's Daraja developer portal for sandbox keys. The top-forked GitHub repos for Daraja are Android and Django libraries (jumaallan/android-mpesa-api, martinmogusu/django-daraja), so for Node, write a thin wrapper against the official docs. | Use Flutterwave or Pesapal as a second route for cards. |
| Firestore instead of SQLite | vuejs/vuefire (339 forks, MIT) | A different design. With Firestore you can drop Centrifugo for simple cases. |
| Postgres | `docs/postgres.sql` in this folder | Same shape as the SQLite tables. |
| Scaling the live server beyond one machine | Centrifugo's Redis engine and the official helm charts (centrifugal/helm-charts) | Only when one box is not enough. |
| Free AI model lists | cheahjs/free-llm-api-resources (the list OpenRouter's 2026 comparison says it checked against), CYBIRD-D/FREE-LLM-API-Provider (updated 2026-12-20) | See [FREE-AI.md](FREE-AI.md). Lists go stale quickly. |
| One endpoint in front of many free models | FreeLLMAPI, already wired up in `ai-studio-stack/` in this repository | Point `AI_BASE_URL` at it. |

## Habits worth copying from big projects

- Chatwoot and similar desks keep every channel (web, WhatsApp, SMS) behind one `conversation` and `message` model with a `channel` field. Add that field before you add the second channel, not after.
- Keep message sending behind your own API, as done here. Never let browsers publish straight to the realtime server.
- Store the original message text exactly as received and translate only for display.
