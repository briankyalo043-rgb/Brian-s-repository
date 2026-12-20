# Hosting in Africa

Sources: African Exponent (15 Dec 2026), Console Connect's Africa Interconnection Report 2025, AWS and Microsoft announcements, and The Star (Kenya, 2026). Check provider pages for current prices and regions before you commit.

## Where the servers are

- **Full cloud regions exist in only two African countries.** South Africa has AWS, Microsoft Azure, Google Cloud and Oracle. Morocco has Oracle in Casablanca. Nigeria, Kenya, Egypt and Ghana have no full region from the big four, according to the December 2026 African Exponent report.
- **AWS Africa (Cape Town)**, `af-south-1`, has three availability zones. A Johannesburg local zone is also reported.
- **Azure** has regions in Johannesburg and Cape Town.
- **Google Cloud** has a Johannesburg presence, plus interconnect sites in Nairobi and Lagos.
- **Oracle** announced a Nairobi region in January 2024 with iXAfrica as the host partner. I could not confirm that it is live, so check before you plan around it.
- **Local data centres you can rent space or VPS from through resellers.** In Kenya: iXAfrica (Mombasa Road, Nairobi), Africa Data Centres (NBO1, Nairobi), PAIX Nairobi. Kenya has about 19 data centres, 15 of them in Nairobi. In Nigeria: Rack Centre (Lagos) and Africa Data Centres. Across the continent: Teraco (Johannesburg), Raxio, Equinix, Open Access Data Centres. Local hosting companies resell capacity in these buildings. Compare prices, support hours and whether they take local payment.

## A sensible path

1. **Start with one small server.** The desk, Centrifugo and Caddy fit on a 2 GB machine for a small team. Put it in the country where most of your first customers are. If you serve several countries, Cape Town or Johannesburg is a safe middle on the hyperscalers because they have full regions and good connections to the rest of the continent.
2. **Measure from real phones**, not from your laptop. Open `/chat/<id>` on the networks your customers use (Safaricom, Airtel, MTN, Vodacom) and look at how long the first message takes to appear. Chat is forgiving of distance. Payments and page loads are less so.
3. **Back up `/data`.** The SQLite file holds every conversation. Copy it off the machine daily (`sqlite3 desk.db ".backup backup.db"` makes a safe copy while the app runs).
4. **Move to Postgres** when you need several app servers or point-in-time recovery. `postgres.sql` in this folder has the same tables with `business_id` on everything. Run Centrifugo on its Redis engine at the same time so several nodes can share live messages.
5. **Add a second region** only when one is clearly too slow for a large group of customers.

## Why this app suits patchy networks

- Small downloads: Vuetify is tree-shaken, icons are inline SVG, no web font, screens load on demand. Caddy compresses with zstd and gzip.
- If the live connection drops, both screens quietly refresh every few seconds, so messages still arrive.
- Messages are saved before they are broadcast, so a missed live event never loses a message.
- Visitors keep their chat across page loads and phone sleep.

The first load for the customer chat page was about 130 to 150 KB of compressed JavaScript and CSS in the build I measured. Re-check after you add features.

## Channels that matter more than the website

Customers in Kenya and Nigeria live in WhatsApp (a 2026 ITWeb article cites about 70% WhatsApp use among smartphone owners in both countries), and SMS and USSD still reach everyone. A chat page alone will miss most of them. The next steps, in order:

1. Add a `channel` column to conversations (`web`, `whatsapp`, `sms`).
2. A webhook for the WhatsApp Cloud API that turns incoming messages into conversations, and a send function for agent replies. Meta's rules about 24-hour reply windows and approved templates apply.
3. SMS through Africa's Talking, which covers many African markets.
4. M-Pesa through Safaricom's Daraja if you take payments inside chats.

[MATERIALS.md](MATERIALS.md) lists the SDKs to start from.

## Rules to check

- Data protection laws (Kenya's Data Protection Act, Nigeria's Data Protection Act, South Africa's POPIA) apply to customer chats. Some require you to register as a data controller or processor. Ask a local lawyer.
- WhatsApp Business has its own policy and verification steps.
- Tell customers when AI helps draft replies. This app does, by design.
