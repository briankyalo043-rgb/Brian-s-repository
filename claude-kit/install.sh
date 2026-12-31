#!/usr/bin/env bash
# Installs the add-ons from the "21 things to install in Claude" list.
# Needs: Claude Code, Node.js, git, and pnpm. NOT tested yet.
# Third-party code can run on your machine: read each repo before installing.
# Usage: bash install.sh        (asks before each item)

ask() { printf '\n== %s\n   %s\nInstall? [y/N] ' "$1" "$2"; read -r a; [ "$a" = y ] && eval "$2"; }
skill() { ask "$1" "git clone --depth 1 https://github.com/$2.git \"\$HOME/.claude/skills/$1\""; }
mkdir -p "$HOME/.claude/skills"

# Skills
skill humanizer blader/humanizer
skill notebooklm PleasePrompto/notebooklm-skill
skill ai-second-brain charlie947/ai-second-brain
skill claude-seo AgriciDaniel/claude-seo
ask hyperframes "npx skills add heygen-com/hyperframes"
ask social-media-skills "claude plugin marketplace add charlie947/social-media-skills && claude plugin install social-media-skills"
ask antfu-skills "pnpx skills add antfu/skills --skill='*' -g"

# Dev tools
ask claude-mem "npx claude-mem install"
ask context7 "claude mcp add context7 -- npx -y @upstash/context7-mcp"
ask "firecrawl (set FIRECRAWL_API_KEY first)" "claude mcp add firecrawl -e FIRECRAWL_API_KEY=\$FIRECRAWL_API_KEY -- npx -y firecrawl-mcp"
ask playwright-mcp "claude mcp add playwright -- npx -y @playwright/mcp@latest"
ask "repomix (runs once in this folder)" "npx -y repomix@latest"
ask karpathy-skills "claude plugin marketplace add multica-ai/andrej-karpathy-skills && claude plugin install andrej-karpathy-skills@karpathy-skills"
ask "ccusage (shows token use)" "npx -y ccusage@latest"

# Plugins
ask frontend-design "claude plugin install frontend-design@claude-plugins-official"
ask superpowers "claude plugin install superpowers@claude-plugins-official"
ask "codex plugin (needs an OpenAI account)" "claude plugin marketplace add openai/codex-plugin-cc && claude plugin install codex@openai-codex"
ask marketingskills "claude plugin marketplace add coreyhaines31/marketingskills && claude plugin install marketing-skills@marketingskills"
ask "claude-skills (engineering bundle)" "claude plugin marketplace add alirezarezvani/claude-skills && claude plugin install engineering-skills@claude-code-skills"
ask "claude-for-legal (adds marketplace; pick plugins with /plugin)" "claude plugin marketplace add anthropics/claude-for-legal"
ask financial-services "claude plugin marketplace add anthropics/financial-services && claude plugin install financial-analysis@claude-for-financial-services"

# Second batch
ask taste-skill "npx skills add https://github.com/Leonxlnx/taste-skill"
ask emil-design-skills "npx skills add emilkowalski/skills"
ask impeccable "npx impeccable skills install"
ask i-have-adhd "claude plugin marketplace add ayghri/i-have-adhd && claude plugin install i-have-adhd@i-have-adhd"
skill prompt-master nidhinjs/prompt-master
ask unslop "claude plugin marketplace add heydamir/unslop && claude plugin install unslop@heydamir"
ask brag "claude plugin marketplace add latent-spaces/brag && claude plugin install brag@brag"
ask "planning-with-files (adds hooks that run automatically)" "claude plugin marketplace add OthmanAdi/planning-with-files && claude plugin install planning-with-files@planning-with-files"
ask obsidian-skills "claude plugin marketplace add obsidianmd/obsidian-skills && claude plugin install obsidian@obsidian-skills"
ask understand-anything "claude plugin marketplace add Egonex-AI/Understand-Anything && claude plugin install understand-anything"
ask "skill-creator (Anthropic example skills)" "claude plugin marketplace add anthropics/skills && claude plugin install example-skills@anthropic-agent-skills"
