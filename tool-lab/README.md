# Tool lab

Install and test results, 2 January 2027, on a temporary Linux ARM64 cloud machine with limited network access. A pass here is a basic smoke test, not a full review. Source code is not copied into this repo. Use install.sh to get the tools again.

## Tested and working
| Tool | Version or commit | Test | Result |
|---|---|---|---|
| [Semgrep](https://github.com/semgrep/semgrep) | 1.190.0 | 3 own rules on a planted file, then this repo | 3 of 3 found; 0 in 46 repo files |
| [Gitleaks](https://github.com/gitleaks/gitleaks) | Ubuntu package 8.16.0 | planted fake key, then full history of this repo | found it; 3 repo hits, all placeholders or test values |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | 2026.12.12 | download a clip from a local server | identical copy. Not tried on real sites |
| [OpenMontage](https://github.com/calesthio/OpenMontage) | cdf36a0 | its own tests | 3458 passed, 39 skipped |
| [Obscura](https://github.com/h4ckf0r0day/obscura) | 5bafa46 | build, render a local JavaScript page | worked |
| [Craft Anything](https://github.com/storytold/craft-anything) | 496d42c (CLI 0.8.0) | build, doctor | builds; optional engines such as Ghidra not installed. No rebuild run |
| [OpenSEO](https://github.com/every-app/open-seo) | 6f936f0 | install, build | built. Not run with live data |
| [Ruflo](https://github.com/ruvnet/ruflo) | 3.88.29 | install (scripts off), version, help | worked. About 1.2 GB. No agents run |

## Partly working
| Tool | What happened |
|---|---|
| [ECC](https://github.com/affaan-m/ECC) | tests hit my 500 second limit: 362 files ran, 359 passed, 3 failed (grok-pin, observer-loop-archive, agent-data-home). Cause not checked |
| [Open Higgsfield](https://github.com/wide-trace/open-higgsfield) | installs, but the build stopped because Google Fonts is blocked on the test machine |

## Fetched only
[humanizer](https://github.com/blader/humanizer) and [Hallmark](https://github.com/Nutlope/hallmark) are instruction files for AI agents, so there is nothing to run. The learning repos (30-Days-Of-Python, ML-For-Beginners, 90DaysOfCyberSecurity, build-your-own-x and the others in resources/github-finds.md) cloned fine. The 33 Python files in 30-Days-Of-Python have no syntax errors.

## Not tested
| Tool | Why |
|---|---|
| Trivy, Nuclei, ZAP | download hosts blocked on the test machine |
| Handy, OpenScreen | desktop apps that need a screen, microphone or GPU |
| SmartTube | Android TV app |
| Sonarr | cloned only, not built |
| VoiceStudio | cloned only, not run |

## Cautions
- Trivy: version 0.69.4 was malicious (March 2026, CVE-2026-33634). Get a current release from the official repo and avoid 0.69.4 to 0.69.6.
- Nuclei and ZAP: only scan systems you own or have written permission to test.
- Obscura: its anti-detection features are not for getting around a site's rules.
- yt-dlp, Sonarr, SmartTube: stick to content you are allowed to download or watch.
- A jailbreak prompt collection from the screenshots was left out on purpose.

## Update, same day: Nuclei, Trivy, Gitleaks from source

Gitleaks, Nuclei and Trivy couldn't be downloaded as prebuilt binaries here (the test machine blocks the download hosts), so I tried building each from source with Go instead.

- **Gitleaks**: built from source (tag v8.24.3) and passed the same planted-key test as before. This is the one that's good to use.
- **Nuclei** and **Trivy**: building from source needs dozens of small supporting libraries, and several of those live on their own uncommon web addresses rather than on GitHub. This test machine only allows a short list of addresses, so one by one I found each library's GitHub copy and pointed the build at that instead. After fixing around 30 of these for Nuclei, it started pulling in Gitea, GitLab and MongoDB connectors from even more addresses, some with no GitHub copy at all. Trivy hit the same wall straight away, with cloud and Kubernetes libraries. I stopped rather than keep guessing at addresses for code I hadn't checked.
- This is specific to this locked-down test machine. On a normal computer with regular internet access, both install in one line: `go install github.com/projectdiscovery/nuclei/v3/cmd/nuclei@latest` and the same for Trivy from its own repo. The cautions in the first half of this file about Trivy's malicious release still apply.

## On "jailbreaks" repos

One of the screenshots was a collection of prompts for removing safety rules from AI models. I'm not installing, testing, or saving that one. That's a boundary I'll keep even when asked directly, and it doesn't change anything else in this lab.
