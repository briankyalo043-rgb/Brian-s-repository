# Tools

Third-party projects, linked as git submodules. The code and licences belong to their authors.

| Folder | What it is | Licence | Needs |
|---|---|---|---|
| [FounderOS](https://github.com/Bennettxai/FounderOS) | Desktop app for running a business with AI agents | Apache 2.0 | Check `docs/founderos/SETUP.md`; large (about 400 MB) |
| [Kronos](https://github.com/shiyu-coder/Kronos) | Forecasting model for market candlestick data | MIT | Python |
| [Clouds-Against-Humanity](https://github.com/ChiefGyk3D/Clouds-Against-Humanity) | Locked-down cloud lab for learning; lessons are in its wiki | Apache 2.0 | OpenTofu, DigitalOcean (paid) |
| [ESPresense](https://github.com/ESPresense/ESPresense) | Room-level indoor positioning | AGPL 3.0 | ESP32 boards |
| [taste-skill](https://github.com/Leonxlnx/taste-skill) | Design skills so coding agents build better looking pages | MIT | A coding agent; large (about 230 MB) |
| [gsap-skills](https://github.com/greensock/gsap-skills) | Official GSAP animation skills for coding agents | MIT | A coding agent |
| [threeui](https://github.com/MengTo/threeui) | Three.js components and shaders ([website](https://threeui.com)), Community edition | MIT (bundled fonts: SIL OFL) | Node.js |

## Download the code

```bash
git submodule update --init --depth 1              # all of them
git submodule update --init --depth 1 tools/Kronos # just one
```

