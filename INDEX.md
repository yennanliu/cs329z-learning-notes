# Notes index

Start with a lecture to follow the course, or scan the concepts and field notes for a specific question. Open related pages as needed instead of loading the whole collection at once. The [official CS 329Z site](https://cs329z.stanford.edu/) remains the source for slides and schedule updates, and Stanford Online's [CS 329Z lecture playlist](https://www.youtube.com/playlist?list=PLPRcF5HR02_U) collects the recordings. Lecture guides link their recordings where available.

## Lectures

- [Lecture 1: Introduction to agentic systems](lectures/01-introduction-to-agentic-systems.md) (20 min) - agent loops, ReAct, memory, tools, compound systems, and course challenges.
- [Lecture 1 companion: History of agents](lectures/01a-history-of-agents.md) (5 min) - early agent definitions, task negotiation, and the Society of Mind.
- [Lecture 1 companion: Reflection and multi-agent coordination](lectures/01b-reflection-and-multi-agent-coordination.md) (10 min) - Reflexion, multi-agent debate, and orchestrators on slides 39-43.
- [Lecture 1 companion: Workflow and agent examples](lectures/01c-workflow-and-agent-examples.md) (10 min) - Agentless, SWE-agent, and AlphaCode 2 from slide 56: who decides the steps, and what each paper reports.
- [Lecture 1 companion: Adversarial pop-ups and action validation](lectures/01d-adversarial-popups-and-action-validation.md) (10 min) - reading guide and evaluation concepts for the paper behind slide 66.
- [Lecture 1 companion: PrivacyLens](lectures/01e-privacylens.md) (15 min) - the paper behind slide 67: how it builds privacy test cases, and why models that answer correctly when asked whether sharing is acceptable still leak when they act.
- [Lecture 1 companion: The Mom Test, question framing, and LLM sycophancy](lectures/01f-sycophancy-and-question-framing.md) (5 min) - prompting examples, measured reductions in expressed sycophancy, and the risk of changing the original task.
- [Lecture 2: LLMs for Builders](lectures/02-llms-for-builders.md) (30 min) - language-model basics, architecture, training, decoding, inference, and agents.
- [Lecture 2 companion: From input tokens to the next token](lectures/02a-transformer-worked-example.md) (5 min) - a worked example of embeddings, attention, next-token prediction, and KV-cache reuse.
- [Lecture 2 companion: LLM inference and training dry run](lectures/02b-inference-and-training-dry-run.md) (15 min) - a worked example of token selection, temperature, causal masking, and two rounds of backpropagation and weight updates.
- [Lecture 3: RAG + Agents](lectures/03-rag-and-agents.md) (30 min) - RAG pipelines, indexing, retrieval, ranking, agentic search, and failure modes.
- [Lecture 3 companion: Marginalizing over retrieved passages](lectures/03a-rag-marginalization.md) (5 min) - how the negative marginal log-likelihood trains a retriever without passage labels, and what a single-prompt design gives up, on PDF pages 16-17.
- [Lecture 3 companion: Indexing](lectures/03b-indexing.md) (5 min) - chunks, contextual retrieval, index structures, and PDF pages 24-35.
- [Lecture 4: Tool Use](lectures/04-tool-use.md) (30 min) - tool learning, selection, interfaces, MCP, and evaluation.
- [Lecture 4 companion: τ²-Bench and dual control](lectures/04a-tau2-bench-dual-control.md) (5 min) - how tool-using users change the evaluation problem, and how ablations separate reasoning from coordination.
- [Lecture 5: Frameworks and Orchestration](lectures/05-frameworks-and-orchestration.md) (30 min) - DSPy, LangGraph, harnesses, durable execution, telemetry, and evaluation.
- [Lecture 6: Agent Design Patterns and Scaffolds](lectures/06-agent-design-patterns-and-scaffolds.md) (30 min) - workflows versus agents, reasoning and acting, context management, and Pi.
- [Lecture 7: Agent Memory Architectures](lectures/07-agent-memory-architectures.md) (65 min) - memory motivation, types, architectures, evaluation, and challenges in retention, trust, privacy, and appropriate use.
- [Lecture 8: Multi-Agent Systems](lectures/08-multi-agent-systems.md) (50 min) - architectures, orchestration, communication, A2A, ledgers, G-Memory, workspace isolation, coordination patterns, failure taxonomies, and the compiler-building engineering-swarm case study.
- [Lecture 9: Optimization](lectures/09-optimization.md) (50 min) - optimization conditions, few-shot and reflective prompt search, SFT, PPO/GRPO, on-policy distillation, agent-driven experiments, and choosing or combining strategies.
- [Lecture 10: Evaluating Agents with Terminal-Bench and Harbor](lectures/10-evaluating-agents-terminal-bench-and-harbor.md) (45 min) - deductive versus inductive development, evals as the source of truth, an example Terminal-Bench task, agent-evaluation vocabulary, the task folder format, writing instructions and verifiers, environment design, reward-hacking defenses, rollout infrastructure, task QA, CI/CD, versioning, and per-trial receipts.
- [Lecture 11: What Data Do Agents Need?](lectures/11-what-data-do-agents-need.md) (50 min) - trajectories, demonstrations, mined and synthetic data, verifiable tasks, user/environment simulation, reward hacking, memorization, harness overfitting, and training dynamics.
- [Lecture 12: Data Selection & Quality](lectures/12-data-selection-and-quality.md) (35 min) - task validity and difficulty, trajectory selection, labeled failures, curation versus scale, recovery behavior, data diversity, and a selection checklist.
- [Lecture 13: Evaluation Fundamentals & Benchmark Design](lectures/13-evaluation-fundamentals-and-benchmark-design.md) (35 min) - benchmark basics, task/environment/verifier design, evaluation protocols, case studies, benchmark quality and lifecycle, reproducibility, uncertainty, cost, and honest reporting.
- [Lecture 15: LLM-as-Judge & Evaluation Infrastructure](lectures/15-llm-as-judge-and-evaluation-infrastructure.md) (55 min) - verification and grader types, text/preference/action judges, position and length biases, AutoMetrics, human-grounded validation, pass@k versus pass^k, finite-sample estimates, and deployment-oriented reliability reporting.
- [Lecture 17: Safety and Risks](lectures/17-safety-and-risks.md) (70 min) - threat modeling, agent accidents, injection and misuse, insider threats, collusion, adaptive attacks, architectural defenses, CaMeL, simulation, runtime monitoring, scalable oversight, evaluation gaps, and human agency.
- [Lecture 18: Coding & Software Agents](lectures/18-coding-and-software-agents.md) (45 min) - terminal-based coding agents, program synthesis, HumanEval, InterCode, SWE-bench, SWE-agent's interface design, and newer benchmarks for terminal work, program construction, and bug discovery.
- [Lecture 19: Proactive Agents](lectures/19-proactive-agents.md) (20 min) - mixed-initiative help, always-on observation, GUM and GUMBO, next-action prediction with NAPsack and LongNAP, intervention evaluation with ProactiveBench, ProAgentBench, and Coco, and privacy boundaries for local observers.

## Concepts

Short, reusable explanations. Choose a topic, then scan the questions to find a page. Each concept appears once under its primary topic; follow the page's lecture and related links for other connections.

[Model foundations and inference](#model-foundations-and-inference) · [Context and memory](#context-and-memory) · [Retrieval and grounding](#retrieval-and-grounding) · [Workflows and orchestration](#workflows-and-orchestration)

[Tools and execution boundaries](#tools-and-execution-boundaries) · [Evaluation and reliability](#evaluation-and-reliability) · [Learning and optimization](#learning-and-optimization) · [Multi-agent coordination](#multi-agent-coordination) · [Safety and security](#safety-and-security)

<a id="models-and-context"></a>

### Model foundations and inference

- [Encoder-decoder architecture history](concepts/encoder-decoder-architecture-history.md) - Why did encoding and decoding emerge as separate steps?
- [Forward pass and backward pass](concepts/forward-and-backward-pass.md) - What happens during each pass, and which one runs when a model generates text?
- [Decoding strategy history](concepts/decoding-strategy-history.md) - How do beam search, top-k, and top-p turn model predictions into generated text?
- [Prefill, decode, and the KV cache](concepts/prefill-decode-and-kv-cache.md) - Why do long prompts delay the first token, and long answers take time afterward?
- [Inference-time scaling](concepts/inference-time-scaling.md) - When can extra reasoning, repeated attempts, or verification improve an answer?

### Context and memory

- [Attention and usable context](concepts/attention-and-usable-context.md) - Why can a model overlook a detail that fits inside its context window?
- [Context engineering](concepts/context-engineering.md) - What should go into the next model call, and what should be retrieved later or compacted?
- [Stored history and model context](concepts/stored-history-and-model-context.md) - Does saving an agent's history mean the model sees it in the next prompt?
- [Agent memory types and representations](concepts/agent-memory-types-and-representations.md) - What kinds of facts, experiences, procedures, and working state can an agent retain?
- [Memory updates and forgetting](concepts/memory-updates-and-forgetting.md) - When should memory be added, revised, deleted, or left unchanged?
- [Observations and inferred memories](concepts/observations-and-inferred-memories.md) - How do we keep an inferred lesson from becoming an unquestioned fact?
- [Appropriate use of personal memory](concepts/appropriate-use-of-personal-memory.md) - When is personal or bystander information appropriate to capture, retain, use, or disclose?
- [Next-action prediction](concepts/next-action-prediction.md) - How do labeled events and retrieved history help a model predict what the user will do next?

<a id="retrieval-and-evidence"></a>

### Retrieval and grounding

- [Retrieval units and indexing](concepts/retrieval-units-and-indexing.md) - Should a search result be a file, section, or chunk, and how do we keep it current?
- [Lexical, dense, and hybrid retrieval](concepts/lexical-dense-and-hybrid-retrieval.md) - How do BM25, vector search, fusion, and reranking handle exact identifiers and paraphrases?
- [Retrieval evaluation and answer grounding](concepts/retrieval-evaluation-and-grounding.md) - Did the right evidence reach the model, and does it support the answer?
- [Agentic retrieval and stopping](concepts/agentic-retrieval-and-stopping.md) - Who decides what to search for, whether to search again, and when the evidence is sufficient?

<a id="tools-control-flow-and-reliability"></a>

### Workflows and orchestration

- [Workflows versus agents](concepts/workflows-vs-agents.md) - Does code or the model choose the next step, and why does that distinction matter?
- [Workflow composition patterns](concepts/workflow-composition-patterns.md) - How should we combine model calls when the task has a known structure?
- [When to decide the next action](concepts/when-to-decide-the-next-action.md) - Should the model replan after each observation or plan several actions before execution?
- [Agent harness design](concepts/agent-harness-design.md) - Why can agents using the same model behave differently depending on tools, context, permissions, and stopping rules?
- [Durable execution and retries](concepts/durable-execution-and-retries.md) - How can a workflow survive restarts and waits without repeating completed actions?
- [Always-on agent architecture](concepts/always-on-agent-architecture.md) - How do triggers, short runs, and persistent sessions keep an agent available between model calls?
- [Mixed-initiative interaction and interruption timing](concepts/mixed-initiative-interaction-and-interruption-timing.md) - When should a proactive agent stay quiet, ask a question, offer help, or act?

### Tools and execution boundaries

- [Learning and selecting tools](concepts/learning-and-selecting-tools.md) - How does a model learn when to call a tool, which one to select, and what arguments to supply?
- [Tool interfaces and execution boundaries](concepts/tool-interfaces-and-execution-boundaries.md) - How do REST, function calling, MCP, and skills relate to execution and authorization?
- [Tool legibility](concepts/tool-legibility.md) - What helps an agent discover, invoke, interpret, repair, and verify a tool call?
- [Agent-computer interfaces for coding](concepts/agent-computer-interfaces-for-coding.md) - How can terminal commands, search results, file views, and edit feedback help a coding agent recover and make progress?

### Evaluation and reliability

- [Benchmark tasks and evaluation protocols](concepts/benchmark-tasks-and-evaluation-protocols.md) - What do task definitions, budgets, tools, attempts, and stopping rules establish about a comparison?
- [Benchmark quality and lifecycle](concepts/benchmark-quality-and-lifecycle.md) - What makes a benchmark useful, discriminative, and durable, and when does it stop separating systems?
- [Grader design and evidence](concepts/grader-design-and-evidence.md) - Which code, human, or model grader should verify each requirement, and what can a passing verdict miss?
- [Execution-based evaluation of code](concepts/execution-based-evaluation-of-code.md) - What do behavior tests, fail-to-pass checks, and regression tests establish about a generated function, patch, or program?
- [Model-based judging](concepts/model-based-judging.md) - How do pointwise, pairwise, reference-guided, and agent-as-a-judge evaluations turn evidence into scores or rewards?
- [Judge biases and validation](concepts/judge-biases-and-validation.md) - How do position, verbosity, self-preference, human calibration, and held-out checks affect trust in an evaluator?
- [Repeated-trial success and consistency](concepts/repeated-trial-success-and-consistency.md) - What do pass@k and pass^k estimate, and how do retry capability and all-attempt consistency differ?
- [Reproducible and honest evaluation](concepts/reproducible-and-honest-evaluation.md) - What should we pin and disclose, and how do test-set tuning, cherry-picking, and release mismatches undermine a score?
- [Evaluation uncertainty and cost](concepts/evaluation-uncertainty-and-cost.md) - Does a higher score establish a better system once repeated-run variation, confidence intervals, and resource use are considered?
- [Structured output and validation](concepts/structured-output-and-validation.md) - Does valid JSON establish correct parameters, safe execution, or human approval?
- [Evaluating tool use](concepts/evaluating-tool-use.md) - How do we check calls, traces, outcomes, and repeatability beyond a plausible final answer?
- [Evaluating proactive assistance](concepts/evaluating-proactive-assistance.md) - How do we measure intervention timing, relevance, boundaries, and outcomes separately?
- [Feedback-grounded revision](concepts/feedback-grounded-revision.md) - When does feedback justify revising an attempt, and how trustworthy is the signal?
- [Evaluating long-running agent tasks](concepts/evaluating-long-running-agents.md) - When tasks retry, wait, or run for hours, what should we measure beyond whether the last attempt succeeded?
- [Reward hacking and proxy objectives](concepts/reward-hacking-and-proxy-objectives.md) - How can reward improve without task correctness, and can optimizing a monitor hide failures?
- [Evaluation contamination and awareness](concepts/evaluation-contamination-and-awareness.md) - How do memorized tasks, leaked fixes, and benchmark recognition change what a score establishes?

### Learning and optimization

- [Training stages](concepts/training-stages.md) - What changes across pretraining, midtraining, and posttraining, including SFT, RL, and distillation?
- [Agent trajectories and loss masking](concepts/agent-trajectories-and-loss-masking.md) - What does a rollout record, and which agent, task, or tool tokens become SFT prediction targets?
- [Trajectory quality and segment selection](concepts/trajectory-quality-and-segment-selection.md) - Why can a successful run be a poor demonstration, and which segments should become SFT targets?
- [Learning from failed trajectories](concepts/learning-from-failed-trajectories.md) - How do outcome labels, intermediate-state continuations, and error masking recover useful behavior from failures?
- [Data curation, scale, and diversity](concepts/data-curation-scale-and-diversity.md) - Did training improve because of better selection, more examples, or broader task and environment coverage?
- [Synthetic demonstrations and data provenance](concepts/synthetic-demonstrations-and-data-provenance.md) - Which steps were recorded, executed, inferred through inverse dynamics, or generated through reverse task synthesis?
- [Verifiable tasks and environment synthesis](concepts/verifiable-tasks-and-environment-synthesis.md) - How do task instructions, runnable environments, and verifiers create practice for agents?
- [User and environment simulation](concepts/user-and-environment-simulation.md) - What changes when a model simulates a user versus predicting action consequences, and how do simulator errors affect learning?
- [LM programs and optimization](concepts/lm-programs-and-optimization.md) - How do task contracts and metrics guide the choice between context and weight optimization?
- [Few-shot demonstrations and bootstrapping](concepts/few-shot-demonstrations-and-bootstrapping.md) - How can we choose or generate worked examples, and how does adding examples differ from training?
- [Reflective prompt optimization](concepts/reflective-prompt-optimization.md) - How do TextGrad and GEPA use feedback to improve reusable prompts rather than one answer?
- [Distillation and on-policy learning](concepts/distillation-and-on-policy-learning.md) - How does imitating teacher solutions differ from teacher guidance on the student's own attempts?
- [Rewards and relative advantages](concepts/rewards-and-relative-advantages.md) - How do PPO and GRPO turn rewards into learning signals using baselines or group comparisons?
- [Task difficulty and adaptive curricula](concepts/task-difficulty-and-adaptive-curricula.md) - Which tasks give the current policy informative rewards, and when should difficulty screening or new task generation refresh practice?
- [Learning and reusing procedures](concepts/learning-and-reusing-procedures.md) - How can a successful run become a reusable skill, and when does that skill apply?
- [Agent-driven optimization loops](concepts/agent-driven-optimization-loops.md) - How can agents propose and test code changes while keeping evaluation authority separate?
- [Self-improving systems](concepts/self-improving-systems.md) - When a system is called self-improving or recursively self-improving (RSI), what did it change, what stayed frozen, and who judged the improvement?

<a id="multi-agent-systems-and-coordination"></a>

### Multi-agent coordination

- [Multi-agent orchestration](concepts/multi-agent-orchestration.md) - When is a team worth its cost, and who distributes the work?
- [Agent communication and delegation](concepts/agent-communication-and-delegation.md) - How do handoffs, agents as tools, shared boards, and A2A differ in who owns the interaction?
- [Shared state and task ownership](concepts/shared-state-and-task-ownership.md) - How do ledgers and task claims tell agents the current plan and who owns each task?
- [Workspace isolation and integration](concepts/workspace-isolation-and-integration.md) - What conflicts do separate worktrees or clones prevent, and what still needs integration checks?
- [Multi-agent coordination failures](concepts/multi-agent-coordination-failures.md) - Why can capable agents fail together through conformity, incompatible goals, or MAST-classified failures?

### Safety and security

- [Agent threat modeling](concepts/agent-threat-modeling.md) - Who can influence an agent, through which channels, and what harm can its access enable? How does STRIDE help enumerate risks?
- [Prompt injection and trust boundaries](concepts/prompt-injection-and-trust-boundaries.md) - How do direct, indirect, and visual injections acquire instruction authority, and how does knowledge-base poisoning corrupt evidence?
- [Control-flow and data-flow defenses](concepts/control-flow-and-data-flow-defenses.md) - What do action selectors, fixed plans, dual LLMs, and CaMeL restrict, and what still needs authorization?
- [Multi-agent collusion and verification](concepts/multi-agent-collusion-and-verification.md) - How can repeated cooperation and incentives weaken evidence requirements even when task answers are correct?
- [Adaptive attacks and safety evaluation](concepts/adaptive-attacks-and-safety-evaluation.md) - What changes when attackers optimize against a defense, and how do access, budgets, utility, and attack-success measures affect a safety claim?
- [Runtime monitoring and oversight](concepts/runtime-monitoring-and-oversight.md) - What can action traces, CoT monitors, and activation probes detect, and what intervention and human-review authority are still needed?

## Field notes

Real-world examples and implementation studies. These are distinct from lecture summaries.

- [Alert investigation with a bounded agent](field-notes/alert-investigation.md) - runbooks, fixed query values, human approval, and evaluation plans.
- [Agent video artifact validation](field-notes/agent-video-artifact-validation.md) - source-time mapping and media checks that escaped plan validation.
- [When a dispatch times out but agent work has started](field-notes/ambiguous-agent-dispatch-timeout.md) - two overlapping CLI-agent sessions, cross-layer timeout evidence, and the limit of inferring retries from incomplete traces.
- [PDF extraction and verification](field-notes/pdf-document-extraction.md) - deciding what to check when OCR, abbreviations, events, or images are uncertain.
- [RAGFlow hybrid retrieval](field-notes/ragflow-hybrid-retrieval.md) - keyword/vector search, weighted scoring, and retrieval testing.
- [Gemini LangGraph research agent](field-notes/gemini-langgraph-research-agent.md) - evidence judgments, routing, and stopping in a research loop.
- [Tax AI: feedback-driven improvement](field-notes/tax-ai-feedback-driven-improvement.md) - public case study of practitioner corrections, reviewed failure patterns, evaluated code changes, and the connection to Meta-Harness-style optimization.
- [Auditor event extraction](field-notes/auditor-event-extraction.md) - finding fields in inconsistent upstream events and evaluating the result.
- [OpenWrt directory selection](field-notes/openwrt-directory-selection.md) - instructing a coding assistant what to read or skip in an SDK.
- [Understanding a fast-growing codebase through specifications with AI assistance](field-notes/code-specs-for-agent-assisted-development.md) - using code-derived specifications to understand architecture, reuse validation, and expose existing interfaces to coding agents.
- [Testing and observing a non-deterministic agent](field-notes/testing-non-deterministic-agents.md) - CI/CD for a production ops agent: graders, LLM judges, a pass-rate gate, and the call/trace/outcome/repeatability levels.
- [The judge never assessed one item, but the ticket passed](field-notes/missing-judge-verdict.md) - How can a multi-round QA gate distinguish a missing judge verdict from an item legitimately carried from an earlier round?
- [Checking a model grader's marks](field-notes/model-grader-verification.md) - How can a grader award the right total while getting two rubric items wrong?
- [Gates that keep coding agents from grading their own work](field-notes/agent-pipeline-verification-gates.md) - write whitelists, red and mutation gates, three-state reports, and a re-verifying orchestrator in a PM/SA/PG/QA pipeline.
- [What a separate verifier agent rejected, and what it missed](field-notes/verifier-agent-rejections-and-misses.md) - 368 verifier checks of one person's agent work: how its rejections ended, how many rounds a fix took, and a confirmed lesson that was still wrong.
- [What a separate plan reviewer asked me to change before any code existed](field-notes/plan-reviewer-before-implementation.md) - 94 plan reviews of one person's agent work: the six kinds of blocker a reviewer raised, and how many rounds a plan took.
- [When should a review-fix loop stop? From a round cap to one review and one verified fix](field-notes/review-fix-loop-stop-condition.md) - five months of stop rules in one person's agent reviews: a six-round loop that still failed, caps that moved, a rule that blocking findings must fall, one review with one verified fix, and what a verified fix still left behind.
- [Skill Layering: From One Workflow File to Separate Stages and Skills](field-notes/skill-layering.md) - separating the workflow entry point, stage documents, and reusable skills to manage growth and reduce duplicated implementation rules.
- [A personal agent OS's memory: what was designed and what was read](field-notes/personal-agent-os-memory.md) - a consolidation pipeline, a mistaken auto-loading assumption, transcript evidence distinguishing file mentions from reads, and the per-project handoff files used in practice.
- [Approving a memory correction did not verify the claim](field-notes/inferred-attribution-in-durable-memory.md): What happened when an agent changed the inferred actor from one organization to another, and the author identified a joint team?
- [When the critic fails: gating memory writes fail-closed](field-notes/fail-closed-memory-critic.md) - what a failed critic call should permit, measured with fail-open and fail-closed defaults in a small 7B experiment.
- [Testing code-review rules with planted defects](field-notes/code-review-rules-planted-defects.md) - a fixture with known answers to check whether new review rules route pre-existing problems and stop repeat findings, and how a required read-scope line in the report compared with the same rule as a workflow step.
- [An app's `claude --print` calls inherited my personal Claude Code configuration](field-notes/cli-calls-inherit-user-config.md) - a subprocess call to an interactive CLI loaded about 74,000 tokens of user-level configuration per call; how it surfaced, the one-flag fix, and what the A/B measured.
- [Is it cheaper to read everything at once? An invalid first comparison, then a noisy corrected one](field-notes/context-read-comparison-validity.md) - a truncated tool result that made two reading strategies incomparable, then corrected runs where grouping reads saved one round trip, while token use and reported costs varied across the tested setups.
- [From observation to rule: a promotion pipeline with a separate evaluation stage](field-notes/observation-to-rule-promotion.md) - a promotion threshold, routing by memory role, rules loaded like skills, an evaluation stage kept out of the promotion job's inputs, and the missing retirement step.
- [One compiled wiki shared by several agents](field-notes/shared-compiled-wiki-citation-recheck.md) - what happens when a shared wiki's sources change: stale pages, lexical citation checks, discarded replacements, and revision cards for automatic updates to hand-edited pages.
- [I corrected one sentence, but its copies elsewhere stayed](field-notes/correction-copies-and-lexical-search.md): When an AI has reworded, translated, and shortened a fact across many notes, how many of those copies can a text search find?
- [False greens in an eval harness](field-notes/eval-harness-false-greens.md) - why a customer-service agent's regression suite passed while launch still surfaced errors: harness-injected signals, wrong verdict sources, a stale LLM judge, proxy assertions, expected values set by local knowledge, and voice transcripts that record what was sent rather than heard.
- [Two-stage intent routing and dynamic tool gating in a production travel agent](field-notes/two-stage-intent-routing-and-dynamic-tool-gating.md) - regex rules, then a 31B classifier with a one-second timeout when they miss, choose which tool schemas the flagship model sees each turn; latency and token savings, maintenance costs, and why the measurements are not a matched A/B trial.
- [Choosing a fixed workflow over a plan-first agent in production customer service](field-notes/choosing-fixed-workflow-over-plan-first-agent.md) - a production travel customer-service system compared a ReAct baseline with a code-defined workflow on the same internal regression suite; why a dependency-aware planner was considered but not built, which decisions remained model-owned, and why the latency change cannot be attributed to orchestration alone.
- [Fixed workflow or model decision? Moving steps in both directions](field-notes/fixed-workflow-or-model-decision.md) - which steps of an agent product should be fixed code and which the model should decide, with a table of its steps before and after a move from a fixed-order workflow to a model-and-tools loop, evidence from a coding-agent setup, and a later experiment that cannot say whether fewer checks, raised limits or a larger model made the difference.
- [The agent decides how, the code decides what happens next](field-notes/agent-owns-one-step-parser-pipeline.md) - which decisions moved from the agent into code or to a person, and what swapping the agent harness and model exposed in the surrounding pipeline.
- [Cheap model first, stronger model when the check fails: choosing a receipt-translation design with paired real-API runs](field-notes/cheap-model-first-escalation.md) - a parallel design that kept almost no translations, a number-protection idea that did not beat plain text, and a small-model-first escalation under a shared time budget, with pass rate, cost, and the limits of 112 runs over 8 recognized-text inputs.
- [Bug-fixing agent: verifying each stage against external evidence](field-notes/bug-fixing-agent.md) - tiered confidence with real-time deployment checks, skill files as bounded instructions, and three failure patterns caught by harness-level verification.
- [When a bug-fixing agent pipeline fails silently](field-notes/silent-failures-in-a-bug-fixing-pipeline.md) - a coding agent kept receiving an empty context because a log lookup returned success with nothing in it; how an alert on the step's outcome exposed it, three wrong guesses that all explained the empty result, and a query path that reports errors.
- [OCR without a per-field confidence: which checks block an ERP entry and which only leave a log line](field-notes/ocr-to-erp-validation-gates.md) - code-derived consistency checks without per-field confidence, block versus substitute versus log decisions, and what 206 batch rows and 19 log files showed.
- [Investigating a required address masked by a two-path pipeline](field-notes/redaction-rules-and-downstream-extraction.md): How can detector outputs and rendered masks help distinguish a policy error from a mask-placement error after partial improvement?
- [The nearer store wins: an older memory note was read instead of a freshly verified wiki page](field-notes/nearer-store-wins.md) - seven ways to point an agent at the newest record, 50 runs each: brief wording, a pointer in the old note, and a pointer in the always-loaded `MEMORY.md`, plus a conflict between two memory stores and why an instruction already in context still lost.
- [Hooks as guardrails, skills as advice: deciding where a rule lives](field-notes/hooks-as-guardrails-skills-as-advice.md) - host-run hooks versus model-selected skills in a coding-agent plugin for non-programmers: block, ask, and inform strengths, a skill that silently failed to load, and a host that could not ask the user.
- [Least privilege for a coding agent that runs as me](field-notes/least-privilege-for-a-coding-agent.md) - when a coding agent holds its user's full identity, which limits hold without relying on the agent? Three incidents compared across instructions, harness permission checks, and narrower credentials.
- [Queue the risky step, not the run](field-notes/queue-the-risky-step-not-the-run.md) - when nobody is there to approve a risky step, what waits and what keeps running? A coding-agent plugin that queues only the steps others see, 44 logged decisions from 13 tasks, and the faults in its own autonomy setting.
- [Agree on the problem before the agent builds: a first-principles document against drift](field-notes/first-principles-document-against-drift.md): How can a person keep an agent-built proof of concept from drifting into a different product, and who decides what is a MUST?
- [Human steering before delivery: catching intent drift](field-notes/human-steering-during-agent-execution.md) - how user-facing progress messages exposed experimental restrictions becoming product scope, what changed after the user intervened, and how timely steering might be evaluated without continuous supervision.
- [From screenshot specs to a UAT bottleneck in a two-person team](field-notes/visual-contracts-for-a-two-person-agent-build.md) - how a business user and an engineer use a visual contract and a one-shot handoff to build journeys quickly, and what changed when user acceptance testing became the bottleneck.

- [Where did the reference answer come from?](field-notes/extraction-scores-and-changing-ground-truth.md): How do omitted labels, business filling rules, and back-office data call for different repairs to an extraction evaluation?
- [When User-Story Boundaries Do Not Match Engineering Change Boundaries](field-notes/user-story-and-engineering-change-boundaries.md) - what shared business-rule and implementation-dependency context an assistant should receive, and which ticket or pull-request boundaries a person should confirm, when visible acceptance areas share one rule.
- [An agent wrote 655 exercises: which answers could its own tests confirm?](field-notes/agent-written-answer-keys.md) - answers computed from a program's actual run versus stored answer keys that tests checked only for format, with a spot-check of an agent-built Python tutor.
- [A voice agent's one-second budget: which clock, and what is left after the LLM is fast?](field-notes/voice-agent-latency-budget.md) - two latency clocks per turn (from the VAD decision and from the caller's last word) on a self-hosted Mandarin phone agent, prefix caching and thinking-off that made the LLM a minor cost, a 600 ms end-silence that faster hardware could not touch, and the pass rate observed under those settings, with no thinking-on baseline to call it a cost.

- [Worktrees isolated the code, but not the test database](field-notes/worktree-test-database-isolation.md) - a shared database rebuild invalidated another coding agent's test baseline; task-scoped databases, migration inputs, cleanup ownership, and the limits of the verification.
- [What should an agent's memory match on? A job-search agent silently dropped new postings by matching titles](field-notes/job-search-dedup-key.md) - what a deduplication key should store, how two agents maintaining halves of one identity rule drifted apart and silently blocked distinct postings, and a week of checking which rules the model followed when they lived only in the prompt.
- [qmd: tracing a local hybrid-search pipeline up to the agent handoff](field-notes/qmd-local-hybrid-search-for-agents.md) - which RAG stages a local Markdown search tool owns and what it leaves to the agent; scored chunk boundaries, the lecture's RRF formula with list weights and a top-rank bonus, a rank blend that keeps reranking from displacing the fused first place, and where the README and the code disagree.
- [Routing coding-agent work by model: estimated cost and token use](field-notes/model-routing-token-spend.md) - one person's before-and-after Codex comparison: lower estimated cost per token after introducing routing, no clear reduction in tokens per session, and higher total estimated cost in October.
- [What a cost guardrail blocks when LLM-written SQL is almost always right](field-notes/sql-cost-guardrail-what-it-blocks.md) - a preregistered 810-call experiment on BigQuery: when generated SQL is 98.9% correct, what does a pre-execution byte and `SELECT *` guardrail block, how often is the blocked query correct, and what does a cost note in the prompt change?
- [Parse once, read by section: keeping course PDFs out of an agent's context](field-notes/course-pdfs-parsed-once-for-agents.md) - which PDF work should leave a reading agent's context: one-time conversion, reading by section through two commands, visual markers for page renders, instructions kept in tool help and errors, and an agent-planned textbook split that the user approves.
- [Black-box contract tests as an oracle when an agent rewrites a service without source code](field-notes/black-box-contract-tests-as-an-oracle.md) - when a service's source repository is lost and only compiled container images remain, how to synthesize a controlled container test environment and freeze a black-box contract verifier against the legacy binary before letting a coding agent rewrite the service.
- [Accumulating and scoping code review knowledge across repositories](field-notes/accumulating-and-scoping-code-review-knowledge.md) - thread-triggered `learn:` rule capture merged to a protected branch, path-scoped stack modules with downstream explanations and false-positive lists, and the validation and drift gaps left open.
- [Before scoring "the agent didn't comply": can the instructions be satisfied together?](field-notes/instruction-conflict-in-evaluation.md) - a delegation test whose prompt and rule contradicted each other, and how to separate instruction conflicts, rule gaps, and tool failures before calling a result non-compliance.

- [The advice was grounded. The commitment was not.](field-notes/assistant-advice-user-commitment.md) - a reported GBrain synthesis failure where source-supported assistant advice became an unsupported user commitment, and the distinction between memory and authorization.
- [Which checks belong in code, and which need a model? A case from HTML slides](field-notes/html-slide-layout-checks.md) - one slide's acceptance requirements split between a layout check in code and a model reviewing the rendered slide: out-of-bounds as a pass-or-fail rule, overlap as evidence for visual review, and when the layout check is not worth keeping.
- [Each layer signs only as itself: deciding who owns which approval in a hierarchy of agent sessions](field-notes/approval-ownership-in-agent-hierarchies.md) - when a supervising agent session passes down "the requester approved this", who may record that approval and in whose name, and a table of which approvals each layer owns.
- [What does agent-built code cost? A personal case study of a multi-agent harness](field-notes/agent-built-code-cost-case-study.md) - cost tables from 332 merged changes in a builder-plus-checkers workflow running as a Claude Code plugin: a $22 median with a long tail, cost by complexity band, the supervising session as the largest share, and two ways the meter misreported.
- [What crosses the role boundary when each person brings their own agent? Artifacts and handoff records across a software development lifecycle](field-notes/artifact-handoffs-between-human-roles.md) - when the roles in a development team are different people, each with their own agent, what passes between them: the conversation, or typed documents with a handoff record; what the tool checks (that documents exist and their status fields), and what it leaves to people (content, and who approved).
- [Written rules, broken again: what a five-month incident ledger can and cannot show about where rules fail](field-notes/written-rules-broken-again.md) - 62 of 170 logged incidents were marked as repeats of an earlier one: a rough cause tagging by two independent readers, two rules traced from text to guard to script, and how answering incidents mostly with more rule text kept the rule set growing.
- [When an always-on agent team waits for approval: whether the orchestrator or a sub-agent is stuck makes a big difference](field-notes/always-on-team-approval-wait.md) - a permission prompt, raised because the command check could not parse a shell command, held the orchestrator for about five and a half hours, while a sub-agent's prompt delayed only its own workflow, as the orchestrator stayed responsive and no script notice happened to be due; the shlex root cause and a checklist for your own setup.

- [Working with an Agent: Define Principles Before Design and Verification](field-notes/principle-driven-change.md) - a decision-module case: approve written principles before design, derive verification targets from them, and record the process in a skill.
- [Tuning chatbot retrieval against logged visitor turns](field-notes/retrieval-changes-measured-on-logged-turns.md) - how a cost-driven cut to top-K left pages found only by vector search one slot under RRF when the ranked lists did not overlap, which changes a log-derived proxy metric supported, which common ideas it rejected, and a gain that shrank after code review.
- [After compaction, don't assume the rules survived](field-notes/verify-rule-delivery-after-compaction.md) - how can a harness know that rules which must apply on every turn are still in the model's input after compaction? A fail-closed check on each model request, denial messages that carry the fix, and a compaction summary that broke the harness's own turn checks.

## Study and reference

- [Study guide](STUDY_GUIDE.md) - what to read next. [Reading routes](STUDY_GUIDE.md#learn-a-topic-in-order) for agent foundations, reliability, and what an agent knows, and [question paths](STUDY_GUIDE.md#answer-a-specific-question) on stopping, approval, recovery, human handoff, control flow, skills, outcomes, missing evidence, context selection, and improvement, each with field-note cases and an exercise.
- [Learn with an AI assistant](LEARN_WITH_AGENT.md) - a study-session prompt and contribution workflow.
- [Terminology glossary](GLOSSARY.md) - quick definitions of acronyms and technical terms.
- [Your first agent loop](examples/first-agent/README.md) - a runnable loop in which a local 3B model calls a glossary lookup and a calculator; standard library only.
- [Scripted ReAct illustration](examples/react-trace/README.md) - a fixed-rule trace with no language-model call.
- [Fail-open versus fail-closed critic](examples/fail-closed-critic/README.md) - a small local 7B experiment and its raw results, supporting the fail-closed field note.
- [Queue the risky step](examples/queue-risky-step/README.md) - a standard-library model of one guard rule: which step runs, which asks, and which waits in a queue, supporting the queue-the-risky-step field note.
- [LangGraph orchestration notebook](examples/langgraph-orchestration/README.md) - a runnable LangGraph example of state, nodes, edges, and routing from Lecture 5, with a human-approval pause before a simulated calendar write. Needs no model API key.
- [Agent guidance](AGENTS.md) - repository instructions for assistants.

## Contributing

The folder guides explain what belongs in [lecture notes](lectures/README.md), [concepts](concepts/README.md), and [field notes](field-notes/README.md). Link each new Markdown page from this index. For work that would help, see the [roadmap](ROADMAP.md) of things to fix, improve, and add.
