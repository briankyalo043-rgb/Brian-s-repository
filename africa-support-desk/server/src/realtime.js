/**
 * Publishes events to Centrifugo through its HTTP API.
 * Clients never publish. They send messages to our REST API, we store them,
 * then we publish. That keeps every message checked and saved first.
 */
export const convChannel = (conversationId) => `conv_${conversationId}`;
export const inboxChannel = (businessId) => `inbox_${businessId}`;

export function makeRealtime(cfg, fetchImpl = fetch) {
  async function publish(channel, data) {
    try {
      const res = await fetchImpl(`${cfg.centrifugo.apiUrl}/publish`, {
        method: 'POST',
        headers: {
          'content-type': 'application/json',
          authorization: `apikey ${cfg.centrifugo.apiKey}`,
        },
        body: JSON.stringify({ channel, data }),
        signal: AbortSignal.timeout(3000),
      });
      const body = await res.json().catch(() => ({}));
      if (!res.ok || body?.error) {
        console.warn(`[realtime] publish to ${channel} refused:`, body?.error?.message ?? res.status);
        return false;
      }
      return true;
    } catch (err) {
      // The message is already saved. Clients fall back to polling if realtime is down.
      console.warn(`[realtime] publish to ${channel} failed:`, err.message);
      return false;
    }
  }

  return { publish };
}
