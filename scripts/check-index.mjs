import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';

const base = process.argv[2];
if (!/^[0-9a-f]{40}$/.test(base ?? '')) {
  console.error('Usage: node scripts/check-index.mjs <base-commit-sha>');
  process.exit(2);
}

// Repository guidance files at the top level are not notes and need no index entry.
const exemptFiles = new Set([
  'INDEX.md', 'README.md', 'LEARN_WITH_AGENT.md',
  'CONTRIBUTING.md', 'CODE_OF_CONDUCT.md', 'SECURITY.md',
]);
const isReadmeTranslation = (path) => /^README\.[A-Za-z-]+\.md$/.test(path);
// A translation (page.zh-TW.md) is reached through its English page's index
// entry, via the site's language switch. A translation with no English page
// still needs its own entry.
const isTranslation = (path) => /\.zh-TW\.md$/.test(path)
  && existsSync(path.replace(/\.zh-TW\.md$/, '.md'));
const exemptDirs = ['.github/', '.obsidian/', 'scripts/'];
const added = execFileSync('git', [
  'diff', '--name-only', '--diff-filter=A', '-z', base, 'HEAD', '--',
], { encoding: 'utf8' })
  .split('\0')
  .filter((path) => path.endsWith('.md')
    && !exemptFiles.has(path)
    && !isReadmeTranslation(path)
    && !isTranslation(path)
    && !exemptDirs.some((dir) => path.startsWith(dir)));

const index = readFileSync('INDEX.md', 'utf8');
const indexed = new Set(
  [...index.matchAll(/\]\(([^)\s]+)(?:\s+"[^"]*")?\)/g)]
    .map((match) => match[1].split('#', 1)[0]),
);
const missing = added.filter((path) => !indexed.has(path));

if (missing.length) {
  console.error('Add links to these new notes in INDEX.md:');
  for (const path of missing) console.error(`  - ${path}`);
  process.exit(1);
}

console.log(`All ${added.length} new note(s) are linked from INDEX.md.`);
