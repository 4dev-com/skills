#!/usr/bin/env bun
// Checks every skill in skills/ against the Agent Skills specification
// (https://agentskills.io/specification) and the rules of this repository.
//
//   bun tools/check-skills.ts          check, exit 1 on any error
//   bun tools/check-skills.ts --fix    first copy shared/*.md into the skills that use them
//
// Runs with Bun only: no packages to install.

import { copyFileSync, existsSync, lstatSync, readdirSync, readFileSync } from "node:fs";
import { join, relative } from "node:path";

const ROOT = join(import.meta.dir, "..");
const SKILLS = join(ROOT, "skills");
const SHARED = join(ROOT, "shared");
const fix = process.argv.includes("--fix");

const ALLOWED_KEYS = new Set(["name", "description", "license", "compatibility", "metadata", "allowed-tools"]);
const NAME_RE = /^[a-z0-9]+(-[a-z0-9]+)*$/;
const NAME_PREFIX = "4dev-";
const RESERVED = ["anthropic", "claude"];
const MAX_BODY_LINES = 500;
// Words the skills must not use in answers (see shared/glossary.md, "Stop list").
// Lines that quote them as a rule ("never write …", "не пиши …") are fine.
const STOP_WORDS =
  /комисси|баланс|выплат|кошел[её]к|пополнен|пополнит|снятие средств|перевод средств|доступные средства|вывод средств|withdrawal|cash out|wallet|\bbalance\b|available funds|payout|disbursement/i;
const STOP_OK = /never write|не пиш|stop list|internal operation type/i;

const errors: string[] = [];
const warnings: string[] = [];
const err = (where: string, msg: string) => errors.push(`${where}: ${msg}`);
const warn = (where: string, msg: string) => warnings.push(`${where}: ${msg}`);

// Build and editor leftovers: tools/build.sh leaves them out of the archives, .gitignore out of git.
const IGNORED = new Set(["__pycache__", ".DS_Store", "Thumbs.db"]);

function walk(dir: string): string[] {
  return readdirSync(dir).flatMap((n) => {
    const p = join(dir, n);
    const st = lstatSync(p);
    if (st.isSymbolicLink()) {
      err(relative(ROOT, p), "symlinks are not allowed: zip uploads and plugin installs drop or reject them");
      return [];
    }
    if (IGNORED.has(n) || n.endsWith(".pyc")) return [];
    return st.isDirectory() ? walk(p) : [p];
  });
}

const sharedFiles = existsSync(SHARED) ? readdirSync(SHARED).filter((f) => f.endsWith(".md")) : [];

if (existsSync(join(ROOT, "bin"))) {
  err("bin/", "a top-level bin/ directory stops claude.ai from installing the plugin");
}

const names = new Map<string, string>();
const skillDirs = readdirSync(SKILLS).filter((d) => lstatSync(join(SKILLS, d)).isDirectory()).sort();
if (skillDirs.length === 0) err("skills/", "no skills found");

for (const dir of skillDirs) {
  const where = `skills/${dir}`;
  const skillPath = join(SKILLS, dir);
  const mdPath = join(skillPath, "SKILL.md");
  if (!existsSync(mdPath)) {
    err(where, "SKILL.md is missing");
    continue;
  }

  // Shared files: a skill that names references/<file> gets the copy from shared/.
  const md = readFileSync(mdPath, "utf8");
  for (const f of sharedFiles) {
    const target = join(skillPath, "references", f);
    const wanted = f === "glossary.md" || md.includes(`references/${f}`);
    if (!wanted) continue;
    const source = readFileSync(join(SHARED, f));
    if (fix && (!existsSync(target) || !readFileSync(target).equals(source))) {
      Bun.spawnSync(["mkdir", "-p", join(skillPath, "references")]);
      copyFileSync(join(SHARED, f), target);
      console.log(`fixed  ${relative(ROOT, target)} <- shared/${f}`);
    }
    if (!existsSync(target)) err(where, `references/${f} is missing; run bun tools/check-skills.ts --fix`);
    else if (!readFileSync(target).equals(source))
      err(where, `references/${f} differs from shared/${f}; edit shared/${f}, then run bun tools/check-skills.ts --fix`);
  }

  // Frontmatter
  const m = md.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$/);
  if (!m) {
    err(where, "SKILL.md must start with YAML frontmatter between two '---' lines");
    continue;
  }
  const [, yaml, body] = m;
  const seen = new Set<string>();
  for (const line of yaml.split("\n")) {
    const kv = line.match(/^([A-Za-z][\w-]*):\s*(.*)$/);
    if (!kv) continue;
    if (seen.has(kv[1])) err(where, `frontmatter field '${kv[1]}' appears twice`);
    seen.add(kv[1]);
    const v = kv[2];
    if (v && !/^["'|>]/.test(v) && / #/.test(v)) err(where, `'${kv[1]}' has ' #', which YAML reads as a comment; quote the value`);
  }
  let fm: unknown;
  try {
    fm = Bun.YAML.parse(yaml);
  } catch (e) {
    err(where, `frontmatter is not valid YAML: ${(e as Error).message}`);
    continue;
  }
  if (!fm || typeof fm !== "object" || Array.isArray(fm)) {
    err(where, "frontmatter must be a YAML mapping");
    continue;
  }
  const front = fm as Record<string, unknown>;
  for (const k of Object.keys(front)) if (!ALLOWED_KEYS.has(k)) err(where, `unknown frontmatter field '${k}'`);

  const name = front.name;
  if (typeof name !== "string" || name.length === 0) err(where, "'name' is required");
  else {
    if (name.length > 64) err(where, `'name' is ${name.length} characters, the limit is 64`);
    if (!NAME_RE.test(name)) err(where, `'name' '${name}' must be lowercase a-z, 0-9 and single hyphens, not at the ends`);
    if (name !== dir) err(where, `'name' '${name}' must match the folder name '${dir}'`);
    if (!name.startsWith(NAME_PREFIX)) err(where, `'name' must start with '${NAME_PREFIX}'`);
    for (const r of RESERVED) if (name.includes(r)) err(where, `'name' must not contain the reserved word '${r}'`);
    const other = names.get(name.toLowerCase());
    if (other) err(where, `'name' '${name}' is already used by ${other}`);
    names.set(name.toLowerCase(), where);
  }

  const desc = front.description;
  if (typeof desc !== "string" || desc.trim().length === 0) err(where, "'description' is required");
  else {
    if (desc.length > 1024) err(where, `'description' is ${desc.length} characters, the limit is 1024`);
    if (/<[^>]+>/.test(desc)) err(where, "'description' must not contain XML tags");
  }

  if (front.compatibility !== undefined) {
    const c = front.compatibility;
    if (typeof c !== "string" || c.length === 0 || c.length > 500) err(where, "'compatibility' must be 1-500 characters");
  }
  if (front.metadata !== undefined) {
    const meta = front.metadata;
    if (!meta || typeof meta !== "object" || Array.isArray(meta)) err(where, "'metadata' must be a mapping");
    else for (const [k, v] of Object.entries(meta)) if (typeof v !== "string") err(where, `metadata.${k} must be a string`);
  }

  // Body
  const lines = body.split("\n").length;
  if (lines > MAX_BODY_LINES) err(where, `SKILL.md body is ${lines} lines; keep it under ${MAX_BODY_LINES} and move detail to references/`);
  // Claude Code and Claude Desktop read "$1", "$2"… in a skill body as argument placeholders.
  for (const [i, line] of body.split("\n").entries()) {
    if (/\$\d/.test(line)) err(`${where}/SKILL.md`, `body line ${i + 1}: '$<digit>' is read as an argument placeholder; write \\$ or the currency code`);
  }

  // Files the skill points to must exist
  const files = walk(skillPath);
  const mentioned = new Set<string>();
  for (const f of files.filter((p) => p.endsWith(".md"))) {
    const text = readFileSync(f, "utf8").replaceAll("${CLAUDE_SKILL_DIR}/", "");
    for (const ref of new Set(text.match(/(?<![\w/.-])(references|scripts|assets)\/[A-Za-z0-9_.\-/]*[A-Za-z0-9_]/g) ?? [])) {
      mentioned.add(ref);
      if (!existsSync(join(skillPath, ref))) err(relative(ROOT, f), `points to ${ref}, which is not in the skill folder`);
    }
    if (f.endsWith("glossary.md")) continue;
    for (const [i, line] of text.split("\n").entries()) {
      if (STOP_WORDS.test(line) && !STOP_OK.test(line))
        warn(`${relative(ROOT, f)}:${i + 1}`, `stop-list word; check it is not client-facing wording: ${line.trim().slice(0, 100)}`);
    }
  }
  for (const f of files) {
    const rel = relative(skillPath, f);
    if (rel === "SKILL.md") continue;
    if (![...mentioned].some((m) => rel === m || rel.startsWith(`${m}/`)))
      warn(`${where}/${rel}`, "no file of the skill mentions it; Claude will not know to open it");
  }
}

// Connector entry for the plugin
try {
  const mcp = JSON.parse(readFileSync(join(ROOT, ".mcp.json"), "utf8"));
  const servers = Object.entries(mcp.mcpServers ?? {});
  if (servers.length === 0) err(".mcp.json", "no mcpServers");
  for (const [k, s] of servers as [string, { type?: string; url?: string }][]) {
    if (s.type !== "http") err(".mcp.json", `${k}: type must be "http"`);
    if (!/^https:\/\/[^\s?#]+$/.test(s.url ?? "")) err(".mcp.json", `${k}: url must be a plain https URL with no query or secrets`);
  }
} catch (e) {
  err(".mcp.json", `cannot read: ${(e as Error).message}`);
}

// Plugin and marketplace manifests agree
try {
  const plugin = JSON.parse(readFileSync(join(ROOT, ".claude-plugin/plugin.json"), "utf8"));
  const market = JSON.parse(readFileSync(join(ROOT, ".claude-plugin/marketplace.json"), "utf8"));
  const entry = (market.plugins ?? []).find((p: { source?: string }) => p.source === "./");
  if (!entry) err(".claude-plugin/marketplace.json", "no plugin entry with source './'");
  else if (entry.name !== plugin.name)
    err(".claude-plugin/marketplace.json", `entry name '${entry.name}' differs from plugin.json name '${plugin.name}'`);
  if (entry?.version) err(".claude-plugin/marketplace.json", "set 'version' only in plugin.json");
  if (!/^\d+\.\d+\.\d+$/.test(plugin.version ?? "")) err(".claude-plugin/plugin.json", "'version' must be MAJOR.MINOR.PATCH");
} catch (e) {
  err(".claude-plugin", `cannot read manifests: ${(e as Error).message}`);
}

for (const w of warnings) console.log(`WARN  ${w}`);
for (const e of errors) console.log(`FAIL  ${e}`);
console.log(`${skillDirs.length} skills checked: ${errors.length} errors, ${warnings.length} warnings`);
process.exit(errors.length ? 1 : 0);
