# ai-studio-stack

Three open source projects, wired together so they work as one small studio:

- **[FreeLLMAPI](https://github.com/tashfeenahmed/freellmapi)** (MIT). One OpenAI-style endpoint in front of dozens of free-tier providers. Chat, images, video and speech.
- **[VoiceStudio](https://github.com/debpalash/VoiceStudio)** (AGPL-3.0). A local speech server. Narration, voice cloning, voice design, dubbing, transcription. Runs on your own hardware.
- **[OpenMontage](https://github.com/calesthio/OpenMontage)** (AGPL-3.0). An agent-driven video production system. Your coding assistant plans and builds the video using its tools.

On their own, OpenMontage had no VoiceStudio hookup and no FreeLLMAPI hookup. This repo adds the missing pieces.

## What connects to what

```
                       +------------------------+
   you / your agent -> |      OpenMontage       |  plans, scripts, edits, renders
                       +-----------+------------+
                                   |
            +----------------------+-----------------------+
            |                                              |
   voicestudio_tts (new tool)                freellmapi_image / freellmapi_video (new tools)
            |                                              |
   +--------v---------+                          +---------v----------+
   |   VoiceStudio    |                          |    FreeLLMAPI      |
   |  :3900  local    |                          |  :3001  gateway    |
   +------------------+                          +--------------------+
   narration, cloning                            free stills, free clips,
                                                 and the model your agent can run on
```

| Piece | What you get |
|---|---|
| `voicestudio_tts` | Narration from VoiceStudio. Saved, designed or cloned voices. Long scripts are split and joined. No per character cost. |
| `freellmapi_image` | Free scene stills, plus image edits where a free provider supports them. OpenMontage's Remotion path turns stills into animated video, so this works with no paid image key. |
| `freellmapi_video` | Free short clips from the gateway's video providers. |
| Skill | `voicestudio-freellmapi` teaches the agent when to pick each tool and what the limits are. |
| `stack-check.py` | One command that tells you which of the three services is up. |
| MCP example | Lets your coding agent call VoiceStudio directly (clone a voice, design a voice, start a dub). |

The tools are drop-in files. OpenMontage finds them on its own, so nothing in its code is edited.

## Setup

1. **Start FreeLLMAPI.** Follow its README (Docker one-liner or the desktop app). Open the dashboard on port 3001, add one or more provider keys, and copy the unified key from the Keys page.
2. **Start VoiceStudio.** Install the app or run it with Docker. The backend listens on port 3900. Open the app once and install a speech model.
3. **Install the plugin into OpenMontage.**

   ```bash
   git clone https://github.com/calesthio/OpenMontage.git
   cd OpenMontage && make setup && cd ..
   scripts/install-openmontage-plugin.sh ./OpenMontage
   ```

   That copies four tool files and one skill, and adds a small block to OpenMontage's `.env`. Open that `.env` and paste your unified key into `FREELLMAPI_API_KEY`.
4. **Check it.**

   ```bash
   python3 scripts/stack-check.py --openmontage ./OpenMontage
   ```

   You want three `OK` lines.

To take it all back out: `scripts/install-openmontage-plugin.sh --uninstall ./OpenMontage`.

## Optional extras

**Let your agent use VoiceStudio directly.** VoiceStudio mounts an MCP server on the same port. Add `examples/claude-code-mcp.json` to your agent's MCP config. VoiceStudio also ships its own agent skill: `npx skills add debpalash/VoiceStudio`.

**Run the agent itself on free models.** OpenMontage uses whatever coding agent you start it from as its brain. FreeLLMAPI can serve that agent: `npx freellmapi setup-claude --url http://localhost:3001 --api-key <unified-key>` (it has setup commands for many other agents too). Be realistic about this. OpenMontage's agent contract is long and strict, and small free models follow it less reliably than a strong paid model. Try it on a short video first.

**Put VoiceStudio behind FreeLLMAPI too.** In the FreeLLMAPI dashboard, go to Keys, Add key, Custom provider. Add an **Audio** endpoint with base URL `http://127.0.0.1:3900/v1`, and a **Transcription** endpoint with the same URL. Then anything that talks to FreeLLMAPI's `/v1/audio/speech` can reach your local voices too. If FreeLLMAPI runs in Docker, `127.0.0.1` means the container, so use `host.docker.internal` instead. Don't set `FREEAPI_BLOCK_PRIVATE_PROVIDER_URLS=true`, because that blocks local addresses.

**Dubbing.** VoiceStudio can dub a video into another language and exposes it as `POST /elevenlabs/v1/dubbing` on its local API, which makes it a good fit for localising an OpenMontage render. There is no OpenMontage tool for it yet.

## Settings the tools read

| Variable | Default | Meaning |
|---|---|---|
| `VOICESTUDIO_URL` | `http://127.0.0.1:3900` | Where VoiceStudio listens |
| `OMNIVOICE_API_KEY` | none | Only for a remote or protected VoiceStudio |
| `VOICESTUDIO_VOICE` | `default` | Voice to use when a call doesn't name one |
| `VOICESTUDIO_MODEL` | `tts-1` | Engine id. `tts-1` means "whatever engine is active" |
| `VOICESTUDIO_TIMEOUT` | `300` | Seconds to wait for one speech request |
| `FREELLMAPI_URL` | `http://127.0.0.1:3001` | Where the gateway listens |
| `FREELLMAPI_API_KEY` | none | The unified key. The image and video tools stay unavailable without it |

## Things to know

- **"Available" is a light check.** For the FreeLLMAPI tools it means the gateway answers and accepts your key. The gateway has no way to say ahead of time whether an image or video provider is set up, so if none is, the first call returns a clear "No enabled image providers configured" error. Add a provider key for that modality on the dashboard.
- **Free means free tiers.** They rate limit, change, and vary in quality. The image tool has no seed or negative prompt. Video requests can take minutes and the gateway cuts them off at about five.
- **Voice cloning.** Only clone voices you have the right to use. VoiceStudio clones from a single clean recording of roughly 5 to 15 seconds.
- **Licenses.** FreeLLMAPI is MIT. VoiceStudio and OpenMontage are AGPL-3.0, and the plugin files here import OpenMontage's code, so this repo is AGPL-3.0 too. If you host a modified version as a service, AGPL asks you to offer its source to its users.
- **One upstream test needs a new name.** OpenMontage's own `test_registry_catalog_views` lists TTS providers by hand, so it fails once `voicestudio` exists. Add `"voicestudio"` to the expected set in that test if you run their suite.
- **What was and wasn't tested.** 38 tests run the tools against mock servers shaped like the real APIs (read from each project's source), and the OpenMontage registry finds all three tools. I also booted a real FreeLLMAPI server and confirmed the key check, the model probe and the error messages. No real speech model, no VoiceStudio server and no real free image or video provider were called, so your first runs are the real test.

## Tests

```bash
scripts/install-openmontage-plugin.sh /path/to/OpenMontage
OPENMONTAGE_DIR=/path/to/OpenMontage python3 -m pytest tests -q
```

The tests need `pytest` plus whatever OpenMontage itself needs (`make setup` covers it).
