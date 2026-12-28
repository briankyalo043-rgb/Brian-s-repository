# Putting it online

Needs a Linux server with Docker (4 GB RAM or more), and a domain pointing to it.

```
cp .env.example .env      # fill it in
docker compose up -d --build
docker compose exec app python -m app.users yourname
```

Open https://your-domain. Caddy gets the HTTPS certificate by itself.

- There is no public sign-up. You create each account with the last command.
- Answers are deleted after `RETENTION_DAYS`. Users can delete theirs any time.
- Recordings are not saved.
- Run one app process. Rate limits and current questions are kept in memory.
- Back up the `dbdata` volume if the history matters.
- Tell users what you store before they upload a CV. In Kenya, check your duties under the
  Data Protection Act.
