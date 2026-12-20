import { DatabaseSync } from 'node:sqlite';
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

const toConversation = (r) =>
  r && {
    id: r.id,
    businessId: r.business_id,
    customerId: r.customer_id,
    customerName: r.customer_name,
    lang: r.lang,
    status: r.status,
    agentId: r.agent_id,
    agentName: r.agent_name,
    createdAt: r.created_at,
    updatedAt: r.updated_at,
    lastMessage: r.last_message,
    messageCount: r.message_count,
  };

const toMessage = (r) => ({
  id: r.id,
  conversationId: r.conversation_id,
  sender: r.sender,
  senderName: r.sender_name,
  body: r.body,
  aiAssisted: Boolean(r.ai_assisted),
  createdAt: r.created_at,
});

/**
 * SQLite store using the sqlite module built into Node 22. No native build step,
 * one file on disk, fine for a small desk. The same shape is in ../../docs for
 * Postgres when you outgrow it.
 */
export function openStore(file = ':memory:') {
  if (file !== ':memory:') fs.mkdirSync(path.dirname(file), { recursive: true });
  const db = new DatabaseSync(file);

  db.exec(`
    PRAGMA journal_mode = WAL;
    PRAGMA foreign_keys = ON;

    CREATE TABLE IF NOT EXISTS conversations (
      id            TEXT PRIMARY KEY,
      business_id   TEXT NOT NULL,
      customer_id   TEXT NOT NULL,
      customer_name TEXT NOT NULL,
      lang          TEXT NOT NULL DEFAULT 'en',
      status        TEXT NOT NULL DEFAULT 'unclaimed'
                    CHECK (status IN ('unclaimed', 'claimed', 'resolved')),
      agent_id      TEXT,
      agent_name    TEXT,
      created_at    INTEGER NOT NULL,
      updated_at    INTEGER NOT NULL,
      last_message  TEXT,
      message_count INTEGER NOT NULL DEFAULT 0
    );
    CREATE INDEX IF NOT EXISTS idx_conv_business
      ON conversations (business_id, updated_at DESC);

    CREATE TABLE IF NOT EXISTS messages (
      id              TEXT PRIMARY KEY,
      conversation_id TEXT NOT NULL REFERENCES conversations (id) ON DELETE CASCADE,
      sender          TEXT NOT NULL CHECK (sender IN ('customer', 'agent', 'system')),
      sender_name     TEXT NOT NULL,
      body            TEXT NOT NULL,
      ai_assisted     INTEGER NOT NULL DEFAULT 0,
      created_at      INTEGER NOT NULL
    );
    CREATE INDEX IF NOT EXISTS idx_msg_conv ON messages (conversation_id, created_at);
  `);

  const q = {
    insertConv: db.prepare(
      `INSERT INTO conversations (id, business_id, customer_id, customer_name, lang, created_at, updated_at)
       VALUES (?, ?, ?, ?, ?, ?, ?)`,
    ),
    getConv: db.prepare('SELECT * FROM conversations WHERE id = ?'),
    listConv: db.prepare(
      `SELECT * FROM conversations
       WHERE business_id = ? AND message_count > 0
       ORDER BY updated_at DESC LIMIT ?`,
    ),
    insertMsg: db.prepare(
      `INSERT INTO messages (id, conversation_id, sender, sender_name, body, ai_assisted, created_at)
       VALUES (?, ?, ?, ?, ?, ?, ?)`,
    ),
    bumpConv: db.prepare(
      `UPDATE conversations
       SET message_count = message_count + 1, updated_at = ?, last_message = COALESCE(?, last_message)
       WHERE id = ?`,
    ),
    lastMsgs: db.prepare(
      `SELECT * FROM messages WHERE conversation_id = ?
       ORDER BY created_at DESC, rowid DESC LIMIT ?`,
    ),
    claim: db.prepare(
      `UPDATE conversations SET status = 'claimed', agent_id = ?, agent_name = ?, updated_at = ?
       WHERE id = ? AND status = 'unclaimed'`,
    ),
    release: db.prepare(
      `UPDATE conversations SET status = 'unclaimed', agent_id = NULL, agent_name = NULL, updated_at = ?
       WHERE id = ? AND status = 'claimed' AND agent_id = ?`,
    ),
    resolve: db.prepare(
      `UPDATE conversations SET status = 'resolved', updated_at = ?
       WHERE id = ? AND status = 'claimed' AND agent_id = ?`,
    ),
    reopen: db.prepare(
      `UPDATE conversations SET status = 'unclaimed', agent_id = NULL, agent_name = NULL, updated_at = ?
       WHERE id = ? AND status = 'resolved'`,
    ),
  };

  return {
    createConversation({ businessId, customerName, lang }) {
      const id = crypto.randomUUID();
      const customerId = crypto.randomUUID();
      const now = Date.now();
      q.insertConv.run(id, businessId, customerId, customerName, lang, now, now);
      return toConversation(q.getConv.get(id));
    },

    getConversation: (id) => toConversation(q.getConv.get(String(id))),

    listConversations: (businessId, limit = 200) =>
      q.listConv.all(businessId, limit).map(toConversation),

    addMessage({ conversationId, sender, senderName, body, aiAssisted = false }) {
      const id = crypto.randomUUID();
      const now = Date.now();
      const preview = sender === 'system' ? null : body.slice(0, 120);
      db.exec('BEGIN');
      try {
        q.insertMsg.run(id, conversationId, sender, senderName, body, aiAssisted ? 1 : 0, now);
        q.bumpConv.run(now, preview, conversationId);
        db.exec('COMMIT');
      } catch (err) {
        db.exec('ROLLBACK');
        throw err;
      }
      return { id, conversationId, sender, senderName, body, aiAssisted: Boolean(aiAssisted), createdAt: now };
    },

    listMessages: (conversationId, limit = 100) =>
      q.lastMsgs.all(conversationId, limit).reverse().map(toMessage),

    claim: (id, agent) => q.claim.run(agent.id, agent.name, Date.now(), id).changes === 1,
    release: (id, agentId) => q.release.run(Date.now(), id, agentId).changes === 1,
    resolve: (id, agentId) => q.resolve.run(Date.now(), id, agentId).changes === 1,
    reopen: (id) => q.reopen.run(Date.now(), id).changes === 1,

    close: () => db.close(),
  };
}
