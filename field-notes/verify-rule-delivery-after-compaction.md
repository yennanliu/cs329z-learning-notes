# After compaction, don't assume the rules survived: verifying rule delivery fail-closed in an agent harness

**Contributor:** [@yichieh-lu](https://github.com/yichieh-lu)

**Source type:** Personal experience building the harness of a production data-analysis agent.

**Evidence basis:** My account of a harness I work on, which runs in production. Mechanisms are described in general terms; no code, prompts, transcripts, customer data, or system identifiers are included, so readers cannot verify these details. The one count (13 of 103 compacted threads in one week) was taken when we fixed the problem; it is not a rate measured for this note. The other observations are qualitative, and no controlled comparison was run.

**Course connections:** [Lecture 1: Agent memory](../lectures/01-introduction-to-agentic-systems.md#agent-memory) (the compression failure the lecturer describes); [Lecture 1: Challenges previewed by the course](../lectures/01-introduction-to-agentic-systems.md#challenges-previewed-by-the-course) (predictable failure modes, slide 62); [Lecture 6: Context management patterns](../lectures/06-agent-design-patterns-and-scaffolds.md#part-4-context-management-patterns-pdf-pages-55-75) (compaction, PDF page 65); [Agent harness design](../concepts/agent-harness-design.md); [Compaction](../GLOSSARY.md#compaction)

## Case and context

### The setup

I work on the harness for an agent that answers data questions by writing and running SQL against a customer's database. Each project has two kinds of instructions the agent must not lose:

- **Rules that must apply on every turn.** Project-specific rules written by the customer, such as how a metric is defined or which table to use for a concept. A query that ignores one of them can still run and return numbers that look plausible.
- **A reference document for writing queries.** Dialect notes and correction rules. The agent must read it before its first query in a conversation.

Long conversations are compacted: older history is replaced with a summary so the conversation can continue. Nothing guarantees that a rule present before compaction is still in the model's input after it.

### The question

Lecture 1 includes an example of exactly this failure: an email agent dropped "confirm before you act" while compressing its memory and kept deleting messages. Two ways to respond are to remind the agent to re-read its rules after compaction, or to have the harness check that the rules actually reached the model before letting a tool call run. We moved from the first to the second. This note describes what the check looks like, what it caught, and what it costs.

## Approach and evidence

### How the delivery check works

The harness can see each request it sends to the model. For each request, it records which of the required rules appear in it, and links that record to the tool calls in the model's response. Before a query or shell command runs, a gate looks up the record for that tool call:

- **All required rules were in the request:** the call runs.
- **Some rules were missing:** the call does not run. The denial says how many rules were missing and contains their full text, then tells the model to check the call against them and make it again.
- **No record is available** (for example, the rule files cannot be read): every query and shell command is blocked. The denial says this is a fault the session cannot fix, tells the model not to retry, and asks it to tell the user why it cannot run queries. The denial does not end the turn; it only asks the model to stop. Whether the turn ends with that report depends on the model and on the end-of-turn checks described below. There is no exemption for this case, but each of those checks can block a stop only once or a few times per turn, so they can delay the report but cannot keep the turn open.

A rule counts only when its complete current text is in the request: in the system prompt, in the result of reading the rule's file, or in a denial. Text the model wrote itself does not count, and neither does a compaction summary that restates a rule.

The check is on the request that produced the tool call, so it does not depend on knowing what compaction kept or dropped.

The reference document has a separate, softer gate: queries are blocked until the document has been read in the conversation, and again after compaction. Unlike the rule check, it gives up after a few denials in one turn and lets the query run with a warning.

### An illustrative retry trace

This trace is constructed to show how the check behaves; it is not copied from a log. Suppose a project has three required rules. R1 and R2 are in the system prompt, which compaction does not change. R3 reached the model only because the agent read its file earlier in the conversation.

```text
1. Compaction runs; the summary does not keep R3's text.
2. Model calls query Q.  Request carries R1, R2      -> denied; the denial carries R3's full text
3. Model calls Q again.  Request carries R1, R2, R3  -> passes the rule check

If compaction runs again between steps 2 and 3 and the summary drops the denial:
3'. Model calls Q again. Request carries R1, R2      -> denied again; the denial carries R3 again
4'. Model calls Q again. Request carries R1, R2, R3  -> passes the rule check
```

Passing the rule check does not by itself mean Q runs: the separate reference-document gate also applies, and compaction resets it. The trace shows only the rule check.

The rule check itself has no retry limit: a call passes only when the request behind it carries every required rule. What keeps step 3' from repeating is that compaction runs only when the context is nearly full. Right after a compaction there is room again, so the next denial normally stays in the conversation and the retry after it passes.

### What we observed

- **An unclear denial caused a retry loop.** An earlier version of the "no record" denial said only that delivery was unavailable. Nothing the model could do would fix that, so it kept retrying until the turn ran out and then failed with a generic error. The user could not tell an outage from an answer. The current wording names the cause and the one useful next step. After the change, we saw sessions that hit this fault end with the model telling the user that queries were unavailable and why.
- **Asking the model to re-read made things worse.** An earlier version of the "rules missing" denial told the model to re-read the missing rules itself. The model then re-read rules whose text it already had, and that extra reading could fill enough of the context to trigger compaction, which is the event the check exists to survive. The denial now carries the full text of the missing rules instead.
- **Compaction broke our own guards.** Other checks run when the agent tries to end its turn; for example, an analysis turn must not end in plain text before it has produced its result. These checks look back through the conversation for the start of the current turn. The compaction summary is stored as a user message, and the checks read it as a new human turn. This reset their per-turn state in the middle of a turn, so they forgot the analysis the turn had started and let it end in plain text. This happened in 13 of 103 compacted threads in one week. The fix was to skip messages marked as generated by the system when looking for the last human turn.

## Lessons and trade-offs

**1. Check what the model received, not what the conversation should contain.** After compaction, the harness cannot easily tell which rules the summary kept. The delivery check avoids that question: it inspects the request behind each tool call. In the terms of [written-rules-broken-again](written-rules-broken-again.md), this moves the rule from "the program reminds" to "the program blocks until evidence exists." That note describes a compaction reminder that listed less than the rule asked for, and an agent that did what the reminder listed and stopped. A check on the actual request does not depend on the reminder's wording being complete.

**2. A denial should contain the fix, or say that there is none.** The two failure messages above go in opposite directions. When the model can fix the problem (rules missing), the denial gives it the rules directly; asking it to re-read them led to extra reading that could itself trigger compaction. When the model cannot fix the problem (no record), the denial tells it to stop and tell the user. The bare "unavailable" message did neither, and the model's reasonable response, retrying, spent the turn. My reading is that the wording of a fail-closed denial decides whether the failure is legible and recoverable, the two properties in Lecture 1's "predictable failure modes."

**3. Compaction can break the guards, not only the rules.** I expected compaction to drop rules. I did not expect it to change how the harness read its own conversation history. The checks that end a turn depended on finding the turn's start, and compaction added an entry that looked like one. This matches lesson 3 of [written-rules-broken-again](written-rules-broken-again.md): moving a rule into a guard adds a second thing that can be wrong. Here the second thing was the guard's assumption about the transcript's shape.

**4. The design rule is "no query without the required rules," and failing closed is its cost.** The gate was first built because rules could be dropped silently by size limits on the prompt; compaction is another way to lose them, and the same check covers both. The principle behind it has two parts: a query must not run unless the required rules reached the model, and "a rule is missing" must never look the same as "we could not check." The second part is why a missing record blocks everything instead of counting as "no rules." From the user's side, a silently dropped rule looks as if they saved a definition and the answer ignored it: a plausible answer with no warning. [fail-closed-memory-critic](fail-closed-memory-critic.md) makes a similar argument for memory writes; that note gates what is written into memory, and this one gates whether the agent may act on what it was given. The cost is real: when no record can be built, every query fails even if the rules are in the model's input, and no number of retries lets a call through. I have not measured how often the gate blocks a query that would have been correct.

## Course connections

These connections are my reading, not claims the course makes.

- **Memory faithfulness.** In Lecture 1 the lecturer attributes the email-deletion incident to the compression stage: the model kept what it judged important, and "confirm before you do action" was not kept ([lecture video, 52:30](https://youtu.be/DGI4vucR71w?t=3150)). Her conclusion is that a critical design question is how to make sure memory is faithful. This case is one answer for one kind of content: for rules that must not be lost, do not rely on compression to keep them, and check their presence before each action that depends on them.
- **Predictable failure modes.** Lecture 1 lists consistency, robustness, and predictable failure modes as parts of reliability ([slide 62](https://web.stanford.edu/class/cs329z/slides/lecture01.pdf#page=62)). Lesson 2 is about the third: the same fault, a missing delivery record, was an unpredictable retry loop with one denial message and a reported, recoverable stop with another.
- **Compaction as a context pattern.** Lecture 6 notes that compaction depends on the summary retaining the facts and constraints needed for future decisions ([PDF page 65](https://web.stanford.edu/class/cs329z/slides/lecture06.pdf#page=65)). This case adds that a harness which reads the conversation history also depends on what the summary looks like, not only on what it says.
- **Who decides.** [Agent harness design](../concepts/agent-harness-design.md) lists permissions, "which requested actions may actually execute," as one of the harness's choices. This gate is such a choice: whether a query may run is decided by the harness, not by the model. The model still decides what to query and how to use the rules.

## Limits and open questions

### Evidence boundary

- One harness and one product, described by someone who works on it. No experiment was run for this note.
- The 13-of-103 count covers one week. I have no count for how often rules were missing before the delivery check existed, or how often the check denies a call today.
- The retry loop and the re-reading behavior are qualitative observations, not measurements.
- The code, transcripts, and logs are private.

### Open questions

- How often does the gate block a query that would have been correct? The cost of failing closed is not measured.
- How often would compaction alone have dropped a rule without the gate? I have no control.
- Does this transfer to harnesses that cannot see the model request, for example when the model is called by a service the harness does not control? A check on the conversation history would then have to infer what the model received.
- The gate verifies delivery, not compliance. What would a per-call check for "the query followed the rule" look like, given that many rules need judgment rather than a pattern match?
