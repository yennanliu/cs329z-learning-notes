import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';

const script = fileURLToPath(new URL('./check-field-notes.mjs', import.meta.url));
const fields = [
  '**Contributor:** [@example](https://github.com/example)',
  '**Source type:** Personal experience',
  '**Evidence basis:** An observed failure; proposed improvements are untested.',
  '**Course connections:** [Lecture 1](../lectures/01-introduction-to-agentic-systems.md)',
];
const note = (header = fields.join('\n\n')) => `# A case\n\n${header}\n\n## A custom heading\n\nDetails.\n`;

function fixture(t) {
  const dir = mkdtempSync(join(tmpdir(), 'check-field-notes-'));
  mkdirSync(join(dir, 'field-notes'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  return {
    write(path, content) {
      const target = join(dir, path);
      mkdirSync(dirname(target), { recursive: true });
      writeFileSync(target, content);
    },
    check() {
      return spawnSync(process.execPath, [script], { cwd: dir, encoding: 'utf8' });
    },
  };
}

test('accepts existing and nested notes without requiring body headings or field order', (t) => {
  const f = fixture(t);
  f.write('field-notes/one.md', note());
  f.write('field-notes/new-topic/two.md', note([...fields].reverse().join('\n\n')));
  f.write('field-notes/README.md', '# Contribution guidance');
  f.write('field-notes/new-topic/AGENTS.md', '# Agent guidance');
  f.write('concepts/other.md', '# Outside the field-note scope');
  const result = f.check();
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /All 2 field note/);
});

test('accepts wrapped values, extra metadata, and CRLF line endings', (t) => {
  const f = fixture(t);
  const header = fields.map((field) => field.replace(/:\*\* /, ':**\n')).join('\n\n');
  f.write('field-notes/one.md', note(`${header}\n\n**Upstream snapshot:** A pinned commit`).replaceAll('\n', '\r\n'));
  assert.equal(f.check().status, 0);
});

for (const field of fields) {
  const label = field.match(/^\*\*([^*]+):/)[1];
  test(`rejects a missing ${label} field`, (t) => {
    const f = fixture(t);
    f.write('field-notes/one.md', note(fields.filter((item) => item !== field).join('\n\n')));
    const result = f.check();
    assert.equal(result.status, 1);
    assert(result.stderr.includes(`field-notes/one.md: missing **${label}:**`));
  });
}

test('rejects empty and repeated fields with actionable diagnostics', (t) => {
  const f = fixture(t);
  f.write('field-notes/empty.md', note(fields.map((field) => field.startsWith('**Evidence basis:')
    ? '**Evidence basis:**   ' : field).join('\n\n')));
  f.write('field-notes/repeated.md', note([...fields, fields[0]].join('\n\n')));
  const result = f.check();
  assert.equal(result.status, 1);
  assert.match(result.stderr, /empty\.md: empty \*\*Evidence basis:\*\*/);
  assert.match(result.stderr, /repeated\.md: repeated \*\*Contributor:\*\*/);
});

test('examples, comments, and body fields cannot stand in for the metadata header', (t) => {
  const f = fixture(t);
  f.write('field-notes/backticks.md', note(`\`\`\`markdown\n${fields.join('\n\n')}\n\`\`\``));
  f.write('field-notes/tildes.md', note(`~~~~markdown\n${fields.join('\n\n')}\n~~~~`));
  f.write('field-notes/comment.md', note(`<!--\n${fields.join('\n\n')}\n-->`));
  f.write('field-notes/body.md', `# A case\n\n## Details\n\n${fields.join('\n\n')}`);
  const result = f.check();
  assert.equal(result.status, 1);
  for (const name of ['backticks', 'tildes', 'comment', 'body']) {
    assert(result.stderr.includes(`${name}.md: missing **Contributor:**`));
  }
});

test('skips translations, whose metadata labels are translated', (t) => {
  const f = fixture(t);
  f.write('field-notes/one.md', note());
  f.write('field-notes/one.zh-TW.md', '# 一個案例\n\n**貢獻者：** [@example](https://github.com/example)\n\n## 標題\n');
  const result = f.check();
  assert.equal(result.status, 0, result.stderr);
  assert.match(result.stdout, /All 1 field note/);
});
