# CS 329Z Learning Wiki

**English** · [繁體中文](README.zh-TW.md) · [Read on the website](https://yennanliu.github.io/cs329z-learning-notes/)

[![Content license: CC BY 4.0](https://img.shields.io/badge/content-CC%20BY%204.0-lightgrey.svg)](LICENSE) [![Code license: MIT](https://img.shields.io/badge/code-MIT-blue.svg)](LICENSE-CODE)

An unofficial community wiki for Stanford's CS 329Z, a course on AI agents. It has **17 lecture guides** and **60+ field notes** on how to build, test, and debug agents.

**New to AI agents?** You don't need to be enrolled in the course or to have built an agent. Knowing what an API is helps. Pick the row that fits you:

| You are… | Start here |
| --- | --- |
| New to agents | [Start with one agent loop](#start-with-one-agent-loop), then the [first reading route](STUDY_GUIDE.md#understand-how-agents-work) |
| Building or debugging an agent | The [question](STUDY_GUIDE.md#answer-a-specific-question) closest to your problem, such as [when to stop](STUDY_GUIDE.md#stopping-and-completion) |
| Following the course | [All lecture guides in course order](INDEX.md#lectures) |

Prefer to be guided? [Study with an AI assistant](#use-ai-to-study-this-lesson) using the prompts in this wiki.

![CS 329Z at a glance: foundations (1–2), building agents (3–8), data and optimization (9–12), evaluation and safety (13, 15, 17), and coding and proactive agents (18–19). Numbers refer to lecture guides.](resources/cs329z-course-map.svg)

[All lecture guides in course order](INDEX.md#lectures) · [What to read next](STUDY_GUIDE.md)

<a id="start-here"></a>
<a id="bring-your-question-to-an-agent"></a>

## Start with one agent loop

Read the agent loop in Lecture 1, then answer this: **When a tool returns new information, who decides what happens next? Which steps could your code handle on its own?**

**[Read the agent loop in Lecture 1](lectures/01-introduction-to-agentic-systems.md#the-agent-loop-and-its-components)**

Then watch one run. In [your first agent loop](examples/first-agent/README.md), a small model on your own computer calls two tools. Its recorded run shows the program rejecting the same bad call four times before the model gets it right. You can read the recording without installing anything.

### Use AI to study this lesson

Open this repo in an assistant that can read its files, and paste this prompt:

> Read the agent loop section in lectures/01-introduction-to-agentic-systems.md with me. Ask what I already know, walk me through one example, then ask who decides the next step after a tool returns. Let me answer before giving feedback, and cite the section you read.

For prompts that work with any lecture, topic, or field note, see the [AI study guide](LEARN_WITH_AGENT.md).

<a id="what-a-study-conversation-can-look-like"></a>

<details>
<summary>See what a study conversation can look like</summary>

![An example study session starts with when an agent should stop, reads the course distinction between a cap and a completion check, compares a research-agent case, then asks what your own agent should report at the cap.](resources/wiki-ai-study-session.svg)

**You:** When should an agent stop?

**Assistant:** A round limit ends the attempt. A completion check tells you whether the task met its criteria. In the Gemini LangGraph research loop, code caps the number of iterations. The model judges whether the evidence is sufficient. The cap can end the search while evidence is still missing. [Lecture 6: STORM and conversation limits](lectures/06-agent-design-patterns-and-scaffolds.md#storm-several-patterns-in-one-system) · [Gemini LangGraph field note](field-notes/gemini-langgraph-research-agent.md#what-the-code-does)

**Now try it:** Your agent reaches its search limit and still lacks a source for one key claim. What should it report to the user?

</details>

<a id="from-the-field"></a>

## From the field: The video check passed. Why did playback show the wrong clip?

An AI-assisted video editing workflow checked the planned cuts, but the saved project pointed to a different part of the recording. The contributor then read back the saved timeline to check the source ranges, and watched the final video before accepting it.

**Try it on your own work:** What plays the role of the saved timeline in your system? Which check would show whether the user got what they asked for?

[Read the field note](field-notes/agent-video-artifact-validation.md#the-transferable-distinction) · [More on checking outcomes](STUDY_GUIDE.md#successful-calls-and-wrong-outcomes)

## Choose what to learn next

- [How does an agent know when to stop?](STUDY_GUIDE.md#stopping-and-completion)
- [Which steps should code control, and which should the model decide?](STUDY_GUIDE.md#workflow-or-model-decision)
- [How do I verify that the agent actually finished?](STUDY_GUIDE.md#successful-calls-and-wrong-outcomes)

Each question in the [study guide](STUDY_GUIDE.md#answer-a-specific-question) comes with a course idea, real cases, and an exercise for your own work.

<a id="inside-the-notebook"></a>

## How the wiki fits together

![A possible reading path: lectures explain the course, concepts explain reusable ideas, field notes examine implementation evidence, and you apply the questions to your own project.](resources/wiki-learning-map.svg)

Browse the [full index](INDEX.md) for [concepts](INDEX.md#concepts) and [field notes](INDEX.md#field-notes), or look up a term in the [glossary](GLOSSARY.md). To run an agent yourself, try [your first agent loop](examples/first-agent/README.md); it needs no Python packages. The [scripted ReAct illustration](examples/react-trace/README.md) shows the same steps with fixed rules instead of a model.

These are unofficial community notes, not affiliated with Stanford. Lecture guides link to the course material, and the notes label anything that goes beyond it, such as practical extensions and contributors' own observations. The [official CS 329Z site](https://cs329z.stanford.edu/) has the slides and schedule, and Stanford Online's [CS 329Z lecture playlist](https://www.youtube.com/playlist?list=PLPRcF5HR02_U) has the recordings.

## Contribute your experience

Share one decision, failure, investigation, or open question from a system you built or studied. Partial results and failed approaches are welcome. Say what happened, what you observed, how it connects to the course, and what is still uncertain. Remove sensitive details.

Open an issue to discuss an idea, or read [how to contribute](CONTRIBUTING.md) and the [field-note guide](field-notes/README.md) to open a pull request. Each note credits its contributors. Corrections, clearer examples, and better reading routes are welcome too.

See the guides for [lectures](lectures/README.md), [concepts](concepts/README.md), and [field notes](field-notes/README.md). Link new pages from [INDEX.md](INDEX.md).

## License

The writing and the diagrams drawn for this wiki are licensed under [CC BY 4.0](LICENSE): you can share and adapt them if you credit the source. The code in [`scripts/`](scripts) and [`examples/`](examples) is under the [MIT License](LICENSE-CODE). By contributing, you agree to license your contribution the same way.

Some files come from elsewhere and keep their own licenses:

- **Figures reproduced from papers and other sources** keep the license named in their caption, such as CC BY 4.0, CC BY-SA 4.0, CC0, MIT, or Apache 2.0. Where a folder has its own license file, as in [`resources/privacylens/`](resources/privacylens/LICENSE), [`resources/toolbench/`](resources/toolbench/LICENSE), and [`resources/lecture-19/`](resources/lecture-19/proactivebench-LICENSE), that file applies.
- **The DejaVu fonts** in [`examples/react-trace/fonts/`](examples/react-trace/fonts/COPYRIGHT) keep their own license.
- **The CS 329Z course materials** that the notes link to, such as slides and recordings, belong to their owners and are not covered by these licenses.
