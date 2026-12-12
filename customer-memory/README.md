# Customer memory

Postgres tables for remembering what each business's customers like.

Needs an existing `businesses` table with a UUID `id`.

Run in order, once:

1. `001_schema.sql` creates the tables
2. `002_hardening.sql` stops data crossing between businesses
3. `003_save_preferences.sql` adds `save_preferences()`

Save preferences with:

```sql
SELECT save_preferences($1, $2, $3::jsonb);
```

`$1` is the business ID and `$2` the customer ID. Take both from the logged-in session, never from the JSON.

Test with `npm install && npm test`. It runs on an in-memory Postgres.
