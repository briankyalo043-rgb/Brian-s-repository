import crypto from 'node:crypto';
import jwt from 'jsonwebtoken';

const digest = (s) => crypto.createHash('sha256').update(String(s)).digest();
const safeEqual = (a, b) => crypto.timingSafeEqual(digest(a), digest(b));

/**
 * Two kinds of signed tokens live here:
 *  - app tokens (APP_JWT_SECRET): who is calling our REST API
 *  - Centrifugo tokens (CENTRIFUGO_HMAC_SECRET): who may connect and which channel they may join
 */
export function makeAuth(cfg) {
  const appSign = (claims, expiresIn) =>
    jwt.sign(claims, cfg.appJwtSecret, { algorithm: 'HS256', expiresIn });

  const read = (token) => {
    try {
      return jwt.verify(token, cfg.appJwtSecret, { algorithms: ['HS256'] });
    } catch {
      return null;
    }
  };

  const cfSign = (claims, expiresIn) =>
    jwt.sign(claims, cfg.centrifugo.hmacSecret, { algorithm: 'HS256', expiresIn });

  const realtimeUser = (p) => `${p.typ}_${p.sub}`;

  const fromRequest = (req) => {
    const h = req.headers.authorization;
    return h?.startsWith('Bearer ') ? read(h.slice(7)) : null;
  };

  const requireAny = (req, res, next) => {
    const p = fromRequest(req);
    if (!p) return res.status(401).json({ error: 'unauthorized' });
    req.principal = p;
    next();
  };

  const requireAgent = (req, res, next) =>
    requireAny(req, res, () => {
      if (req.principal.typ !== 'agent') return res.status(403).json({ error: 'forbidden' });
      next();
    });

  return {
    read,
    requireAny,
    requireAgent,

    /** Returns the agent for a correct email and password, otherwise null. */
    login(email, password) {
      const wanted = String(email ?? '').toLowerCase();
      const agent = cfg.agents.find((a) => safeEqual(a.email.toLowerCase(), wanted));
      // Compare against something even when the email is unknown so timing stays similar.
      const passwordOk = safeEqual(agent ? agent.password : crypto.randomBytes(8).toString('hex'), password ?? '');
      return agent && passwordOk ? agent : null;
    },

    issueAgentToken: (agent) =>
      appSign({ typ: 'agent', sub: agent.id, bid: agent.businessId, name: agent.name }, '12h'),

    issueCustomerToken: ({ customerId, conversationId, businessId }) =>
      appSign({ typ: 'customer', sub: customerId, cid: conversationId, bid: businessId }, '30d'),

    connectionToken: (p) => cfSign({ sub: realtimeUser(p) }, 600),
    subscriptionToken: (p, channel) => cfSign({ sub: realtimeUser(p), channel }, 600),
  };
}
