import crypto from 'node:crypto';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));

export const ID_RE = /^[a-z0-9_-]{1,40}$/;
export const LANGS = ['en', 'sw', 'fr'];

function parseJson(name, raw, fallback) {
  if (!raw) return fallback;
  try {
    return JSON.parse(raw);
  } catch {
    throw new Error(`${name} is not valid JSON`);
  }
}

const list = (raw) => (raw ? raw.split(/[\s,]+/).filter(Boolean) : []);

/**
 * Reads settings from environment variables.
 * In production every secret must be set. Outside production, safe-ish
 * defaults are used and a warning is collected so you can see them in the log.
 */
export function loadConfig(source = process.env) {
  const prod = source.NODE_ENV === 'production';
  const warnings = [];

  const secret = (key, devDefault) => {
    const value = source[key];
    if (value) {
      if (value.length < 16) throw new Error(`${key} must be at least 16 characters`);
      return value;
    }
    if (prod) throw new Error(`${key} is required in production`);
    warnings.push(`${key} is not set. Using a development value. Do not use this in production.`);
    return devDefault ?? crypto.randomBytes(32).toString('hex');
  };

  const businesses = parseJson('BUSINESSES_JSON', source.BUSINESSES_JSON, [
    { id: 'demo', name: 'Demo Shop' },
  ]);
  for (const b of businesses) {
    if (!ID_RE.test(b.id ?? '') || !b.name) {
      throw new Error('Each business needs an id (a-z, 0-9, _ or -) and a name');
    }
  }

  let agents = parseJson('AGENTS_JSON', source.AGENTS_JSON, null);
  if (!agents) {
    if (prod) throw new Error('AGENTS_JSON is required in production');
    warnings.push('AGENTS_JSON is not set. Demo login agent@example.com / change-me-now is enabled.');
    agents = [
      { id: 'a1', name: 'Amina', email: 'agent@example.com', password: 'change-me-now', businessId: 'demo' },
    ];
  }
  for (const a of agents) {
    if (!a.id || !a.name || !a.email || !a.password) {
      throw new Error('Each agent needs id, name, email, password and businessId');
    }
    if (prod && a.password.length < 10) throw new Error(`Password for ${a.email} is too short for production`);
    if (!businesses.some((b) => b.id === a.businessId)) {
      throw new Error(`Agent ${a.email} points to unknown business "${a.businessId}"`);
    }
  }

  return {
    prod,
    port: Number(source.PORT ?? 3000),
    trustProxy: Number(source.TRUST_PROXY ?? 0),
    appJwtSecret: secret('APP_JWT_SECRET'),
    centrifugo: {
      hmacSecret: secret('CENTRIFUGO_HMAC_SECRET', 'dev-hmac-secret-change-me-please'),
      apiKey: secret('CENTRIFUGO_API_KEY', 'dev-api-key-change-me-please'),
      apiUrl: (source.CENTRIFUGO_API_URL ?? 'http://localhost:8000/api').replace(/\/$/, ''),
      publicUrl: source.CENTRIFUGO_PUBLIC_URL ?? 'ws://localhost:8000/connection/websocket',
    },
    databaseFile: source.DATABASE_FILE ?? path.resolve(process.cwd(), 'data/desk.db'),
    businesses,
    agents,
    embedOrigins: list(source.EMBED_ORIGINS),
    ai: {
      baseUrl: source.AI_BASE_URL ?? '',
      apiKey: source.AI_API_KEY ?? '',
      model: source.AI_MODEL ?? '',
      timeoutMs: Number(source.AI_TIMEOUT_MS ?? 15000),
    },
    webDist: source.WEB_DIST ?? path.resolve(here, '../../web/dist'),
    warnings,
  };
}
