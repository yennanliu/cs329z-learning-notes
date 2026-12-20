# Roadmap: what to fix, improve, and add

A working list for maintainers and contributors. It was put together on 2026-12-20 from a build of `main`, the website's CI, and open proposals. Each item gives the evidence, a rough size (S: an hour or two, M: a day, L: several days), and a suggested approach. To take one, open an issue or a pull request that names it. When it is done, remove it from this page in that pull request.

## Fix: broken now

| Item | Evidence | Size | Suggested approach |
| --- | --- | --- | --- |
| **The website's address is out of date** | The site is served at `https://yennj12.js.org/cs329z-learning-notes/`; `yennanliu.github.io/cs329z-learning-notes/` answers with a redirect there. `site_url` in `mkdocs.yml` and the website links in both READMEs still use the old address, so the canonical links, sitemap and language alternates point to a redirect. | S | Set `site_url` to the served address and update the README links. |
| **Mermaid diagrams show as code on the website** | 12 English pages (and their translations) contain `mermaid` code blocks, which GitHub draws as diagrams. The site shows the diagram source as plain code, because `pymdownx.superfences` has no Mermaid fence configured. | S | Add the `mermaid` custom fence to `mkdocs.yml`, as Material for MkDocs documents. |
| **Some links work on GitHub but not on the website** | The build reports links to pages the site does not publish: `README.md` and `CONTRIBUTING.md` link to `README.zh-TW.md` (on the site, the Chinese home is `/zh-TW/`); `INDEX.md` and `STUDY_GUIDE.md` link to `AGENTS.md`, which is left out of the site; `README.md` links to the `examples` and `scripts` folders. | S–M | In `site/hooks.py`, point links to repository-only files and folders at their GitHub pages, and the README language link at the Chinese site. Add a site test that fails on an internal link that leads nowhere. |
| **No Chinese "page not found" page** | The build has `404.html` only in English. | S | Translate the 404 text through the theme's language settings or a `404.html` override. |
| **The site theme reaches end of life** | Every build warns that Material for MkDocs reaches end of life on May 5, 2027, with Zensical as its successor. | M | Try a build with Zensical before then. Check the custom home page, the language toggle, the i18n plugin and the tests. |

## Improve: works, could be better

### Translations

| Item | Evidence | Size | Suggested approach |
| --- | --- | --- | --- |
| **Native-speaker review** | The 181 zh-TW pages are machine translations, checked for structure and completeness, not for wording. | M–L | Start with the most-read pages: README, the study guide, the index and lectures 1–4. Send fixes as small pull requests. |
| **One word for each term** | Translators coined some terms differently on different pages, for example *artifact*, *oracle*, *provenance* and *session*. | M | Add a zh-TW term list to the repository and have `site/i18n.py check` report a known variant. |
| **Link text that matches the page it names** | A link to another page carries its own translation of that page's title, which can differ from the title the page itself uses. | M | Have `site/i18n.py` compare link text with the target page's zh-TW title and report or rewrite it. |
| **Keeping translations current** | When an English page changes, CI lists its translation as stale but nothing updates it. | M | A scheduled job that drafts updated translations of stale pages as a pull request for review, in the way [SnowInfo's evals workflow](https://github.com/yennanliu/SnowInfo/blob/main/.github/workflows/evals.yml) runs Claude Code in CI. It needs an API key secret. |
| **Bringing in upstream changes** | This repository is a fork of [bohr109/cs329z-learning-notes](https://github.com/bohr109/cs329z-learning-notes). Each merge from upstream makes changed pages stale and adds untranslated ones. | S | Write down the routine: merge upstream, run `python3 site/i18n.py status`, translate or update what it lists, then `anchors` and `stamp`. |

### Website

| Item | Evidence | Size | Suggested approach |
| --- | --- | --- | --- |
| **Page weight** | The search index is about 10 MB, because it covers both languages, and loads on the first search. Images are not lazy-loaded: none of the 9 figures in Lecture 18 does. The largest PNGs are 500–835 KB. | M | Add `loading="lazy"` to images in a hook, compress or convert the largest images, and measure whether a separate search index per language is smaller. |
| **Accessibility checks** | Nothing tests contrast, keyboard use or screen-reader labels. | M | Add Playwright smoke and accessibility (axe) tests in light and dark mode, on desktop and phone sizes, as [SnowInfo's CI](https://github.com/yennanliu/SnowInfo/blob/main/.github/workflows/ci.yml) does. |
| **Link previews** | Pages have no Open Graph tags, so a shared link shows no title card or image. | S | Enable Material's social cards, or add the tags in a template override. |
| **A link to the website on the website** | The README's "Read on the website" link also appears on the site's own home page, where it leads back to the same page. | S | Hide it on the site in the home template or the hook. |
| **Page freshness** | Pages do not show when they last changed. | S | Show the last git change date on each page with `mkdocs-git-revision-date-localized-plugin`. |

### Checks and CI

| Item | Evidence | Size | Suggested approach |
| --- | --- | --- | --- |
| **External links** | Nothing checks the many links to course slides, papers and repositories; course links can move after the term ends. | S–M | A weekly link check (for example lychee) that files or updates one issue, as [SnowInfo's check-links workflow](https://github.com/yennanliu/SnowInfo/blob/main/.github/workflows/check-links.yml) does. |
| **Reproducible builds** | `site/requirements.txt` pins MkDocs and the i18n plugin, but allows any Material 9.x release. | S | Pin every version, and let Dependabot propose updates. |

## Add: new

| Item | Evidence | Size | Suggested approach |
| --- | --- | --- | --- |
| **Lectures 14 and 16** | The wiki has guides for lectures 1–13, 15 and 17–19. | M–L | Check the [course schedule](https://cs329z.stanford.edu/) for these lectures. Add guides if there is material; otherwise say why in `lectures/README.md`. |
| **Open proposals** | Upstream has open proposals: [zh-TW subtitles for the lectures (#260)](https://github.com/bohr109/cs329z-learning-notes/issues/260), [a learning ladder by experience level (#148)](https://github.com/bohr109/cs329z-learning-notes/issues/148), [papers on token use (#149)](https://github.com/bohr109/cs329z-learning-notes/issues/149) and [visualizing the concepts (#27)](https://github.com/bohr109/cs329z-learning-notes/issues/27). | M–L | Coordinate with the upstream issue before starting, so work is not duplicated. |
| **Reading progress** | Readers cannot mark what they have read across 180 pages. | M | Keep a "read" mark per page in the browser (local storage), shown in the sidebar. No account needed. |
| **Related pages** | Field notes list their course connections in a metadata line, but the site does not show the reverse: which field notes connect to a lecture or concept. | M | Build "Related field notes" cards for lectures and concepts from the field notes' **Course connections** lines. |
| **Print and PDF** | Long lecture guides are hard to read offline. | M | A print stylesheet, or a PDF build of each lecture guide. |
| **What's new** | Returning readers cannot see which pages changed. | S–M | A generated page listing recently added and updated pages from git history. |
