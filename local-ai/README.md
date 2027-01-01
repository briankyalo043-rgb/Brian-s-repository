# Local AI on a small laptop

Built for an HP EliteBook 820 G1: i5-4300U, 8 GB RAM, no graphics card, very little free disk.

## Run it

1. Free up space first. Aim for at least 3 GB, more is better.
   Settings > System > Storage, then Temporary files.
2. Download this folder (on GitHub: Code > Download ZIP) and unzip it.
3. Double click `start.bat`.
4. Wait for the download, then open http://127.0.0.1:8080

## Pick a model

- `start.bat` runs Qwen3.8 2B Distill (about 1.3 GB download)
- `start.bat -Size better` runs Qwen2.5 1.5B (about 1 GB)
- `start.bat -Size small` runs Qwen2.5 0.5B (smallest and fastest, weakest)

Qwen3.8 2B Distill is a community model by Empero, not an official Qwen release.
It is Qwen3.5 2B trained on answers from the big Qwen3.8.
It thinks before it answers, so expect a wait on this laptop.

If it fails to load, delete the `bin` folder and run `start.bat` again to get a newer llama.cpp.

## Remove it

Delete the `models` and `bin` folders.

Small models get facts and maths wrong often. Check anything that matters.
