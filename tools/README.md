# Tools

Third-party projects, linked as git submodules. The code and licences belong to their authors.

| Folder | What it is | Licence | Needs |
|---|---|---|---|
| [FounderOS](https://github.com/Bennettxai/FounderOS) | Desktop app for running a business with AI agents | Apache 2.0 | Check `docs/founderos/SETUP.md`; large (about 400 MB) |
| [Kronos](https://github.com/shiyu-coder/Kronos) | Forecasting model for market candlestick data | MIT | Python |
| [Clouds-Against-Humanity](https://github.com/ChiefGyk3D/Clouds-Against-Humanity) | Locked-down cloud lab for learning; lessons are in its wiki | Apache 2.0 | OpenTofu, DigitalOcean (paid) |
| [ESPresense](https://github.com/ESPresense/ESPresense) | Room-level indoor positioning | AGPL 3.0 | ESP32 boards |

## Download the code

```bash
git submodule update --init --depth 1              # all of them
git submodule update --init --depth 1 tools/Kronos # just one
```
