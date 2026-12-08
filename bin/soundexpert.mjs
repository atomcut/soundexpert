#!/usr/bin/env node
// SoundExpert installer. Zero dependencies; Node 18+.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import zlib from 'node:zlib';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const SKILL = path.join(ROOT, 'skills', 'soundexpert');
const VERSION = JSON.parse(fs.readFileSync(path.join(ROOT, 'package.json'), 'utf8')).version;

// Skills folders per agent, relative to the project folder or to $HOME.
// Verified against each vendor's docs, December 2026 (see docs/INSTALL.md).
const AGENTS = {
  claude:      { project: ['.claude/skills'],   global: ['.claude/skills'],           detect: ['.claude'] },
  codex:       { project: ['.agents/skills'],   global: ['.agents/skills'],           detect: ['.codex'] },
  cursor:      { project: ['.agents/skills'],   global: ['.cursor/skills'],           detect: ['.cursor'] },
  gemini:      { project: ['.agents/skills'],   global: ['.gemini/skills'],           detect: ['.gemini/settings.json'] },
  antigravity: { project: ['.agents/skills'],   global: ['.gemini/config/skills'],    detect: ['.gemini/config', '.gemini/antigravity-cli'] },
  copilot:     { project: ['.agents/skills'],   global: ['.copilot/skills'],          detect: ['.copilot'] },
  // Windsurf is now Devin Desktop: write the new and the legacy location.
  windsurf:    { project: ['.windsurf/skills'], global: ['.config/devin/skills', '.codeium/windsurf/skills'], detect: ['.codeium/windsurf', '.config/devin'] },
  opencode:    { project: ['.agents/skills'],   global: ['.config/opencode/skills'],  detect: ['.config/opencode'] },
};

const SKIP = new Set(['__pycache__', '.DS_Store', '.pytest_cache']);
const keep = (p) => !SKIP.has(path.basename(p)) && !p.endsWith('.pyc');

const HELP = `soundexpert ${VERSION} - the sound design Agent Skill

Usage:
  soundexpert install [--agent <name>[,<name>]|all] [--project|--global] [--dir <path>] [--dry-run] [--force]
  soundexpert zip [--out <file.zip>]    zip to upload to claude.ai / the Claude app
  soundexpert doctor                    check python3 and ffmpeg

Agents: ${Object.keys(AGENTS).join(', ')}, all
Without --agent: the agents found in your home folder, else claude and codex.
--project (default) installs into the current folder; --global into your home folder.
--dir sets the project folder for --project.`;

function fail(msg) {
  console.error(`soundexpert: ${msg}`);
  process.exit(1);
}

function parse(argv) {
  const o = { agents: [], scope: null, dir: process.cwd(), dry: false, force: false, out: null };
  for (let i = 0; i < argv.length; i++) {
    const [flag, inline] = argv[i].split(/=(.*)/s);
    const value = () => inline ?? argv[++i] ?? fail(`${flag} needs a value`);
    if (flag === '--agent' || flag === '-a') o.agents.push(...value().split(',').filter(Boolean));
    else if (flag === '--project' || flag === '--global' || flag === '-g') {
      const scope = flag === '--project' ? 'project' : 'global';
      if (o.scope && o.scope !== scope) fail('choose --project or --global, not both');
      o.scope = scope;
    } else if (flag === '--dir') o.dir = path.resolve(value());
    else if (flag === '--out') o.out = path.resolve(value());
    else if (flag === '--dry-run') o.dry = true;
    else if (flag === '--force') o.force = true;
    else fail(`unknown option ${argv[i]}`);
  }
  o.scope ??= 'project';
  return o;
}

function lstat(p) {
  try { return fs.lstatSync(p); } catch { return null; }
}

function install(o) {
  if (!fs.existsSync(path.join(SKILL, 'SKILL.md'))) fail(`skill not found at ${SKILL}`);
  let names = o.agents;
  if (names.includes('all')) names = Object.keys(AGENTS);
  if (!names.length) {
    names = Object.keys(AGENTS).filter((n) => AGENTS[n].detect.some((d) => fs.existsSync(path.join(os.homedir(), d))));
    if (!names.length) names = ['claude', 'codex'];
  }
  const unknown = names.filter((n) => !AGENTS[n]);
  if (unknown.length) fail(`unknown agent: ${unknown.join(', ')} (known: ${Object.keys(AGENTS).join(', ')}, all)`);

  const base = o.scope === 'global' ? os.homedir() : o.dir;
  const targets = new Map(); // destination -> agents that read it
  for (const name of names) {
    for (const rel of AGENTS[name][o.scope]) {
      const dest = path.join(base, ...rel.split('/'), 'soundexpert');
      targets.set(dest, [...(targets.get(dest) ?? []), name]);
    }
  }

  let skipped = 0;
  for (const [dest, users] of targets) {
    const label = `${dest}  (${users.join(', ')})`;
    const stat = lstat(dest);
    if (stat?.isSymbolicLink()) {
      console.log(`skip     ${label}: it is a link managed by another tool`);
      skipped++;
      continue;
    }
    if (stat && !o.force) {
      let existing = '';
      try { existing = fs.readFileSync(path.join(dest, 'SKILL.md'), 'utf8'); } catch {}
      if (!/^name:\s*soundexpert\s*$/m.test(existing)) {
        console.log(`skip     ${label}: exists and is not SoundExpert (--force to write into it)`);
        skipped++;
        continue;
      }
    }
    if (path.resolve(dest) === SKILL) continue;
    if (!o.dry) {
      fs.mkdirSync(path.dirname(dest), { recursive: true });
      // Copy over, never delete: styles you added to the installed skill survive an update.
      fs.cpSync(SKILL, dest, { recursive: true, force: true, filter: keep });
    }
    console.log(`${o.dry ? 'would    ' : stat ? 'updated  ' : 'installed'} ${label}`);
  }
  if (skipped) process.exitCode = 1;
  else if (!o.dry) console.log('\nRestart your agent, then ask: "sound design this video". Check tools with: soundexpert doctor');
}

// ---- zip ----------------------------------------------------------------

const CRC = Array.from({ length: 256 }, (_, n) => {
  for (let k = 0; k < 8; k++) n = n & 1 ? 0xedb88320 ^ (n >>> 1) : n >>> 1;
  return n >>> 0;
});
const crc32 = (buf) => {
  let c = 0xffffffff;
  for (const b of buf) c = CRC[(c ^ b) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
};

function walk(dir) {
  return fs.readdirSync(dir, { withFileTypes: true })
    .sort((a, b) => a.name.localeCompare(b.name))
    .flatMap((e) => {
      const p = path.join(dir, e.name);
      if (!keep(p)) return [];
      return e.isDirectory() ? walk(p) : e.isFile() ? [p] : [];
    });
}

function zip(o) {
  const out = o.out ?? path.resolve('soundexpert-skill.zip');
  const local = [];
  const central = [];
  let offset = 0;
  let total = 0;
  const files = walk(SKILL);
  for (const file of files) {
    // The archive holds one folder, soundexpert/, matching the skill name.
    const name = Buffer.from(['soundexpert', ...path.relative(SKILL, file).split(path.sep)].join('/'));
    const data = fs.readFileSync(file);
    const packed = zlib.deflateRawSync(data, { level: 9 });
    const mode = file.endsWith('.py') ? 0o100755 : 0o100644;
    const common = Buffer.alloc(26);
    common.writeUInt16LE(20, 0);          // version needed
    common.writeUInt16LE(0x0800, 2);      // UTF-8 names
    common.writeUInt16LE(8, 4);           // deflate
    common.writeUInt32LE(0x00210000, 6);  // fixed date (1980-01-01): reproducible archives
    common.writeUInt32LE(crc32(data), 10);
    common.writeUInt32LE(packed.length, 14);
    common.writeUInt32LE(data.length, 18);
    common.writeUInt16LE(name.length, 22);

    const head = Buffer.alloc(4);
    head.writeUInt32LE(0x04034b50, 0);
    local.push(head, common, name, packed);

    const entry = Buffer.alloc(6);
    entry.writeUInt32LE(0x02014b50, 0);
    entry.writeUInt16LE(0x0314, 4);       // made by: unix
    const tail = Buffer.alloc(14);
    tail.writeUInt32LE((mode << 16) >>> 0, 6);
    tail.writeUInt32LE(offset, 10);
    central.push(entry, common, tail, name);

    offset += 4 + common.length + name.length + packed.length;
    total += data.length;
  }
  const dir = Buffer.concat(central);
  const end = Buffer.alloc(22);
  end.writeUInt32LE(0x06054b50, 0);
  end.writeUInt16LE(files.length, 8);
  end.writeUInt16LE(files.length, 10);
  end.writeUInt32LE(dir.length, 12);
  end.writeUInt32LE(offset, 16);
  fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(out, Buffer.concat([...local, dir, end]));
  console.log(`wrote ${out} (${files.length} files, ${(total / 1024).toFixed(0)} KB unpacked)`);
  if (total > 30 * 1024 * 1024) fail('over the 30 MB upload limit');
  console.log('Upload it in claude.ai: Customize > Skills > + > Create skill > Upload a skill');
}

// ---- doctor -------------------------------------------------------------

function run(cmd, args) {
  const r = spawnSync(cmd, args, { encoding: 'utf8' });
  return r.status === 0 ? `${r.stdout}${r.stderr}` : null;
}

function doctor() {
  let ok = true;
  const report = (good, what, hint) => {
    console.log(`${good ? 'ok     ' : 'MISSING'}  ${what}${good ? '' : `  -> ${hint}`}`);
    ok &&= good;
  };
  const ffHint = { darwin: 'brew install ffmpeg', win32: 'winget install ffmpeg' }[process.platform]
    ?? 'install ffmpeg with your package manager';

  const py = ['python3', 'python'].map((c) => run(c, ['--version'])).find((v) => v?.includes('Python 3'));
  report(Boolean(py), py ? py.trim() : 'python3', 'https://www.python.org/downloads/');
  for (const tool of ['ffmpeg', 'ffprobe']) {
    const v = run(tool, ['-version']);
    report(Boolean(v), v ? v.split('\n')[0].split(' Copyright')[0] : tool, ffHint);
  }
  const filters = run('ffmpeg', ['-hide_banner', '-filters']);
  if (filters) report(/\bebur128\b/.test(filters), 'ffmpeg ebur128 filter (loudness)', 'use a full ffmpeg build');
  if (!ok) {
    console.log('\nThe skill still works as guidance; scripts/se.py needs the missing tools.');
    process.exitCode = 1;
  }
}

const [command, ...rest] = process.argv.slice(2);
if (!command || ['help', '--help', '-h'].includes(command) || rest.includes('--help')) console.log(HELP);
else if (command === '--version' || command === '-v') console.log(VERSION);
else if (command === 'install') install(parse(rest));
else if (command === 'zip') zip(parse(rest));
else if (command === 'doctor') doctor();
else fail(`unknown command ${command}\n\n${HELP}`);
