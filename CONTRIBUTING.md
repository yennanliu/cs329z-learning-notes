# Contributing

Thank you for helping other learners. You don't need to have taken CS 329Z or built a finished system to contribute. A partial result, a failed approach, or an open question can be as useful as a success.

## Ways to contribute

- **Fix something.** Report or fix a factual error, a broken link, or a section that no longer matches the course. Use the [issue forms](https://github.com/bohr109/cs329z-learning-notes/issues/new/choose) or open a pull request directly.
- **Share an experience.** Write a [field note](field-notes/README.md) about one decision, failure, investigation, or open question from a system you built or studied.
- **Explain an idea better.** Improve a lecture guide, add a clearer example, or write a [concept page](concepts/README.md) that connects ideas across lectures.
- **Improve a reading route.** Suggest a better order or a more useful case for a path in the [study guide](STUDY_GUIDE.md#maintaining-this-guide).

For anything larger than a small fix, consider opening an issue first so we can agree on where it belongs.

## Where things go

| You have… | Put it in | Guide |
| --- | --- | --- |
| A summary of a lecture, or a deep dive tied to one lecture | `lectures/` | [Lecture notes](lectures/README.md) |
| An explanation of a reusable idea across lectures | `concepts/` | [Concepts](concepts/README.md) |
| A real case: personal experience, an implementation study, or an experiment | `field-notes/` | [Field notes](field-notes/README.md) |
| A diagram | `resources/` | See [Figures and diagrams](#figures-and-diagrams) |

Link every new page from [INDEX.md](INDEX.md). The pull request check fails if a new note is missing from the index.

## Writing rules

- **Keep sources apart.** Separate what the course says, what a paper or article says, what you observed, and what you propose. Label your own examples and outside material in lecture guides as **Practical extension**.
- **Cite the course precisely.** Link the slide with its PDF page, for example `lecture07.pdf#page=16`, or the recording with a timestamp.
- **Keep caveats next to claims.** Say what your evidence shows and what it doesn't. Don't invent measurements to fill a section.
- **Remove sensitive details.** Leave out private code, credentials, customer data, and anything your employer or a client wouldn't want published. Anonymize where needed and label fictional examples.
- **No assignment solutions.** Don't post solutions to, or implementations of, CS 329Z homework or project assignments. The course's honor code applies to its students, and this wiki shouldn't help anyone break it.

## Figures and diagrams

- **Draw your own diagrams as SVG files** in `resources/`, in the folder for the lecture or topic. They should work in both light and dark mode and include a `<title>` and `<desc>` for screen readers.
- **Don't copy images from the course slides.** Link to the slide instead, or redraw the idea in your own figure and say what it was redrawn from.
- **Figures from papers or other sources** can be used only if their license allows it, such as CC BY, CC BY-SA, CC0, MIT, or Apache 2.0. Check the license on the source itself, for example on the paper's arXiv page. The caption must name the source, the authors, the license, and any changes, such as cropping.
- Give every image alt text that describes what it shows.

## Before opening a pull request

Run the same checks as CI:

```bash
node --test scripts/check-index.test.mjs
node scripts/check-index.mjs "$(git merge-base HEAD origin/main)"
node --test scripts/check-field-notes.test.mjs
node scripts/check-field-notes.mjs
python3 examples/react-trace/test_react_trace.py
python3 examples/first-agent/test_agent.py
```

If you change the website (`site/`, `mkdocs.yml`), CI also builds it and tests it in a browser, including accessibility checks in light and dark mode. To run these locally:

```bash
pip install -r site/requirements.txt && site/build.sh
SITE_DIR=_site python3 -m unittest discover -s site/tests
cd site/e2e && npm ci && npx playwright install chromium && npm test
```

Then fill in the pull request template. It asks what changed, which lecture or concept it connects to, and what evidence and checks support it. A pull request needs one approving review before it can be merged.

If you change `README.md`, update [`README.zh-TW.md`](README.zh-TW.md) to match, or say in the pull request that the translation needs an update.

## Your name and email in commits

Git records your author name and email in every commit, and they are public in the history. If you'd rather not show your email, set your commit email to GitHub's `noreply` address before committing. See [GitHub's guide](https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-email-preferences/setting-your-commit-email-address).

## License

By contributing, you agree that your contribution is licensed under [CC BY 4.0](LICENSE) for writing and diagrams, and the [MIT License](LICENSE-CODE) for code in `scripts/` and `examples/`. Material from elsewhere keeps its own license, as named in its caption or license file.

## Code of conduct

Everyone taking part in this project is expected to follow the [code of conduct](CODE_OF_CONDUCT.md).
