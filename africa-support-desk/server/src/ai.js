const FALLBACK = {
  en: 'Thanks for reaching out. Could you share a little more detail so we can help you quickly?',
  sw: 'Asante kwa kuwasiliana nasi. Unaweza kutupa maelezo zaidi ili tukusaidie haraka?',
  fr: 'Merci de nous avoir contactés. Pouvez-vous nous donner un peu plus de détails pour que nous puissions vous aider rapidement ?',
};

const stripThinking = (s) => s.replace(/<think>[\s\S]*?<\/think>/gi, '').trim();

/**
 * Drafts a reply for a human agent. Works with any OpenAI-style chat endpoint:
 * Groq, OpenRouter, Gemini's OpenAI endpoint, Cloudflare Workers AI, Ollama on your own
 * box, or the FreeLLMAPI gateway. The agent always edits and sends. Nothing is auto-sent.
 */
export function makeAi(cfg, fetchImpl = fetch) {
  const enabled = Boolean(cfg.ai.baseUrl && cfg.ai.model);

  async function draft({ businessName, lang, messages }) {
    const fallback = { draft: FALLBACK[lang] ?? FALLBACK.en, provider: 'template' };
    if (!enabled) return fallback;

    const chat = messages
      .filter((m) => m.sender !== 'system')
      .map((m) => ({ role: m.sender === 'customer' ? 'user' : 'assistant', content: m.body }));
    if (chat.at(-1)?.role !== 'user') return fallback;

    const system =
      `You draft replies for a human support agent at ${businessName}. ` +
      'The agent reviews and edits your draft before sending. ' +
      'Reply in the language the customer last wrote in. Keep it to 3 short sentences, polite and specific. ' +
      'Never invent prices, policies, delivery times or order status. If you lack a fact, ask one clear question. ' +
      'Write as the support team. No markdown, no greeting longer than a few words.';

    try {
      const res = await fetchImpl(`${cfg.ai.baseUrl.replace(/\/$/, '')}/chat/completions`, {
        method: 'POST',
        headers: {
          'content-type': 'application/json',
          ...(cfg.ai.apiKey ? { authorization: `Bearer ${cfg.ai.apiKey}` } : {}),
        },
        body: JSON.stringify({
          model: cfg.ai.model,
          temperature: 0.4,
          max_tokens: 300,
          messages: [{ role: 'system', content: system }, ...chat],
        }),
        signal: AbortSignal.timeout(cfg.ai.timeoutMs),
      });
      if (!res.ok) throw new Error(`AI provider answered ${res.status}`);
      const data = await res.json();
      const text = stripThinking(String(data?.choices?.[0]?.message?.content ?? ''));
      if (!text) throw new Error('AI provider returned no text');
      return { draft: text.slice(0, 800), provider: 'model' };
    } catch (err) {
      console.warn('[ai] draft failed:', err.message);
      return { ...fallback, error: 'ai_unavailable' };
    }
  }

  return { draft, enabled };
}
