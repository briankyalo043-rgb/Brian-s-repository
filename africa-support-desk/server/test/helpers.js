import http from 'node:http';
import { loadConfig } from '../src/config.js';
import { openStore } from '../src/store.js';
import { makeAuth } from '../src/auth.js';
import { makeRealtime } from '../src/realtime.js';
import { makeAi } from '../src/ai.js';
import { createApp } from '../src/app.js';

const listen = (server) =>
  new Promise((resolve) => server.listen(0, '127.0.0.1', () => resolve(server.address().port)));

/** Stands in for Centrifugo's HTTP API and records what we publish. */
export async function startMockCentrifugo() {
  const calls = [];
  const server = http.createServer((req, res) => {
    let raw = '';
    req.on('data', (c) => (raw += c));
    req.on('end', () => {
      calls.push({ url: req.url, auth: req.headers.authorization, body: JSON.parse(raw || '{}') });
      res.setHeader('content-type', 'application/json');
      res.end('{"result":{}}');
    });
  });
  const port = await listen(server);
  return { calls, url: `http://127.0.0.1:${port}/api`, close: () => server.close() };
}

/** Stands in for any OpenAI-style chat endpoint. */
export async function startMockAi(reply) {
  const calls = [];
  const server = http.createServer((req, res) => {
    let raw = '';
    req.on('data', (c) => (raw += c));
    req.on('end', () => {
      calls.push({ url: req.url, auth: req.headers.authorization, body: JSON.parse(raw || '{}') });
      res.setHeader('content-type', 'application/json');
      res.end(JSON.stringify({ choices: [{ message: { content: reply } }] }));
    });
  });
  const port = await listen(server);
  return { calls, url: `http://127.0.0.1:${port}/v1`, close: () => server.close() };
}

export const AGENTS = [
  { id: 'a1', name: 'Amina', email: 'amina@example.com', password: 'amina-pass-1', businessId: 'demo' },
  { id: 'a2', name: 'Baraka', email: 'baraka@example.com', password: 'baraka-pass-1', businessId: 'demo' },
  { id: 'a3', name: 'Chidi', email: 'chidi@example.com', password: 'chidi-pass-1', businessId: 'other' },
];

export async function startApp(extraEnv = {}) {
  const centrifugo = await startMockCentrifugo();
  const cfg = loadConfig({
    NODE_ENV: 'test',
    APP_JWT_SECRET: 'test-app-secret-0123456789',
    CENTRIFUGO_HMAC_SECRET: 'test-hmac-secret-0123456789',
    CENTRIFUGO_API_KEY: 'test-api-key-0123456789',
    CENTRIFUGO_API_URL: centrifugo.url,
    BUSINESSES_JSON: JSON.stringify([
      { id: 'demo', name: 'Demo Shop' },
      { id: 'other', name: 'Other Shop' },
    ]),
    AGENTS_JSON: JSON.stringify(AGENTS),
    WEB_DIST: '/nonexistent',
    ...extraEnv,
  });
  const store = openStore(':memory:');
  const app = createApp({ cfg, store, auth: makeAuth(cfg), realtime: makeRealtime(cfg), ai: makeAi(cfg) });
  const server = http.createServer(app);
  const port = await listen(server);
  const base = `http://127.0.0.1:${port}`;

  async function call(method, path, { token, body } = {}) {
    const res = await fetch(base + path, {
      method,
      headers: {
        ...(body ? { 'content-type': 'application/json' } : {}),
        ...(token ? { authorization: `Bearer ${token}` } : {}),
      },
      body: body ? JSON.stringify(body) : undefined,
    });
    return { status: res.status, body: await res.json().catch(() => null) };
  }

  async function login(email, password) {
    const r = await call('POST', '/api/auth/login', { body: { email, password } });
    return r.body?.token;
  }

  return {
    cfg,
    base,
    centrifugo,
    call,
    login,
    close: () => {
      server.close();
      centrifugo.close();
      store.close();
    },
  };
}
