# Local AI on a small laptop

Built for an HP EliteBook 820 G1: i5-4300U, 8 GB RAM, no graphics card, very little free disk.

## Run it

1. Free up space first. Aim for at least 3 GB, more is better.
   Settings > System > Storage, then Temporary files.
2. Download this folder (on GitHub: Code > Download ZIP) and unzip it.
3. Double click `start.bat`.
4. Wait for the download, then open http://127.0.0.1:8080

## Compare the two models

- `start.bat` runs Qwen2.5 1.5B (about 1 GB, smarter, slower)
- `start.bat -Size small` runs Qwen2.5 0.5B (much smaller, faster, weaker)

Ask both the same questions and note which answers you trust. Run one at a time.

## Remove it

Delete the `models` and `bin` folders.

Small models get facts and maths wrong often. Check anything that matters.
