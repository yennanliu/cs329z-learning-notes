#!/usr/bin/env bash
# Build the wiki into a static site with MkDocs (used by .github/workflows/deploy-pages.yml).
#   site/build.sh          build into _site/
#   site/build.sh serve    preview at http://127.0.0.1:8000
#
# MkDocs refuses a docs_dir that contains its own config, so the pages are
# copied into .site-docs/ first. The navigation is generated from the files
# present, so a new note shows up without editing mkdocs.yml; page titles come
# from each page's first heading.
set -euo pipefail
cd "$(dirname "$0")/.."

docs=.site-docs
rm -rf "$docs"
mkdir -p "$docs/javascripts"

# Top-level pages, minus instructions for coding agents.
for f in *.md; do
  case "$f" in AGENTS.md|CLAUDE.md) ;; *) cp "$f" "$docs/" ;; esac
done
cp LICENSE LICENSE-CODE "$docs/" 2>/dev/null || true
cp -R lectures concepts field-notes examples resources "$docs/"
cp site/mathjax.js site/reader.js "$docs/javascripts/"
mkdir -p "$docs/assets" "$docs/stylesheets"
cp site/assets/* "$docs/assets/"
cp site/stylesheets/* "$docs/stylesheets/"
find "$docs" -name '__pycache__' -prune -exec rm -rf {} +
# The "What's new" page, from git history (site/whats_new.py).
"${PYTHON:-python3}" site/whats_new.py "$docs"

# Navigation lists the English pages; the i18n plugin swaps in each page's
# .zh-TW.md translation for the Chinese site.
# A section: the folder's README first, then its pages in file-name order
# (lectures sort by their number prefix).
section() {
  local title=$1 dir=$2
  echo "  - $title:"
  [ -f "$docs/$dir/README.md" ] && echo "      - $dir/README.md"
  find "$docs/$dir" -maxdepth 1 -name '*.md' ! -name 'README*.md' ! -name '*.zh-TW.md' | sed "s|^$docs/||" | LC_ALL=C sort | sed 's/^/      - /'
}

top() { [ -f "$docs/$1" ] && echo "      - $1"; return 0; }

{
  echo "INHERIT: mkdocs.yml"
  echo "nav:"
  echo "  - Home: README.md"
  echo "  - Start here:"
  for f in STUDY_GUIDE.md INDEX.md WHATS_NEW.md LEARN_WITH_AGENT.md GLOSSARY.md CONTRIBUTING.md ROADMAP.md; do top "$f"; done
  section Lectures lectures
  section Concepts concepts
  section "Field notes" field-notes
  echo "  - Examples:"
  [ -f "$docs/examples/README.md" ] && echo "      - examples/README.md"
  find "$docs/examples" -mindepth 2 -maxdepth 2 -name README.md | sed "s|^$docs/||" | LC_ALL=C sort | sed 's/^/      - /'
} > .site-mkdocs.yml

if [ "${1:-build}" = serve ]; then
  mkdocs serve -f .site-mkdocs.yml
else
  mkdocs build -f .site-mkdocs.yml
fi
