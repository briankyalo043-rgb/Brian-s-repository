import express from 'express';
import fs from 'node:fs';
import path from 'node:path';
import { LANGS } from './config.js';
import { convChannel, inboxChannel } from './realtime.js';
import { rateLimit } from './ratelimit.js';

const clean = (value, max) =>
  typeof value === 'string' ? value.replace(/\u0000/g, '').trim().slice(0, max) : '';

/** Customers never see internal ids. */
const view = (conv, role) => {
  const { customerId, ...rest } = conv;
  if (role === 'customer') delete rest.agentId;
  return rest;
};

function securityHeaders(cfg) {
  const embed = cfg.embedOrigins.length ? cfg.embedOrigins.join(' ') : "'self'";
  return (req, res, next) => {
    res.set('X-Content-Type-Options', 'nosniff');
    res.set('Referrer-Policy', 'strict-origin-when-cross-origin');
    // Only the customer chat page may be framed, and only by the sites you list.
    res.set('Content-Security-Policy', `frame-ancestors ${req.path.startsWith('/chat/') ? embed : "'none'"}`);
    next();
  };
}

export function createApp({ cfg, store, auth, realtime, ai }) {
  const app = express();
  app.disable('x-powered-by');
  app.set('trust proxy', cfg.trustProxy);
  app.use(express.json({ limit: '16kb' }));
  app.use(securityHeaders(cfg));

  const loginLimit = rateLimit({ windowMs: 60_000, max: 10 });
  const sessionLimit = rateLimit({ windowMs: 60_000, max: 20 });
  const whoKey = (req) => req.principal?.sub ?? req.ip;
  const sendLimit = rateLimit({ windowMs: 10_000, max: 15, key: whoKey });
  const aiLimit = rateLimit({ windowMs: 60_000, max: 20, key: whoKey });

  /** Loads :id and makes sure the caller is allowed to see it. Others get a plain 404. */
  const withConversation = (req, res, next) => {
    const conv = store.getConversation(req.params.id);
    const p = req.principal;
    const allowed = conv && (p.typ === 'agent' ? conv.businessId === p.bid : conv.id === p.cid);
    if (!allowed) return res.status(404).json({ error: 'not_found' });
    req.conv = conv;
    next();
  };

  const ownsClaim = (conv, p) => conv.status === 'claimed' && conv.agentId === p.sub;

  /** Tell the inbox (agents) about a conversation change. */
  const announceConversation = (conv) =>
    realtime.publish(inboxChannel(conv.businessId), { type: 'conversation', conversation: view(conv, 'agent') });

  async function systemNote(conv, code, name) {
    const message = store.addMessage({ conversationId: conv.id, sender: 'system', senderName: name, body: code });
    await realtime.publish(convChannel(conv.id), { type: 'message', message });
    return message;
  }

  // ---------------------------------------------------------------- public

  app.get('/health', (req, res) => res.json({ ok: true }));

  app.get('/api/config', (req, res) =>
    res.json({
      centrifugoUrl: cfg.centrifugo.publicUrl,
      aiEnabled: ai.enabled,
      businesses: cfg.businesses.map(({ id, name }) => ({ id, name })),
    }),
  );

  app.post('/api/auth/login', loginLimit, (req, res) => {
    const agent = auth.login(req.body?.email, req.body?.password);
    if (!agent) return res.status(401).json({ error: 'invalid_credentials' });
    res.json({
      token: auth.issueAgentToken(agent),
      agent: { id: agent.id, name: agent.name, email: agent.email, businessId: agent.businessId },
    });
  });

  // ---------------------------------------------------------------- customer widget

  app.post('/api/widget/session', sessionLimit, (req, res) => {
    const { businessId, name, lang, token } = req.body ?? {};
    const business = cfg.businesses.find((b) => b.id === businessId);
    if (!business) return res.status(404).json({ error: 'unknown_business' });

    // Returning visitor: pick the same conversation back up.
    const claims = typeof token === 'string' ? auth.read(token) : null;
    if (claims?.typ === 'customer' && claims.bid === business.id) {
      const existing = store.getConversation(claims.cid);
      if (existing && existing.businessId === business.id) {
        return res.json({
          token,
          business,
          conversation: view(existing, 'customer'),
          messages: store.listMessages(existing.id),
        });
      }
    }

    const conv = store.createConversation({
      businessId: business.id,
      customerName: clean(name, 60) || 'Guest',
      lang: LANGS.includes(lang) ? lang : 'en',
    });
    res.status(201).json({
      token: auth.issueCustomerToken({ customerId: conv.customerId, conversationId: conv.id, businessId: business.id }),
      business,
      conversation: view(conv, 'customer'),
      messages: [],
    });
  });

  // ---------------------------------------------------------------- realtime tokens

  app.get('/api/realtime/connection-token', auth.requireAny, (req, res) =>
    res.json({ token: auth.connectionToken(req.principal) }),
  );

  app.post('/api/realtime/subscription-token', auth.requireAny, (req, res) => {
    const channel = String(req.body?.channel ?? '');
    const p = req.principal;
    let allowed = false;
    if (p.typ === 'agent' && channel === inboxChannel(p.bid)) {
      allowed = true;
    } else if (channel.startsWith('conv_')) {
      const conv = store.getConversation(channel.slice(5));
      allowed = Boolean(conv) && (p.typ === 'agent' ? conv.businessId === p.bid : conv.id === p.cid);
    }
    if (!allowed) return res.status(403).json({ error: 'forbidden_channel' });
    res.json({ token: auth.subscriptionToken(p, channel) });
  });

  // ---------------------------------------------------------------- conversations

  app.get('/api/conversations', auth.requireAgent, (req, res) =>
    res.json({ conversations: store.listConversations(req.principal.bid).map((c) => view(c, 'agent')) }),
  );

  app.get('/api/conversations/:id', auth.requireAny, withConversation, (req, res) =>
    res.json({ conversation: view(req.conv, req.principal.typ) }),
  );

  app.get('/api/conversations/:id/messages', auth.requireAny, withConversation, (req, res) =>
    res.json({ messages: store.listMessages(req.conv.id, 200) }),
  );

  app.post('/api/conversations/:id/claim', auth.requireAgent, withConversation, async (req, res) => {
    const p = req.principal;
    if (!store.claim(req.conv.id, { id: p.sub, name: p.name })) {
      return res.status(409).json({ error: 'already_claimed' });
    }
    await systemNote(req.conv, 'agent_joined', p.name);
    const conv = store.getConversation(req.conv.id);
    await announceConversation(conv);
    res.json({ conversation: view(conv, 'agent') });
  });

  app.post('/api/conversations/:id/release', auth.requireAgent, withConversation, async (req, res) => {
    const p = req.principal;
    if (!store.release(req.conv.id, p.sub)) return res.status(409).json({ error: 'not_your_chat' });
    await systemNote(req.conv, 'agent_left', p.name);
    const conv = store.getConversation(req.conv.id);
    await announceConversation(conv);
    res.json({ conversation: view(conv, 'agent') });
  });

  app.post('/api/conversations/:id/resolve', auth.requireAgent, withConversation, async (req, res) => {
    const p = req.principal;
    if (!store.resolve(req.conv.id, p.sub)) return res.status(409).json({ error: 'not_your_chat' });
    await systemNote(req.conv, 'chat_resolved', p.name);
    const conv = store.getConversation(req.conv.id);
    await announceConversation(conv);
    res.json({ conversation: view(conv, 'agent') });
  });

  app.post('/api/conversations/:id/messages', auth.requireAny, withConversation, sendLimit, async (req, res) => {
    const p = req.principal;
    const body = clean(req.body?.text, 2000);
    if (!body) return res.status(400).json({ error: 'empty_message' });

    let sender;
    let senderName;
    let aiAssisted = false;
    if (p.typ === 'agent') {
      if (!ownsClaim(req.conv, p)) return res.status(409).json({ error: 'claim_first' });
      sender = 'agent';
      senderName = p.name;
      aiAssisted = req.body?.aiAssisted === true;
    } else {
      sender = 'customer';
      senderName = req.conv.customerName;
      if (req.conv.status === 'resolved') store.reopen(req.conv.id);
    }

    const message = store.addMessage({ conversationId: req.conv.id, sender, senderName, body, aiAssisted });
    const conv = store.getConversation(req.conv.id);
    await realtime.publish(convChannel(conv.id), { type: 'message', message });
    await announceConversation(conv);
    res.status(201).json({ message, conversation: view(conv, p.typ) });
  });

  app.post('/api/conversations/:id/ai-draft', auth.requireAgent, withConversation, aiLimit, async (req, res) => {
    const p = req.principal;
    if (!ownsClaim(req.conv, p)) return res.status(409).json({ error: 'claim_first' });
    const business = cfg.businesses.find((b) => b.id === req.conv.businessId);
    res.json(
      await ai.draft({
        businessName: business?.name ?? 'our business',
        lang: req.conv.lang,
        messages: store.listMessages(req.conv.id, 12),
      }),
    );
  });

  app.use('/api', (req, res) => res.status(404).json({ error: 'not_found' }));

  // ---------------------------------------------------------------- built web app

  const indexFile = path.join(cfg.webDist, 'index.html');
  if (fs.existsSync(indexFile)) {
    app.use(
      express.static(cfg.webDist, {
        index: false,
        setHeaders(res, file) {
          res.setHeader(
            'Cache-Control',
            file.endsWith('.html') ? 'no-cache' : 'public, max-age=31536000, immutable',
          );
        },
      }),
    );
    app.get(/^\/(?!api\/).*/, (req, res) => res.sendFile(indexFile));
  }

  // eslint-disable-next-line no-unused-vars
  app.use((err, req, res, next) => {
    if (err.type === 'entity.parse.failed') return res.status(400).json({ error: 'bad_json' });
    if (err.type === 'entity.too.large') return res.status(413).json({ error: 'too_large' });
    console.error('[server]', err);
    res.status(500).json({ error: 'server_error' });
  });

  return app;
}
