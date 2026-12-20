# Maintaining this fork

This repository is a fork of [bohr109/cs329z-learning-notes](https://github.com/bohr109/cs329z-learning-notes) (*upstream*) that adds the website and its Traditional Chinese (zh-TW) translation. This page lists the routines that keep it working.

## Bring in upstream changes

New pages and edits arrive upstream first. To merge them:

```bash
git remote add bohr109 https://github.com/bohr109/cs329z-learning-notes.git   # once
git fetch bohr109
git switch -c sync/upstream-$(date +%Y-%m-%d) origin/main
git merge bohr109/main
python3 site/i18n.py status
```

`status` lists what the merge left for translation:

- **untranslated:** new English pages. The site shows them in English under `/zh-TW/` until they are translated, so the merge can go ahead without them. Translate them with [the brief](translation-brief.md) (start the file with `<!-- translated-from: path/name.md @ unknown -->`), then run `anchors`, `link-titles`, `check` and `stamp` on each.
- **stale:** pages whose English changed. Update them by hand with the same brief, or leave them for the weekly [translation update](workflows/update-translations.yml).

A merge conflict in a `.zh-TW.md` file cannot come from upstream, which has none. Conflicts in `README.md`, `INDEX.md` or `mkdocs.yml` mean both sides changed the page: keep both changes.

Open the pull request. CI builds the site and runs its tests; stale and untranslated pages appear in the run summary but do not fail it.

## Weekly jobs

| Workflow | What it does | What to do |
| --- | --- | --- |
| [Check links](workflows/check-links.yml), Mondays | Checks the external links in the English pages and files or updates the issue "Broken external links". | Fix or replace each link in the English page and its translation, then close the issue. Upstream pages are better fixed upstream. |
| [Update translations](workflows/update-translations.yml), Wednesdays | Drafts updates of up to 8 stale translations with Claude Code and opens one pull request. Needs the `ANTHROPIC_API_KEY` secret. | Review the wording. Close and reopen the pull request to run CI, since a pull request opened by a workflow does not start it. |
| [Dependabot](dependabot.yml) | Proposes updates of the pinned Python and npm packages and of the workflows' actions. | Merge when CI passes. For a new Material for MkDocs release, look at the site's preview first. |

## Translation terms

[`site/terms.zh-TW.json`](../site/terms.zh-TW.json) lists the Chinese chosen for recurring terms, and `python3 site/i18n.py check` reports the variants it lists. To change a choice, change the term list and the pages in one pull request.
