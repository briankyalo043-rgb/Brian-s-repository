# Local AI on a small laptop

Built for an HP EliteBook 820 G1: i5-4300U, 8 GB RAM, no graphics card, very little free disk.

## Run it

1. Free up space first. The default model needs about 4 GB free, more is better.
   Settings > System > Storage, then Temporary files.
2. Download this folder (on GitHub: Code > Download ZIP) and unzip it.
3. Double click `start.bat`.
4. Wait for the download, then open http://127.0.0.1:8080

## Pick a model

- `start.bat` runs Qwen3.8 4B Distill (about 2.8 GB download), the one that suits 8 GB RAM
- `start.bat -Size qwen38-9b` runs Qwen3.8 9B Distill (about 5.8 GB). Likely to crawl or fail on 8 GB RAM
- `start.bat -Size qwen38` runs Qwen3.8 2B Distill (about 1.3 GB, faster)
- `start.bat -Size better` runs Qwen2.5 1.5B (about 1 GB)
- `start.bat -Size small` runs Qwen2.5 0.5B (smallest and fastest, weakest)

The Qwen3.8 Distill models are community models by Empero, not official Qwen releases.
They are Qwen3.5 models trained on answers from the big Qwen3.8.
It thinks before it answers, so expect a wait on this laptop.

If it fails to load, delete the `bin` folder and run `start.bat` again to get a newer llama.cpp.

## Remove it

Delete the `models` and `bin` folders.

Small models get facts and maths wrong often. Check anything that matters.
