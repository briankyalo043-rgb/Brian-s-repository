---
name: voicestudio-freellmapi
description: Use VoiceStudio for local narration and voice cloning, and a FreeLLMAPI gateway for free images and short video clips, inside OpenMontage productions.
---

# VoiceStudio and FreeLLMAPI in OpenMontage

Three tools come from this plugin. Check `make preflight` (or the registry status) before you plan around them, because each one reports itself unavailable when its service is not running.

| Need | Tool | Service | Cost |
|---|---|---|---|
| Narration, saved or designed voice | `voicestudio_tts` | VoiceStudio on `:3900` | Free, local |
| Narration in the user's own voice | `voicestudio_tts` with `clone_from_audio` | VoiceStudio | Free, local |
| Scene stills with no paid image key | `freellmapi_image` | FreeLLMAPI on `:3001` | Free tiers |
| Edit an existing still | `freellmapi_image` with `image_path` or `image_url` | FreeLLMAPI | Free tiers |
| Short b-roll clip | `freellmapi_video` | FreeLLMAPI | Free tiers |

## Narration with voicestudio_tts

- Use it when the user wants a specific voice, wants the script to stay on their machine, or has no TTS key.
- Pass `voice` as a profile id or name. Use `default` for the engine's own voice.
- Cloning needs a clean 5 to 15 second recording. Set `clone_from_audio` and `clone_name`. A profile with the same name is reused, so repeat calls do not pile up duplicates. Only clone voices the user has the right to use.
- Scripts longer than 4,096 characters are split on paragraph and sentence breaks and joined into one file. Prefer one call per scene anyway, so timing stays easy to adjust.
- Default output is WAV. Ask for `mp3` only when VoiceStudio's host has ffmpeg.
- Use `language` for non-English scripts and `instructions` for delivery, for example "calm, warm documentary narrator".
- `seed` makes a take repeatable. Keep it in the decision log if a scene must be regenerated identically.
- If the tool reports VoiceStudio unreachable, fall back to `piper_tts`. Say so in the decision log.

## Images and clips with the FreeLLMAPI tools

- Free providers differ a lot in quality, size handling and speed. Treat the output as a draft unless it looks right, and tell the user when a paid provider would do better.
- There is no seed or negative prompt on the image tool. Put exclusions in the prompt text.
- Editing only works on a few providers. When none can edit, the tool returns an error. Do not pretend an edit happened.
- `freellmapi_video` waits up to about five minutes. Start it for one shot at a time, and do not launch many in parallel against a free tier.
- Image to video needs an `https://` start frame URL. Local files are not accepted by the gateway.
- The `routed_provider` and `routed_model` fields in the result say which free provider answered. Record them in the decision log.

## Honest limits

- Free tiers rate limit and change without notice. A tool that worked yesterday can return 503 today.
- Nothing here spends money, but nothing here promises studio quality either.
