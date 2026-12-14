# Contributing

This repository is a Claude plugin and a plugin marketplace at the same time. Each skill is a folder under `skills/` in the [Agent Skills](https://agentskills.io/specification) format. Keep skills unpacked here; release archives are built by CI.

You need [Bun](https://bun.sh) for the checks and `zip` for a local build. [Claude Code](https://code.claude.com) is optional, for `claude plugin validate` and a local test.

## Change a skill

1. Edit `skills/<skill>/SKILL.md` or its `references/`.
2. Files that several skills share live in `shared/` (`glossary.md` goes into every skill, `description-guide.md` into the skills that mention `references/description-guide.md`). Edit them only in `shared/`, then copy them into the skills:

   ```
   bun tools/check-skills.ts --fix
   ```

3. Run the checks:

   ```
   bun tools/check-skills.ts
   claude plugin validate .
   ```

4. Try the change in Claude Code before you open a pull request:

   ```
   claude --plugin-dir .
   ```

## Add a skill

1. Create `skills/<name>/SKILL.md`. The folder name and the `name` field are the same: lowercase letters, digits and single hyphens, up to 64 characters, starting with `4dev-`.
2. Write the `description` as when to use the skill, with the words a person would type in Russian and English. Up to 1,024 characters. Quote it or avoid `: ` inside it, or the YAML breaks.
3. Start the body with "Read `references/glossary.md` first" and follow the glossary's shared rules: connector first, the person decides, numbers only from tools, no stop-list words.
4. Point to every extra file by its path from the skill folder (`references/…`, `scripts/…`). The check fails on a path that doesn't exist.
5. Add the skill to the tables in `README.md` and `README.ru.md`.

## Rules the check enforces

- Frontmatter is valid YAML with only `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`.
- No field appears twice; an unquoted value has no ` #` (YAML reads it as a comment).
- `name` matches the folder, starts with `4dev-`, is unique and has no reserved words (`claude`, `anthropic`).
- `description` is 1–1,024 characters, no XML tags.
- The body of `SKILL.md` is under 500 lines.
- No `$1`-style text in a body: Claude reads it as an argument placeholder. Write `USD 5`, not `$5`.
- Files from `shared/` are identical in every skill that has them.
- No symlinks, no top-level `bin/` (claude.ai refuses such a plugin).
- `.mcp.json` lists the connector as an `http` server with a plain `https` URL.
- Warnings: words from the glossary's stop list outside the glossary, and files in a skill that nothing in the skill mentions.

## Scripts

Scripts in `skills/*/scripts/` must run on the Python 3 standard library (an optional `openpyxl` is fine) and must not use the network. In `SKILL.md`, call them as `python3 ${CLAUDE_SKILL_DIR}/scripts/<file>.py`; claude.ai runs them from the skill folder, so `scripts/<file>.py` also works there.

Never put tokens, keys, internal addresses or real customer data in a skill, a script or a test file: this repository and every release are public.

## Release

1. Raise `version` in `.claude-plugin/plugin.json` in the same pull request as the changes. Claude Code users receive a new version only when this string changes.
2. Merge to `main`. Marketplace users install from `main`, so they see the new version from this moment.
3. Right away, tag the merge commit and push the tag, so the zip on the Releases page matches `main`:

   ```
   git tag v1.1.0
   git push origin v1.1.0
   ```

The `Release` workflow checks that the tag matches `version`, builds the archives with `tools/build.sh` and publishes a GitHub release with:

- `4dev-skills.zip`: the plugin (manifest and icon, `.mcp.json`, all skills, both READMEs, `LICENSE`);
- `<skill>.zip`, for example `4dev-onboarding.zip`: one skill and `LICENSE`;
- `SHA256SUMS`.

The 4dev.com app links to `https://github.com/4dev-com/skills/releases/latest/download/4dev-skills.zip`, so keep that file name.
