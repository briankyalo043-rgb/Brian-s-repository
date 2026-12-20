# Free AI for the draft button

The desk talks to any **OpenAI-style chat endpoint**: you set `AI_BASE_URL`, `AI_MODEL` and, if needed, `AI_API_KEY`. The server adds `/chat/completions` to the base URL.

Everything below comes from 2026 comparisons I read on 2026-12-20 (OpenRouter's own, Dataiku, KDnuggets, Apidog, and a few developer write-ups). **Free limits change often and some of these sources disagree.** Check each provider's dashboard before you rely on a number.

| Provider | What was reported as free | `AI_BASE_URL` |
|---|---|---|
| Groq | About 30 requests a minute and about 1,000 a day, around 200K tokens a day on `openai/gpt-oss-120b`. No card. | `https://api.groq.com/openai/v1` |
| Google Gemini (AI Studio) | Free use of selected Flash models, no card. Limits were cut during 2026, so read your AI Studio usage page. | Google publishes an OpenAI-compatible endpoint. Find the exact address in the Gemini API docs. |
| OpenRouter `:free` models | 20 requests a minute and 50 a day per free model, 1,000 a day after a small credit top-up. | `https://openrouter.ai/api/v1` |
| Cloudflare Workers AI | 10,000 "neurons" a day on the free plan, resetting at 00:00 UTC. | `https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1` |
| Mistral | A free mode with limits shown in your account panel. Some models may ask for a card. | See Mistral's docs. |
| Ollama on your own server | Free apart from the hardware. You choose the model and the data stays with you. | `http://localhost:11434/v1` |
| FreeLLMAPI | One OpenAI-style gateway in front of many free providers. See `ai-studio-stack/` in this repository. | `http://localhost:3001/v1`. Check the exact path in its README. |

Example for Groq, in `.env`:

```
AI_BASE_URL=https://api.groq.com/openai/v1
AI_MODEL=openai/gpt-oss-120b
AI_API_KEY=<your key>
```

## Choosing

- **Start with one hosted free tier** to see if drafts help your agents at all. Groq is quick. OpenRouter lets you swap models without changing code.
- **Plan for the day the free limit runs out.** The desk already handles it: if the model fails or is rate limited, the button inserts a short template reply instead of an error. Agents keep working.
- **For real volume, go paid or self-host.** Free tiers are meant for prototyping. Some sources say outright they are not for production traffic.

## Privacy, before you send real customer messages

Customer chats are personal data. Two things to settle first:

1. **What each provider does with prompts.** Some free tiers may keep or learn from what you send. Read the data policy. Dataiku's comparison lists this as a criterion, so it is worth checking per provider.
2. **Your country's data protection rules.** Kenya, Nigeria and South Africa each have a data protection law, and sending data to a provider abroad can count as a transfer. Ask a local lawyer or your data protection regulator before you go live. Self-hosting a model on an African server avoids the question.

## Language quality

Swahili, Hausa, Yoruba, Amharic and other African languages are weaker than English and French in most general models. Test a handful of real chats in your customers' languages before trusting drafts. The built-in system prompt tells the model to answer in the language the customer last wrote in, and agents always edit before sending.

## What the app does to keep AI honest

- The model never sends anything. It fills the composer and a human presses send.
- Only replies that started from a real model draft are labelled "AI-assisted". A template fallback is not labelled, because no AI wrote it.
- The customer page says up front that some replies are drafted with AI and checked by a person.
- The prompt forbids inventing prices, policies, delivery times or order status.
