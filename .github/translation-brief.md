# Brief: update stale Traditional Chinese (zh-TW) translations

This is the brief for the scheduled workflow `update-translations.yml`, which gives it to Claude Code. A person updating a translation by hand can follow it too.

The repository is an unofficial community wiki for Stanford CS 329Z (AI agents), published as a website with an English / 繁體中文 switch. Each English page `path/name.md` has a translation `path/name.zh-TW.md`. A translation is *stale* when its English page changed after it was translated. Your job: bring each stale translation you are given up to date with its English page.

## What to change

1. The translation's first line names the English version it was made from:
   `<!-- translated-from: path/name.md @ OLD -->`. OLD is a git blob id. See what changed in English with `git diff OLD NEW -- `, where NEW is `git hash-object path/name.md`. If OLD is `unknown`, compare the whole page.
2. Change the translation only where the English changed: translate added text, remove removed text, and revise changed text. Leave the rest as it is, even where you would have worded it differently. A reviewer reads the diff.
3. Edit only the `.zh-TW.md` files you were given. Do not change English pages or anything else.

## Rules a script checks

`python3 site/i18n.py check FILE` must report 0 problems before you finish.

- **Headings:** one translated heading for each English heading, at the same level and in the same order.
- **Link and image targets:** every `](target)` is byte-identical to the English one, including relative paths to English `.md` files and `#anchors`. Translate only the link text.
- **Link text naming a page:** where the English link text is the linked page's title, use the title of that page's translation (`python3 site/i18n.py link-titles FILE` does this).
- **Terms:** use the Chinese in `site/terms.zh-TW.json`; `python3 site/i18n.py terms` lists it.
- Code, commands, file names, URLs, math, HTML and names (people, papers, products, models, benchmarks) stay as in English. So does text a reader is meant to paste verbatim, such as study prompts in blockquotes.

## Style

- Natural Taiwanese written Chinese (繁體中文，台灣用語), clear and direct, not word-for-word. Full-width punctuation（，。：；？！「」）, and a half-width space between Chinese and Latin letters or digits: `AI 代理人`, `第 4 講`.
- On a page's first use of a key term, give the English in parentheses: 上下文工程（context engineering）.
- Keep every hedge, number and attribution: who observed or claimed what, what is the course's claim and what is a contributor's experience. Never make a hedged statement sound certain, and never add content.
- Match the tone of the rest of the translation and of `README.zh-TW.md`.

## Finish each page

From the repository root:

```bash
python3 site/i18n.py anchors path/name.zh-TW.md      # heading anchors, bold spacing
python3 site/i18n.py link-titles path/name.zh-TW.md
python3 site/i18n.py check path/name.zh-TW.md        # must report 0 problems
python3 site/i18n.py stamp path/name.zh-TW.md        # mark it as up to date
```

Stamp a page only when it is fully updated and `check` passes. If you could not finish a page, leave it unstamped, so it stays on the stale list, and say why in your final message.
