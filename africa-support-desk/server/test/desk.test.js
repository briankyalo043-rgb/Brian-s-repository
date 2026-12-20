import { test } from 'node:test';
import assert from 'node:assert/strict';
import jwt from 'jsonwebtoken';
import { startApp, startMockAi } from './helpers.js';

async function openChat(env, text = 'Habari, order yangu iko wapi?') {
  const customer = await env.call('POST', '/api/widget/session', { body: { businessId: 'demo', name: 'Wanjiru', lang: 'sw' } });
  assert.equal(customer.status, 201);
  const { token, conversation } = customer.body;
  const sent = await env.call('POST', `/api/conversations/${conversation.id}/messages`, { token, body: { text } });
  assert.equal(sent.status, 201);
  return { token, id: conversation.id };
}

test('health and public config', async () => {
  const env = await startApp();
  try {
    assert.equal((await env.call('GET', '/health')).body.ok, true);
    const cfg = (await env.call('GET', '/api/config')).body;
    assert.equal(cfg.businesses.length, 2);
    assert.equal(cfg.businesses[0].password, undefined);
  } finally {
    env.close();
  }
});

test('login rejects bad credentials and accepts good ones', async () => {
  const env = await startApp();
  try {
    assert.equal((await env.call('POST', '/api/auth/login', { body: { email: 'amina@example.com', password: 'nope' } })).status, 401);
    assert.equal((await env.call('POST', '/api/auth/login', { body: { email: 'ghost@example.com', password: 'x' } })).status, 401);
    const ok = await env.call('POST', '/api/auth/login', { body: { email: 'AMINA@example.com', password: 'amina-pass-1' } });
    assert.equal(ok.status, 200);
    assert.equal(ok.body.agent.businessId, 'demo');
    assert.equal(ok.body.agent.password, undefined);
  } finally {
    env.close();
  }
});

test('a chat only shows in the inbox once the customer has written', async () => {
  const env = await startApp();
  try {
    const agent = await env.login('amina@example.com', 'amina-pass-1');
    const session = await env.call('POST', '/api/widget/session', { body: { businessId: 'demo', name: 'Wanjiru' } });
    assert.equal((await env.call('GET', '/api/conversations', { token: agent })).body.conversations.length, 0);
    await env.call('POST', `/api/conversations/${session.body.conversation.id}/messages`, {
      token: session.body.token,
      body: { text: 'Hello' },
    });
    const list = (await env.call('GET', '/api/conversations', { token: agent })).body.conversations;
    assert.equal(list.length, 1);
    assert.equal(list[0].status, 'unclaimed');
    assert.equal(list[0].customerId, undefined);
  } finally {
    env.close();
  }
});

test('claim flow: one agent wins, others are blocked, reply needs a claim', async () => {
  const env = await startApp();
  try {
    const amina = await env.login('amina@example.com', 'amina-pass-1');
    const baraka = await env.login('baraka@example.com', 'baraka-pass-1');
    const { id } = await openChat(env);

    const early = await env.call('POST', `/api/conversations/${id}/messages`, { token: amina, body: { text: 'Hi' } });
    assert.equal(early.status, 409);
    assert.equal(early.body.error, 'claim_first');

    assert.equal((await env.call('POST', `/api/conversations/${id}/claim`, { token: amina })).status, 200);
    assert.equal((await env.call('POST', `/api/conversations/${id}/claim`, { token: baraka })).status, 409);

    const blocked = await env.call('POST', `/api/conversations/${id}/messages`, { token: baraka, body: { text: 'Mine now' } });
    assert.equal(blocked.status, 409);

    const reply = await env.call('POST', `/api/conversations/${id}/messages`, {
      token: amina,
      body: { text: 'Karibu, nakusaidia sasa.', aiAssisted: true },
    });
    assert.equal(reply.status, 201);
    assert.equal(reply.body.message.aiAssisted, true);
    assert.equal(reply.body.message.senderName, 'Amina');

    // Release hands it back, then Baraka can take it.
    assert.equal((await env.call('POST', `/api/conversations/${id}/release`, { token: amina })).status, 200);
    assert.equal((await env.call('POST', `/api/conversations/${id}/claim`, { token: baraka })).status, 200);
  } finally {
    env.close();
  }
});

test('agents of another business cannot see or touch a chat', async () => {
  const env = await startApp();
  try {
    const chidi = await env.login('chidi@example.com', 'chidi-pass-1');
    const { id } = await openChat(env);
    assert.equal((await env.call('GET', '/api/conversations', { token: chidi })).body.conversations.length, 0);
    assert.equal((await env.call('GET', `/api/conversations/${id}/messages`, { token: chidi })).status, 404);
    assert.equal((await env.call('POST', `/api/conversations/${id}/claim`, { token: chidi })).status, 404);
  } finally {
    env.close();
  }
});

test('a customer can only read their own chat, and cannot use agent routes', async () => {
  const env = await startApp();
  try {
    const a = await openChat(env, 'first customer');
    const b = await openChat(env, 'second customer');
    assert.equal((await env.call('GET', `/api/conversations/${a.id}/messages`, { token: b.token })).status, 404);
    assert.equal((await env.call('GET', `/api/conversations/${a.id}/messages`, { token: a.token })).status, 200);
    assert.equal((await env.call('GET', '/api/conversations', { token: a.token })).status, 403);
    assert.equal((await env.call('POST', `/api/conversations/${a.id}/claim`, { token: a.token })).status, 403);
    assert.equal((await env.call('GET', '/api/conversations')).status, 401);
  } finally {
    env.close();
  }
});

test('a returning customer gets the same chat back', async () => {
  const env = await startApp();
  try {
    const first = await openChat(env, 'remember me');
    const again = await env.call('POST', '/api/widget/session', { body: { businessId: 'demo', token: first.token } });
    assert.equal(again.status, 200);
    assert.equal(again.body.conversation.id, first.id);
    assert.equal(again.body.messages.length, 1);
    assert.equal(again.body.messages[0].body, 'remember me');
  } finally {
    env.close();
  }
});

test('customer writing after resolve reopens the chat', async () => {
  const env = await startApp();
  try {
    const amina = await env.login('amina@example.com', 'amina-pass-1');
    const { id, token } = await openChat(env);
    await env.call('POST', `/api/conversations/${id}/claim`, { token: amina });
    assert.equal((await env.call('POST', `/api/conversations/${id}/resolve`, { token: amina })).body.conversation.status, 'resolved');
    const again = await env.call('POST', `/api/conversations/${id}/messages`, { token, body: { text: 'One more thing' } });
    assert.equal(again.body.conversation.status, 'unclaimed');
  } finally {
    env.close();
  }
});

test('messages are validated and trimmed', async () => {
  const env = await startApp();
  try {
    const { id, token } = await openChat(env);
    assert.equal((await env.call('POST', `/api/conversations/${id}/messages`, { token, body: { text: '   ' } })).status, 400);
    const long = await env.call('POST', `/api/conversations/${id}/messages`, { token, body: { text: 'x'.repeat(5000) } });
    assert.equal(long.body.message.body.length, 2000);
  } finally {
    env.close();
  }
});

test('events are published to Centrifugo with the API key and the right channels', async () => {
  const env = await startApp();
  try {
    const { id } = await openChat(env);
    const channels = env.centrifugo.calls.map((c) => c.body.channel);
    assert.ok(channels.includes(`conv_${id}`));
    assert.ok(channels.includes('inbox_demo'));
    assert.ok(env.centrifugo.calls.every((c) => c.url === '/api/publish'));
    assert.ok(env.centrifugo.calls.every((c) => c.auth === 'apikey test-api-key-0123456789'));
    const inbox = env.centrifugo.calls.find((c) => c.body.channel === 'inbox_demo');
    assert.equal(inbox.body.data.type, 'conversation');
    assert.equal(inbox.body.data.conversation.customerId, undefined);
  } finally {
    env.close();
  }
});

test('a dead Centrifugo does not break sending', async () => {
  const env = await startApp({ CENTRIFUGO_API_URL: 'http://127.0.0.1:9/api' });
  try {
    const { id, token } = await openChat(env, 'still works');
    const msgs = await env.call('GET', `/api/conversations/${id}/messages`, { token });
    assert.equal(msgs.body.messages.length, 1);
  } finally {
    env.close();
  }
});

test('realtime tokens: signed correctly and scoped to allowed channels', async () => {
  const env = await startApp();
  try {
    const amina = await env.login('amina@example.com', 'amina-pass-1');
    const chidi = await env.login('chidi@example.com', 'chidi-pass-1');
    const { id, token } = await openChat(env);
    const secret = 'test-hmac-secret-0123456789';

    const conn = await env.call('GET', '/api/realtime/connection-token', { token: amina });
    const connClaims = jwt.verify(conn.body.token, secret, { algorithms: ['HS256'] });
    assert.equal(connClaims.sub, 'agent_a1');
    assert.ok(connClaims.exp > Date.now() / 1000);

    const inboxSub = await env.call('POST', '/api/realtime/subscription-token', { token: amina, body: { channel: 'inbox_demo' } });
    const claims = jwt.verify(inboxSub.body.token, secret, { algorithms: ['HS256'] });
    assert.equal(claims.channel, 'inbox_demo');

    assert.equal((await env.call('POST', '/api/realtime/subscription-token', { token: amina, body: { channel: `conv_${id}` } })).status, 200);
    assert.equal((await env.call('POST', '/api/realtime/subscription-token', { token, body: { channel: `conv_${id}` } })).status, 200);

    // Not allowed
    assert.equal((await env.call('POST', '/api/realtime/subscription-token', { token, body: { channel: 'inbox_demo' } })).status, 403);
    assert.equal((await env.call('POST', '/api/realtime/subscription-token', { token: chidi, body: { channel: 'inbox_demo' } })).status, 403);
    assert.equal((await env.call('POST', '/api/realtime/subscription-token', { token: chidi, body: { channel: `conv_${id}` } })).status, 403);
    assert.equal((await env.call('POST', '/api/realtime/subscription-token', { token: amina, body: { channel: 'inbox_other' } })).status, 403);
  } finally {
    env.close();
  }
});

test('AI draft: calls the model with the chat, strips thinking, needs a claim', async () => {
  const ai = await startMockAi('<think>plan</think>Habari Wanjiru, tunaangalia order yako sasa.');
  const env = await startApp({ AI_BASE_URL: ai.url, AI_MODEL: 'test-model', AI_API_KEY: 'k-test-123456789012' });
  try {
    const amina = await env.login('amina@example.com', 'amina-pass-1');
    const { id } = await openChat(env, 'Order yangu iko wapi?');
    assert.equal((await env.call('POST', `/api/conversations/${id}/ai-draft`, { token: amina })).status, 409);

    await env.call('POST', `/api/conversations/${id}/claim`, { token: amina });
    const out = await env.call('POST', `/api/conversations/${id}/ai-draft`, { token: amina });
    assert.equal(out.status, 200);
    assert.equal(out.body.provider, 'model');
    assert.equal(out.body.draft, 'Habari Wanjiru, tunaangalia order yako sasa.');

    const sent = ai.calls[0];
    assert.equal(sent.url, '/v1/chat/completions');
    assert.equal(sent.auth, 'Bearer k-test-123456789012');
    assert.equal(sent.body.model, 'test-model');
    assert.equal(sent.body.messages[0].role, 'system');
    assert.equal(sent.body.messages.at(-1).content, 'Order yangu iko wapi?');
    assert.ok(!sent.body.messages.some((m) => m.content === 'agent_joined'), 'system notes are not sent to the model');
  } finally {
    env.close();
    ai.close();
  }
});

test('AI draft falls back to a template when no model is set or the model is down', async () => {
  const off = await startApp();
  const down = await startApp({ AI_BASE_URL: 'http://127.0.0.1:9/v1', AI_MODEL: 'x' });
  try {
    for (const env of [off, down]) {
      const amina = await env.login('amina@example.com', 'amina-pass-1');
      const { id } = await openChat(env);
      await env.call('POST', `/api/conversations/${id}/claim`, { token: amina });
      const out = await env.call('POST', `/api/conversations/${id}/ai-draft`, { token: amina });
      assert.equal(out.status, 200);
      assert.equal(out.body.provider, 'template');
      assert.match(out.body.draft, /Asante/); // the chat was opened with lang "sw"
    }
  } finally {
    off.close();
    down.close();
  }
});

test('bad JSON gets a clean 400, unknown API routes a 404', async () => {
  const env = await startApp();
  try {
    const res = await fetch(`${env.base}/api/auth/login`, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: '{not json',
    });
    assert.equal(res.status, 400);
    assert.equal((await res.json()).error, 'bad_json');
    assert.equal((await env.call('GET', '/api/nope')).status, 404);
  } finally {
    env.close();
  }
});
