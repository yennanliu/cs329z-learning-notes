import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import test from 'node:test';

const script = fileURLToPath(new URL('./check-index.mjs', import.meta.url));

test('new notes in existing or new folders need an INDEX.md link', () => {
  const dir = mkdtempSync(join(tmpdir(), 'check-index-'));
  const git = (...args) => execFileSync('git', args, { cwd: dir, encoding: 'utf8' }).trim();

  try {
    git('init', '-q');
    git('config', 'user.name', 'Index Check');
    git('config', 'user.email', 'index-check@example.invalid');
    writeFileSync(join(dir, 'INDEX.md'), '# Index\n');
    git('add', 'INDEX.md');
    git('commit', '-qm', 'Initial index');
    const base = git('rev-parse', 'HEAD');

    mkdirSync(join(dir, 'concepts'));
    writeFileSync(join(dir, 'concepts', 'new-note.md'), '# New note\n');
    mkdirSync(join(dir, 'projects'));
    writeFileSync(join(dir, 'projects', 'new-project.md'), '# New project\n');
    writeFileSync(join(dir, 'README.md'), '# Repository readme\n');
    writeFileSync(join(dir, 'README.zh-TW.md'), '# Translated readme\n');
    writeFileSync(join(dir, 'CONTRIBUTING.md'), '# Contributing\n');
    writeFileSync(join(dir, 'CODE_OF_CONDUCT.md'), '# Code of conduct\n');
    git('add', 'concepts/new-note.md', 'projects/new-project.md', 'README.md',
      'README.zh-TW.md', 'CONTRIBUTING.md', 'CODE_OF_CONDUCT.md');
    git('commit', '-qm', 'Add notes and readme');

    const check = () => spawnSync(process.execPath, [script, base], {
      cwd: dir,
      encoding: 'utf8',
    });
    const missing = check();
    assert.equal(missing.status, 1);
    assert.match(missing.stderr, /concepts\/new-note\.md/);
    assert.match(missing.stderr, /projects\/new-project\.md/);
    assert.doesNotMatch(missing.stderr, /README/);
    assert.doesNotMatch(missing.stderr, /CONTRIBUTING\.md/);
    assert.doesNotMatch(missing.stderr, /CODE_OF_CONDUCT\.md/);

    writeFileSync(join(dir, 'INDEX.md'), [
      '[New note](concepts/new-note.md)',
      '[New project](projects/new-project.md)',
      '',
    ].join('\n'));
    const linked = check();
    assert.equal(linked.status, 0, linked.stderr);
    assert.match(linked.stdout, /All 2 new note/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test('a translation needs no INDEX.md link when its English page exists', () => {
  const dir = mkdtempSync(join(tmpdir(), 'check-index-'));
  const git = (...args) => execFileSync('git', args, { cwd: dir, encoding: 'utf8' }).trim();

  try {
    git('init', '-q');
    git('config', 'user.name', 'Index Check');
    git('config', 'user.email', 'index-check@example.invalid');
    mkdirSync(join(dir, 'concepts'));
    writeFileSync(join(dir, 'concepts', 'old-note.md'), '# Old note\n');
    writeFileSync(join(dir, 'INDEX.md'), '[Old note](concepts/old-note.md)\n');
    git('add', '.');
    git('commit', '-qm', 'Initial index');
    const base = git('rev-parse', 'HEAD');

    writeFileSync(join(dir, 'concepts', 'old-note.zh-TW.md'), '# 舊筆記\n');
    writeFileSync(join(dir, 'concepts', 'orphan.zh-TW.md'), '# 沒有英文版\n');
    git('add', '.');
    git('commit', '-qm', 'Add translations');

    const result = spawnSync(process.execPath, [script, base], { cwd: dir, encoding: 'utf8' });
    assert.equal(result.status, 1);
    assert.match(result.stderr, /concepts\/orphan\.zh-TW\.md/);
    assert.doesNotMatch(result.stderr, /old-note\.zh-TW\.md/);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});
