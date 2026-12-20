-- Reference Postgres schema for when SQLite is no longer enough.
-- Same tables as server/src/store.js, with business_id on every row so one install can serve many businesses.
-- Not wired into the app yet: the store module is the one place to swap.

CREATE TABLE businesses (
  id          text PRIMARY KEY CHECK (id ~ '^[a-z0-9_-]{1,40}$'),
  name        text NOT NULL,
  created_at  timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE agents (
  id            text PRIMARY KEY,
  business_id   text NOT NULL REFERENCES businesses (id),
  name          text NOT NULL,
  email         text NOT NULL UNIQUE,
  password_hash text NOT NULL,            -- use argon2 or bcrypt, never plain text
  created_at    timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE conversations (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  business_id   text NOT NULL REFERENCES businesses (id),
  customer_id   uuid NOT NULL DEFAULT gen_random_uuid(),
  customer_name text NOT NULL,
  channel       text NOT NULL DEFAULT 'web' CHECK (channel IN ('web', 'whatsapp', 'sms')),
  lang          text NOT NULL DEFAULT 'en',
  status        text NOT NULL DEFAULT 'unclaimed' CHECK (status IN ('unclaimed', 'claimed', 'resolved')),
  agent_id      text REFERENCES agents (id),
  last_message  text,
  message_count integer NOT NULL DEFAULT 0,
  created_at    timestamptz NOT NULL DEFAULT now(),
  updated_at    timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX conversations_inbox ON conversations (business_id, status, updated_at DESC);

CREATE TABLE messages (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  conversation_id uuid NOT NULL REFERENCES conversations (id) ON DELETE CASCADE,
  business_id     text NOT NULL REFERENCES businesses (id),
  sender          text NOT NULL CHECK (sender IN ('customer', 'agent', 'system')),
  sender_name     text NOT NULL,
  body            text NOT NULL,
  ai_assisted     boolean NOT NULL DEFAULT false,
  created_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX messages_thread ON messages (conversation_id, created_at);

-- Claiming a chat must be atomic. Same idea as the SQLite UPDATE ... WHERE status = 'unclaimed':
--   UPDATE conversations SET status = 'claimed', agent_id = $1, updated_at = now()
--   WHERE id = $2 AND business_id = $3 AND status = 'unclaimed'
--   RETURNING *;       -- zero rows back means someone else got there first
