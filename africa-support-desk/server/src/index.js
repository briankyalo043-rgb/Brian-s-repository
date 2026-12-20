import { loadConfig } from './config.js';
import { openStore } from './store.js';
import { makeAuth } from './auth.js';
import { makeRealtime } from './realtime.js';
import { makeAi } from './ai.js';
import { createApp } from './app.js';

const cfg = loadConfig();
for (const w of cfg.warnings) console.warn(`[config] ${w}`);

const store = openStore(cfg.databaseFile);
const app = createApp({
  cfg,
  store,
  auth: makeAuth(cfg),
  realtime: makeRealtime(cfg),
  ai: makeAi(cfg),
});

const server = app.listen(cfg.port, () => {
  console.log(`[server] listening on :${cfg.port}`);
  console.log(`[server] realtime API: ${cfg.centrifugo.apiUrl}`);
  console.log(`[server] AI drafts: ${cfg.ai.baseUrl && cfg.ai.model ? cfg.ai.model : 'off (template reply)'}`);
});

for (const signal of ['SIGINT', 'SIGTERM']) {
  process.on(signal, () => {
    server.close(() => {
      store.close();
      process.exit(0);
    });
  });
}
