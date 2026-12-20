import { readdirSync, readFileSync } from 'node:fs';
import { join, relative } from 'node:path';

const required = ['Contributor', 'Source type', 'Evidence basis', 'Course connections'];
const exempt = new Set(['readme.md', 'agents.md']);
// Translations (note.zh-TW.md) translate the labels too; site/i18n.py checks
// that they keep their English note's structure and links.
const isTranslation = (name) => name.toLowerCase().endsWith('.zh-tw.md');

function notesIn(dir) {
  return readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) return notesIn(path);
    return entry.isFile() && entry.name.endsWith('.md')
      && !exempt.has(entry.name.toLowerCase()) && !isTranslation(entry.name) ? [path] : [];
  });
}

function metadataProblems(markdown) {
  const header = [];
  let fence = null;
  // Ignore examples and comments; only the introductory metadata counts.
  for (const line of markdown.replace(/<!--[^]*?-->/g, '').split(/\r?\n/)) {
    const marker = line.match(/^ {0,3}(`{3,}|~{3,})(.*)$/);
    if (fence) {
      if (marker && marker[1][0] === fence[0]
        && marker[1].length >= fence.length && !marker[2].trim()) fence = null;
      continue;
    }
    if (marker) {
      fence = marker[1];
      header.push('');
      continue;
    }
    if (/^ {0,3}#{2,6}(?:\s|$)/.test(line)) break;
    header.push(line);
  }

  const fields = header.join('\n').split(/\n[ \t]*\n/)
    .map((paragraph) => paragraph.trim().match(/^\*\*([^*]+):\*\*[ \t]*([^]*)$/))
    .filter(Boolean);
  return required.flatMap((label) => {
    const matches = fields.filter((field) => field[1] === label);
    if (!matches.length) return [`missing **${label}:** before the first section`];
    if (matches.length > 1) return [`repeated **${label}:**; use one metadata paragraph`];
    return matches[0][2].trim() ? [] : [`empty **${label}:**`];
  });
}

const notes = notesIn(join(process.cwd(), 'field-notes')).sort();
const problems = notes.flatMap((path) => metadataProblems(readFileSync(path, 'utf8'))
  .map((problem) => `${relative(process.cwd(), path)}: ${problem}`));

if (problems.length) {
  console.error('Field-note metadata check failed:');
  for (const problem of problems) console.error(`  - ${problem}`);
  console.error('See field-notes/README.md for the required header format.');
  process.exit(1);
}

console.log(`All ${notes.length} field note(s) have the required metadata.`);
