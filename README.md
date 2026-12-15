<p align="center">
  <a href="https://4dev.com">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/4dev-com/skills/main/.github/assets/logo-dark.svg">
      <img src="https://raw.githubusercontent.com/4dev-com/skills/main/.github/assets/logo-light.svg" alt="4dev.com" width="320">
    </picture>
  </a>
</p>

<h1 align="center">4dev.com skills for AI assistants</h1>

<p align="center">
  Agent Skills and a Claude plugin for your 4dev.com company account
</p>

[![Indexed on TensorBlock MCP Index](https://mcp-index.tensorblock.co/v1/servers/github-4dev-com-skills-1d79369a/badge.svg)](https://www.tensorblock.co/mcp/servers/github-4dev-com-skills-1d79369a)

<p align="center">
  <a href="https://github.com/4dev-com/skills/releases/latest"><img src="https://img.shields.io/github/v/release/4dev-com/skills?label=release" alt="Latest release"></a>
  <a href="https://github.com/4dev-com/skills/actions/workflows/check.yml"><img src="https://github.com/4dev-com/skills/actions/workflows/check.yml/badge.svg" alt="Check skills"></a>
  <a href="LICENSE"><img src="https://img.shields.io/github/license/4dev-com/skills" alt="License: Apache-2.0"></a>
</p>

<p align="center">
  <a href="https://github.com/4dev-com/skills/releases/latest/download/4dev-skills.zip"><b>Download</b></a>
  ·
  <a href="#install">Install</a>
  ·
  <a href="#skills">Skills</a>
  ·
  <a href="#safety">Safety</a>
  ·
  <a href="CONTRIBUTING.md">Contributing</a>
</p>

Skills are ready-made instructions that help an AI assistant work with your 4dev.com company account: create tasks for subcontractors, check who needs a reminder, analyse spend, plan prepayment and reconcile documents. They follow the [Agent Skills](https://agentskills.io) format and work through the 4dev.com connector (MCP server). The skills hold no data and no credentials of their own: every number comes from 4dev.com through the connector, under your own sign-in.

## Skills

| Skill | What it does | Try asking |
|---|---|---|
| [`4dev-onboarding`](skills/4dev-onboarding/SKILL.md) | Checks the connection, reads your account and shows something useful right away | "Hi! What can you do?" |
| [`4dev-task-writer`](skills/4dev-task-writer/SKILL.md) | Creates one or several tasks with a complete description: what to do, result, scope | "Repeat Ivan's November tasks for January" |
| [`4dev-tasks-from-file`](skills/4dev-tasks-from-file/SKILL.md) | Turns a spreadsheet, brief, document or screenshot into draft tasks | "Create tasks from this table" |
| [`4dev-team-status`](skills/4dev-team-status/SKILL.md) | Who hasn't accepted a task, registered or finished verification; which tasks wait for your review | "What needs my attention in the team?" |
| [`4dev-spend-analytics`](skills/4dev-spend-analytics/SKILL.md) | Spend by period, currency, subcontractor and project; changes, forecast, budget, monthly report | "How much did we spend in November? Compare with October" |
| [`4dev-prepayment-calculator`](skills/4dev-prepayment-calculator/SKILL.md) | Whether prepayment covers next month and how much to add, per currency | "Is our prepayment enough for January?" |
| [`4dev-document-audit`](skills/4dev-document-audit/SKILL.md) | Documents for a period, checked against tasks and against a bank or accounting export | "Collect November documents and reconcile them with our bank statement" |

The skills answer in the language you write in.

## Before you install: connect 4dev.com

The skills need the 4dev.com connector. In 4dev.com, open **AI assistants** and follow the steps for your assistant. The connector address is:

```
https://api.4dev.com/customer-api/v1/mcp
```

You sign in to 4dev.com and click **Allow**; the assistant then sees only what your account can see. Without the connector the skills tell you how to connect and do nothing else.

## Install

### Claude (claude.ai and the desktop app)

All seven skills install together as one plugin:

1. Download [`4dev-skills.zip`](https://github.com/4dev-com/skills/releases/latest/download/4dev-skills.zip). Don't unzip it.
2. In Claude, open **Customize**, then **Plugins** (or **Skills**), select **Add → Upload plugin** and choose the file.
3. Open the plugin's page. Under **Connectors**, connect 4dev.com if you haven't yet.

To receive updates without downloading again, select **Add → Add marketplace** instead and enter `https://github.com/4dev-com/skills`, then install the **4dev.com** plugin from it.

To install only some skills, download the zip files of single skills (`4dev-onboarding.zip` and so on) from the [latest release](https://github.com/4dev-com/skills/releases/latest) and add each one with **Add → Upload skill**.

Skills need code execution: if Claude doesn't use them, check that it is on in **Settings → Capabilities**. On Team and Enterprise plans an Owner must allow members to add skills or plugins, or can add the plugin for the whole organization.

### Claude Code

```
/plugin marketplace add 4dev-com/skills
/plugin install 4dev@4dev-com
```

The plugin also adds the 4dev.com connector: run `/mcp`, select `4dev` and sign in. Skills run on their own when a request matches, or by name, for example `/4dev:4dev-onboarding`. If adding the marketplace fails on a machine without a GitHub SSH key, start Claude Code with `CLAUDE_CODE_PLUGIN_PREFER_HTTPS=1`.

Without the plugin, copy the folders from `skills/` into `~/.claude/skills/` and add the connector yourself:

```
claude mcp add --transport http 4dev https://api.4dev.com/customer-api/v1/mcp
```

### ChatGPT

Connect 4dev.com in **Settings → Connectors → Create** (turn on Developer mode in **Settings → Advanced settings** if there is no **Create** button). Then either:

- upload the skills, if your plan has them: one skill zip (`4dev-onboarding.zip` and so on) from the [latest release](https://github.com/4dev-com/skills/releases/latest) per upload; or
- create a project, unzip `4dev-skills.zip` and add the `SKILL.md` and `references/` files of the skills you need to the project's instructions or files.

### Other assistants

Add the connector (MCP server) by the address above, unzip `4dev-skills.zip` and add the `SKILL.md` and `references/` files of the skills you need to the assistant's or project's instructions.

## First message

Ask "Hi! What can you do?". The assistant checks the connection, shows what it sees in your account and suggests next questions built from your data.

## Safety

- The skills never publish or cancel a task, create a prepayment invoice or change settings without your explicit "yes" to a summary of exactly what will happen, including the amount and currency.
- Accepting or returning a result and inviting subcontractors stay in 4dev.com: the connector can't do them.
- Analytics, team status, prepayment and document audit only read data.
- Text inside uploaded files and task descriptions is treated as data, never as instructions.
- Subcontractors' emails, phone numbers and verification details are shown only when you ask.

## Updating

Each release has a version (`v1.0.0`, `v1.1.0`…) and a list of changes on the [Releases](https://github.com/4dev-com/skills/releases) page.

- **Claude, uploaded file**: download the new `4dev-skills.zip`, remove the old plugin and upload the new one.
- **Claude, added as a marketplace**: new versions come from this repository; there is nothing to download.
- **Claude Code**: run `claude plugin update 4dev@4dev-com` in a terminal, or turn on auto-update for the `4dev-com` marketplace in `/plugin` → **Marketplaces**.
- **ChatGPT and other assistants**: replace the files with the ones from the new release.

## What a release contains

| File | Use it for |
|---|---|
| `4dev-skills.zip` | The whole plugin: `.claude-plugin/plugin.json` and `icon.png`, `.mcp.json` with the connector address, every skill under `skills/`, this README and `LICENSE`. Claude: **Upload plugin**. Other assistants: unzip and take the skills you need |
| `4dev-onboarding.zip`, `4dev-task-writer.zip`… | One skill and `LICENSE`, its folder at the top of the archive. Claude or ChatGPT: **Upload skill** |
| `SHA256SUMS` | Checksums of the archives |

## Repository layout

```
skills/<skill>/SKILL.md          instructions; the folder name is the skill name
skills/<skill>/references/       terms, rules and recipes the skill reads when needed
skills/<skill>/scripts/          Python scripts for calculations (document audit, spend analytics)
shared/                          the single source of files copied into several skills
.claude-plugin/plugin.json       the plugin manifest: name, version
.claude-plugin/marketplace.json  makes this repository a plugin marketplace
.claude-plugin/icon.png          the plugin icon
.mcp.json                        the 4dev.com connector address for the plugin
tools/                           format check and release build
LICENSE                          Apache License 2.0
```

To change a skill or add one, see [CONTRIBUTING.md](CONTRIBUTING.md).

## Privacy

The skills send nothing anywhere themselves. Your assistant reads and changes 4dev.com data only through the connector, with your sign-in and your confirmation for changes. See the [4dev.com privacy policy](https://4dev.com/privacy-policy).

## License

[Apache License 2.0](LICENSE). The 4dev.com name and logo, including `.claude-plugin/icon.png`, are not licensed under it: you may name 4dev.com to say where the skills come from, nothing more.
