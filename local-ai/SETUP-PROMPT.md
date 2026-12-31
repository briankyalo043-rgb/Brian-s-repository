# Guided setup prompt (for this laptop)

Adapted from a video prompt for a coding agent. It uses an ordinary model, not an "uncensored" one, and is sized for 8 GB RAM and very little disk. Not tested.

```
Guide me through setting up a local AI model on this computer. Explain each step in one or two plain sentences before doing it.

Rules:
- One phase at a time. Report what you found or did, then wait for my OK.
- Ask before using admin rights, installing anything or deleting anything.
- If something fails, stop, show the exact error and suggest a fix.
- The model server listens on 127.0.0.1 only.

Phase 1: Show OS, CPU, RAM, free disk and what is already installed. Say what model size fits.
Phase 2: If free disk is under 3 GB, help me find space first.
Phase 3: Suggest up to 3 small models with download sizes. I choose.
Phase 4: Download only the file I chose. State the size first.
Phase 5: Load it with a 4k context, test with one short message, report the speed.
```
