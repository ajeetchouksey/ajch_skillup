#!/usr/bin/env node
/**
 * check-syllabus.mjs: has an official exam guide changed since our content was matched to it?
 *
 *   node scripts/check-syllabus.mjs [--exam <id>] [--report <file.md>] [--guides <dir>] [--today YYYY-MM-DD]
 *   node scripts/check-syllabus.mjs --record <id>     after an exam has been matched to its guide
 *
 * Read-only, apart from --record and --report. No model and no dependencies.
 * Sources are in syllabus/sources.json, what we last matched in syllabus/matched.json.
 * --guides reads saved pages (<exam>.md, .html or .pdf; page-<n>.html) instead of the web, for tests.
 *
 * Exit code: 0 all current, 1 something changed, 2 nothing changed but a source couldn't be read.
 * A guide that couldn't be read is never reported as current.
 */
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const EXAMS = join(ROOT, 'content/skillup');
const MATCHED = join(ROOT, 'syllabus/matched.json');
const json = (f) => JSON.parse(readFileSync(f, 'utf8'));
const sha = (x) => createHash('sha256').update(x).digest('hex');

/** Same words, whatever the dashes, quotes, case, spacing or final full stop. */
export const norm = (s) =>
  s.normalize('NFKC').toLowerCase().replace(/[\u2010-\u2015\u2212]/g, '-').replace(/[\u2018\u2019]/g, "'")
    .replace(/[\u200b-\u200d\ufeff]/g, '').replace(/[*_`]/g, '').replace(/\s+/g, ' ').trim().replace(/\.$/, '');
const key = (s) => sha(norm(s)).slice(0, 12);

const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', nbsp: ' ', ndash: '–', mdash: '—', rsquo: '’', lsquo: '‘' };
const decode = (s) => s
  .replace(/&#(x?)([0-9a-f]+);/gi, (_, x, n) => String.fromCodePoint(parseInt(n, x ? 16 : 10)))
  .replace(/&(\w+);/g, (m, n) => ENT[n] ?? m);

/** Headings and bullets of a page as Markdown lines; Markdown passes through. */
export function toLines(body) {
  if (!/<(h2|html)[\s>]/i.test(body)) return body.split(/\r?\n/);
  return [...body.matchAll(/<(h[1-6]|li)\b[^>]*>([\s\S]*?)<\/\1>/gi)].map(([, tag, inner]) => {
    const text = decode(inner.replace(/<[^>]+>/g, '')).replace(/\s+/g, ' ').trim();
    return (tag.toLowerCase() === 'li' ? '- ' : `${'#'.repeat(+tag[1])} `) + text;
  });
}

/** Microsoft study guide -> { date, domains: [{title, weight}], items: [text] }, or null if it isn't one. */
export function parseMicrosoft(body) {
  const guide = { date: null, domains: [], items: [] };
  let inSkills = false;
  let inDomain = false;
  for (const line of toLines(body)) {
    const h = line.match(/^(#{2,4})\s+(.*?)\s*$/);
    if (h?.[1] === '##') {
      // A page can show the current list first and an announced one after it: the last one wins.
      inSkills = /^skills measured\b/i.test(h[2]);
      inDomain = false;
      if (inSkills) {
        const d = h[2].match(/as of\s+([A-Z][a-z]+ \d{1,2}, \d{4})/);
        Object.assign(guide, { date: d ? new Date(`${d[1]} UTC`).toISOString().slice(0, 10) : null, domains: [], items: [] });
      }
      continue;
    }
    if (!inSkills) continue;
    if (h?.[1] === '###') {
      const d = h[2].match(/^(.*?)\s*\((\d+)\s*[-\u2010-\u2015]\s*(\d+)\s*%\)$/);
      inDomain = Boolean(d);
      if (d) guide.domains.push({ title: d[1], weight: `${d[2]}-${d[3]}%` });
    } else if (inDomain) {
      const text = h ? h[2] : line.match(/^\s*[-*]\s+(.*\S)/)?.[1];
      if (text) guide.items.push(text);
    }
  }
  return guide.domains.length >= 2 && guide.items.length >= 5 ? guide : null;
}

/** Every PDF linked from a page that looks like an English exam guide. */
export const guideLinks = (html) =>
  [...new Set([...decode(html).matchAll(/https?:\/\/[^\s"'<>)\\]+?\.pdf/gi)].map((m) => m[0]))]
    .filter((u) => /exam[^/]*guide/i.test(decodeURIComponent(u)) && !/_Japanese/i.test(u));

async function get(url, accept) {
  for (let attempt = 1; ; attempt++) {
    try {
      const res = await fetch(url, { headers: { accept, 'user-agent': 'syllabus-check' }, signal: AbortSignal.timeout(30_000) });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return Buffer.from(await res.arrayBuffer());
    } catch (e) {
      if (attempt === 3) throw new Error(e.cause?.code ?? e.message);
      await new Promise((r) => setTimeout(r, attempt * 2000));
    }
  }
}

function saved(dir, name) {
  const f = ['md', 'html', 'pdf'].map((x) => join(dir, `${name}.${x}`)).find(existsSync);
  if (!f) throw new Error('no saved copy');
  return readFileSync(f);
}

/** The blueprint's own wording, for naming removed lines and for exams with no recorded match. */
function blueprint(id) {
  const f = join(EXAMS, id, 'task-statements.json');
  if (!existsSync(f)) return null;
  const ts = json(f);
  const tasks = ts.domains.flatMap((d) => d.tasks ?? []);
  const asOf = ts.skillsMeasuredAsOf ?? ts.source?.match(/as of ([A-Z][a-z]+ \d{1,2}, \d{4})/)?.[1];
  return {
    url: ts.sourceUrl,
    date: asOf ? new Date(asOf.includes('-') ? asOf : `${asOf} UTC`).toISOString().slice(0, 10) : null,
    domains: ts.domains.filter((d) => d.officialWeight).map((d) => ({ title: d.title, weight: norm(d.officialWeight) })),
    texts: [...new Set(tasks.flatMap((t) => [t.group, t.title, ...(t.skills ?? [])]).filter(Boolean))],
    // One task per official bullet, so a line of ours that isn't in the guide was removed from it.
    perBullet: tasks.length > 0 && tasks.every((t) => t.group),
  };
}

const record = (kind, guide) => kind === 'microsoft'
  ? { date: guide.date, domains: guide.domains, items: guide.items.map(key) }
  : { sha256: guide.sha256 };

function compareMicrosoft(guide, was, local) {
  const out = [];
  // With no recorded match, a blueprint that mostly uses the guide's own wording can stand in for it.
  const own = new Set((local?.texts ?? []).map(key));
  const known = was ?? (guide.items.filter((t) => own.has(key(t))).length > guide.items.length * 0.6
    ? { date: local.date, domains: local.domains, items: local.perBullet ? [...own] : [] }
    : null);
  if (!known) return [['NOT_MATCHED', 'No recorded match for this exam, so its bullets could not be compared.']];
  if (guide.date !== known.date) out.push(['NEW_DATE', `Skills measured as of ${guide.date ?? 'no date'}; ours follows ${known.date ?? 'no date'}.`]);
  const old = new Map(known.domains.map((d) => [norm(d.title), d]));
  for (const d of guide.domains) {
    const o = old.get(norm(d.title));
    if (!o) out.push(['ADDED', `Domain: ${d.title} (${d.weight})`]);
    else if (norm(o.weight) !== norm(d.weight)) out.push(['REWEIGHTED', `${d.title}: ${o.weight} to ${d.weight}`]);
    old.delete(norm(d.title));
  }
  for (const o of old.values()) out.push(['REMOVED', `Domain: ${o.title}`]);
  const now = new Set(guide.items.map(key));
  const before = new Set(known.items);
  for (const t of guide.items) if (!before.has(key(t))) out.push(['ADDED', t]);
  const names = new Map((local?.texts ?? []).map((t) => [key(t), t]));
  let unnamed = 0;
  for (const k of before) if (!now.has(k)) names.has(k) ? out.push(['REMOVED', names.get(k)]) : unnamed++;
  if (unnamed) out.push(['REMOVED', `${unnamed} earlier line${unnamed > 1 ? 's' : ''} no longer in the guide (often the old wording of a line listed as added).`]);
  return out;
}

async function main(argv) {
  const opt = (n) => { const i = argv.indexOf(`--${n}`); return i < 0 ? null : argv[i + 1]; };
  const sources = json(join(ROOT, 'syllabus/sources.json'));
  const matched = existsSync(MATCHED) ? json(MATCHED) : {};
  const dir = opt('guides');
  const rec = opt('record');
  const only = rec ?? opt('exam');
  const today = opt('today') ?? new Date().toISOString().slice(0, 10);

  const folders = readdirSync(EXAMS, { withFileTypes: true }).filter((e) => e.isDirectory()).map((e) => e.name);
  const ids = [...new Set([...folders, ...Object.keys(sources.exams)])].filter((id) => !only || id === only).sort();
  if (!ids.length) throw new Error(`Unknown exam: ${only}`);

  const results = [];
  for (const id of ids) {
    const src = sources.exams[id];
    const add = (verdict, findings = []) => results.push({ id, code: src?.code ?? id, url: src?.url, verdict, findings });
    if (!src) { add('NO_SOURCE', [['NO_SOURCE', 'Not listed in syllabus/sources.json.']]); continue; }
    if (src.skip) { add('SKIPPED', [['SKIPPED', src.skip]]); continue; }
    if (!folders.includes(id)) continue; // listed ahead of its content
    let guide;
    try {
      const body = dir ? saved(dir, id) : await get(src.url, src.kind === 'microsoft' ? 'text/markdown, text/html;q=0.9' : 'application/pdf');
      if (src.kind === 'microsoft') guide = parseMicrosoft(body.toString('utf8'));
      else if (body.subarray(0, 5).toString() === '%PDF-') guide = { sha256: sha(body) };
      if (!guide) throw new Error('the page opened but the skills list was not found in it');
    } catch (e) { add('UNREACHABLE', [['UNREACHABLE', e.message]]); continue; }

    if (rec) {
      matched[id] = { recorded: today, url: src.url, ...record(src.kind, guide) };
      writeFileSync(MATCHED, `${JSON.stringify(Object.fromEntries(Object.entries(matched).sort()), null, 1)}\n`);
      console.log(`Recorded ${src.code} as matched to ${guide.date ?? src.url}`);
      return 0;
    }
    const local = blueprint(id);
    const was = matched[id];
    let f;
    if (src.kind === 'microsoft') f = compareMicrosoft(guide, was, local);
    else {
      f = [];
      if (local?.url !== src.url) f.push(['NEW_GUIDE', 'A newer guide is listed in sources.json than the one this exam follows.']);
      else if (!was) f.push(['NOT_MATCHED', 'No recorded match for this exam.']);
      else if (was.sha256 !== guide.sha256) f.push(['NEW_GUIDE', 'The guide file changed at the same address.']);
    }
    add(f.length ? 'DRIFTED' : 'CURRENT', f);
  }
  if (rec) throw new Error(`Could not record ${rec}: ${results[0]?.findings[0]?.[1] ?? 'no content folder'}`);

  // Anthropic publishes a new guide at a new address, so the old one never changes: look for links we don't know.
  if (!only) {
    const known = new Set([...Object.values(sources.exams).map((e) => e.url), ...(sources.knownGuides ?? [])]);
    const found = new Set();
    for (const [i, url] of sources.guidePages.entries()) {
      const r = { id: `page-${i + 1}`, code: 'Claude certification page', url, verdict: 'CURRENT', findings: [] };
      try {
        const links = guideLinks((dir ? saved(dir, r.id) : await get(url, 'text/html')).toString('utf8'));
        if (!links.length) throw new Error('the page opened but shows no exam guide link');
        r.findings = links.filter((u) => !known.has(u) && !found.has(u)).map((u) => (found.add(u), ['NEW_GUIDE', `Guide we don't know: ${u}`]));
        if (r.findings.length) r.verdict = 'DRIFTED';
      } catch (e) { r.verdict = 'UNREACHABLE'; r.findings = [['UNREACHABLE', e.message]]; }
      results.push(r);
    }
  }

  const count = (v) => results.filter((r) => r.verdict === v).length;
  for (const r of results) {
    console.log(`${r.verdict.padEnd(12)}${r.code}${r.id.startsWith('page-') ? ` ${r.url}` : ` (${r.id})`}`);
    for (const [k, t] of r.findings) console.log(`    ${k.padEnd(12)}${t}`);
  }
  const summary = `${count('CURRENT')} current, ${count('DRIFTED')} changed, ${count('UNREACHABLE')} could not be read, ${count('SKIPPED')} skipped, ${count('NO_SOURCE')} with no source`;
  console.log(`\n${summary}`);

  const file = opt('report');
  if (file) {
    // Guide text is someone else's: show it as code, so it can't add links, mentions or markup.
    const code = (t) => `\`${t.replace(/[`\r\n]/g, ' ').slice(0, 300)}\``;
    const order = ['DRIFTED', 'NO_SOURCE', 'UNREACHABLE'];
    const rows = results.filter((r) => order.includes(r.verdict)).sort((a, b) => order.indexOf(a.verdict) - order.indexOf(b.verdict));
    writeFileSync(file, [
      `Checked ${today}: ${summary}.`, '',
      ...rows.flatMap((r) => [`### ${r.code}: ${r.verdict.toLowerCase().replace('_', ' ')}`, ...(r.url ? [r.url, ''] : ['']),
        ...r.findings.slice(0, 60).map(([k, t]) => `- **${k}** ${code(t)}`), ...(r.findings.length > 60 ? [`- and ${r.findings.length - 60} more`] : []), '']),
      'Next: run the blueprint-gap-analyst agent on each changed exam, then rebuild with curriculum-engineer. After the content matches, run `node scripts/check-syllabus.mjs --record <exam>` in the same pull request.', '',
    ].join('\n'));
  }
  return count('DRIFTED') || count('NO_SOURCE') ? 1 : count('UNREACHABLE') ? 2 : 0;
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? '').href) {
  main(process.argv.slice(2)).then((c) => { process.exitCode = c; }, (e) => { console.error(e.message); process.exitCode = 3; });
}
