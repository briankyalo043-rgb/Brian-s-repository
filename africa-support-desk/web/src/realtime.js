import { api } from './api.js';

/**
 * Thin wrapper around centrifuge-js.
 * Tokens come from our own API, so the server decides who may join which channel.
 * The library is loaded on demand so the first screen paints sooner.
 */
export function createLive(url) {
  let client = null;
  const subs = new Map();

  async function start(onState) {
    const { Centrifuge } = await import('centrifuge');
    client = new Centrifuge(url, {
      getToken: async () => (await api('/realtime/connection-token')).token,
    });
    client.on('connecting', () => onState('connecting'));
    client.on('connected', () => onState('connected'));
    client.on('disconnected', () => onState('disconnected'));
    client.connect();
  }

  function subscribe(channel, { onData, onSubscribed }) {
    if (!client || subs.has(channel)) return;
    const sub = client.newSubscription(channel, {
      getToken: async (ctx) =>
        (await api('/realtime/subscription-token', { method: 'POST', body: { channel: ctx.channel } })).token,
    });
    sub.on('publication', (ctx) => onData(ctx.data));
    sub.on('subscribed', () => onSubscribed?.());
    sub.subscribe();
    subs.set(channel, sub);
  }

  function unsubscribe(channel) {
    const sub = subs.get(channel);
    if (!sub) return;
    sub.unsubscribe();
    client?.removeSubscription(sub);
    subs.delete(channel);
  }

  function stop() {
    for (const channel of [...subs.keys()]) unsubscribe(channel);
    client?.disconnect();
    client = null;
  }

  return { start, subscribe, unsubscribe, stop };
}
