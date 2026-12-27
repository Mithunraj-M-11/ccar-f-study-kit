# Domain 1: Agentic Architecture & Orchestration (27% ≈ 16 of 60 questions)

> The biggest domain. It follows the official guide's 7 task statements (1.1–1.7), in order.
> For each one: **what it means in plain words → the concepts → exam rules and traps**.
> ⚠️ = common exam trap / high-yield point.

---

## 1.1 The agentic loop

**Plain words.** An "agent" is just a loop around the API. Claude can't run tools itself. It *asks* for a tool, your code runs it, and you send back the result.

**The loop:**
1. Send `messages` and `tools` to the API.
2. Check the `stop_reason` field in the response:
   - `"tool_use"` → Claude wants a tool. Run it, then append **two** things to `messages`: Claude's assistant turn (containing the `tool_use` block), then a user turn containing a `tool_result` block with the matching `tool_use_id`. Go back to step 1.
   - `"end_turn"` → Claude is done. Exit the loop.
3. The full history is resent every iteration, because the API is **stateless**. That's how Claude "remembers" earlier tool results.

**Model-driven vs pre-configured.** In an agent, *Claude* decides which tool comes next, based on what it has learned so far. A fixed decision tree or hard-coded tool sequence is not agentic. That's fine for predictable flows, but it can't adapt.

**Traps: these are WRONG ways to end the loop**
- ❌ Parsing Claude's text for "I'm done" or "task complete" (natural-language signals are unreliable).
- ❌ Treating "the response contains text" as completion. Claude often writes text *and* calls a tool in the same response.
- ❌ An iteration cap as the **primary** stop. A cap is fine as a safety net, but `stop_reason` is the real signal.

---

## 1.2 Coordinator–subagent (hub-and-spoke)

**Plain words.** One coordinator agent breaks the job up, hands pieces to specialist subagents, and assembles the answer. Subagents never talk to each other directly. Everything goes **through the coordinator**.

**Why route everything through the coordinator?** Four reasons (know them):
1. **Observability:** one place to see everything.
2. **Consistent error handling:** failures come back to one decision-maker.
3. **Controlled information flow:** the coordinator decides who sees what.
4. **Quality control and decomposition in one place.**

**Isolated context.** A subagent starts with an **empty context**. It doesn't see the coordinator's conversation unless you put it in its prompt (see 1.3).

**The coordinator's job:**
- Decompose the task, delegate the pieces, aggregate the results.
- **Choose which subagents to invoke based on the query.** A simple question doesn't need the full search → analysis → synthesis pipeline.
- **Partition the scope** to avoid duplication: give each subagent distinct subtopics or source types.
- **Iterative refinement:** check the synthesis for gaps → send targeted follow-up queries to search or analysis → re-synthesize until coverage is good enough.

**Traps**
- ⚠️ **Overly narrow decomposition.** For a broad topic like "AI in creative industries", splitting it into only "digital art, graphic design, photography" misses music, film, writing… When the scenario lists the subtopics the coordinator chose, check whether they cover the whole question.
- Always routing through the full pipeline, whatever the query.
- Subagents calling each other directly (a "mesh"), which loses observability.

---

## 1.3 Spawning subagents and passing context

**Mechanics (Agent SDK)**
- Subagents are spawned with the **`Task` tool** (newer Claude Code calls it `Agent`). The coordinator's `allowedTools` **must include `"Task"`**, or it can't spawn anything.
- Each subagent type is **defined in advance** with an `AgentDefinition`: description (used to decide when to delegate to it), system prompt, tool restrictions, and optionally a model.
- Each `Task` call creates a **fresh instance**. It runs its own loop and returns only its final answer, as the tool result. It has no memory between invocations.

**Passing context (very testable)**
- **Put complete prior findings directly in the subagent's prompt.** For example, the synthesis subagent gets the actual search results and analysis outputs, not "see what the others found".
- **Separate content from metadata with structured formats.** Keep source URL, document name and page number as separate fields next to each claim, so **attribution survives** the handoff.
- **How to get parallel subagents:** ✅ the coordinator emits several `Task` calls **in ONE response** → they run **at the same time**. ❌ One `Task` call per turn (call, wait for the result, call the next) → they run **one after another** (sequential, slower). Trap option: "spawn each subagent in its own turn".
- **Coordinator prompts state goals and quality criteria, not step-by-step procedures.** Subagents are capable, so tell them *what good looks like* and let them adapt.

**Forking.** `fork_session` branches from a shared analysis baseline so you can explore two approaches independently (see 1.7).

**Traps:** assuming the subagent "knows" what the coordinator knows; passing a summary that drops source attribution; spawning parallel work across turns.

---

## 1.4 Enforcement and handoff in multi-step workflows

**Plain words.** Some steps *must* happen in order. For example, verify the customer's identity before any refund. You can ask nicely in the prompt, or you can make skipping impossible in code.

**The core distinction**
| | Prompt-based guidance | Programmatic enforcement |
|---|---|---|
| How | Instructions, few-shot examples | Hooks, prerequisite gates in code |
| Reliability | **Probabilistic**, non-zero failure rate | **Deterministic**, cannot be skipped |
| Use for | Style, format, judgement, ordering preferences | Money, identity, compliance, safety |

- **Programmatic prerequisite:** block `process_refund` until `get_customer` has returned a **verified customer ID**.
- **Multi-concern requests:** split "refund order #1234 AND change the address on #5678" into separate items, investigate each (in parallel, with shared context), then write **one unified reply**.
- **Structured handoff to a human:** the human **doesn't have the transcript**, so the summary must stand on its own:
  - customer ID
  - root cause
  - amounts (for example the refund amount)
  - actions already taken
  - **recommended next action**
  - ❌ Not raw tool JSON, and not "see the conversation".

---

## 1.5 Agent SDK hooks

**Two hook types, two jobs:**
| Hook | When it fires | Job | Classic example |
|---|---|---|---|
| **PreToolUse** | *Before* a tool call runs | **Block or redirect** policy violations | Refund > $500 → block it and route to human approval |
| **PostToolUse** | *After* a tool returns, before Claude sees the result | **Transform or normalize** the result | Convert Unix timestamps, ISO 8601 strings and numeric status codes from different MCP tools into one format |

**The rule:** when a business rule needs **guaranteed** compliance, use a hook, not a prompt. A prompt that works 98% of the time still fails 1 in 50. ⚠️ The justification to look for: hooks are *deterministic*, prompts are *probabilistic*.

**The boundary:** format and decision *consistency* → few-shot. *Critical rules* → hooks.

---

## 1.6 Task decomposition strategies

**Two patterns: choose based on how predictable the work is**
| Pattern | What it is | Use when |
|---|---|---|
| **Prompt chaining** (fixed sequential pipeline) | Predefined steps, each output feeds the next | The steps are known in advance, e.g. a multi-aspect code review |
| **Dynamic / adaptive decomposition** | Subtasks are generated from what each step discovers | Open-ended investigation, e.g. "add comprehensive tests to a legacy codebase" |

- **Large code review → per-file local passes + a separate cross-file integration pass.** This avoids **attention dilution**. ⚠️ The clue is a review that flags a pattern in one file but approves the same pattern in another: the model *knows* the rule, so the cause is dilution, not missing examples. A bigger context window doesn't fix it.
- **Open-ended task → map the structure first → find the high-impact areas → make a prioritized plan → adapt as dependencies turn up.**

---

## 1.7 Sessions: resume, fork, or start fresh

| Tool | What it does | Use when |
|---|---|---|
| `--resume <session-name>` | Continue a specific named prior conversation | The prior context is **still mostly valid** |
| `fork_session` | Make independent branches from a shared baseline | You're comparing two approaches (two test strategies, two refactors) from the same analysis |
| **New session + structured summary** | Start clean, inject a summary of what matters | **Most** prior tool results are stale (large changes). If only a few files changed, **resume and re-read those files** instead |
| **Persist findings in app state** | Store conclusions in a DB or file and inject them into a new session's prompt | Each stage runs in a **fresh container**. Transcripts live on local disk (`~/.claude/projects/`), so resume and fork can't find them |

- **Resuming after code changes:** **tell the agent which files changed**, so it re-analyses just those. Don't make it re-explore everything, and don't let it trust stale results.
- **Why fresh + summary can beat resume:** old tool results in history look authoritative even when they're out of date. A clean summary avoids reasoning from stale data.

---

## Cross-cutting patterns (they show up in D1 scenarios)

- ⚠️ **Least privilege + escalation path:** a narrow tool for the frequent simple case, and complex cases routed through the coordinator. Never "give it admin access so it doesn't need to escalate".
- ⚠️ **Errors go up with context:** handle locally what you can (transient errors → retry), and escalate the rest with what was tried and any partial results. Never report partial results as success.
- ⚠️ **Conflicts:** the subagent keeps both values with attribution and flags the conflict, and the **coordinator** reconciles.
- **Find the clue in the scenario first:** the coordinator's chosen subtopics, a percentage split like "85% simple", "files changed since yesterday".

---

## Common traps and exam angles

> Mostly the **trap options** from the official sample questions. The concepts are above; these are the near-misses you'll see beside the right answer.

**Gate and resume mechanics**
- ⚠️ **Prerequisite gate mechanics (1.4):** a **PostToolUse** hook records "customer verified" **only when the lookup returned exactly ONE match**. A **PreToolUse** hook **denies** the refund call while that verified record is missing. Trap: recording verified state from a multi-match lookup, or from the model's text.
- ⚠️ **Resume after changes (1.7):** in the resume prompt, **name the changed files** so the agent re-reads them. Its old tool results are stale but look authoritative.

**Hook/gate vs prompt fix: which wording points where (1.4 / 1.5, plus D5 escalation)**
- "Agent **skips a required step** in X% of cases" + **money or identity** at stake → **programmatic prerequisite** (block the downstream tools until the step returns a verified result). The prompt and few-shot options are traps: they're still probabilistic.
- "Agent **escalates the wrong cases**", "**unclear decision boundaries**" → **explicit criteria + few-shot** in the prompt. That's the proportionate first fix. A hook is overkill when the problem is judgement, not a hard rule.
- 🪤 **"Routing classifier that enables only some tools per request"** fixes tool *availability*, not tool *ordering*. Wrong when the problem is a skipped step.
- 🪤 **Self-reported confidence score (1–10)** → poorly calibrated, because the agent is already confidently wrong. 🪤 **A separate ML classifier** or **sentiment analysis** → over-engineered, or solves a different problem.
- **Tiebreaker rule:** prefer the **smallest fix that hits the root cause** (better prompt, criteria or description) **before** adding infrastructure. The exception is a critical rule that must be **guaranteed**, which always gets code enforcement.

**PostToolUse normalization (1.5)**
- 🪤 "Tell Claude in the system prompt that timestamps may come in different formats." That's probabilistic. Normalize **in a PostToolUse hook, before the model sees the result**.

**Coordinator root-cause questions (1.2)**
- If the logs show **every subagent did its own job correctly** but coverage is missing, the fault is **what they were assigned**, meaning the coordinator's decomposition. 🪤 Options that blame the search, analysis or synthesis agent are wrong when those agents worked within their scope.

**Least privilege trade-off (1.3 / cross-cutting, sample Q9)**
- Right answer: a **scoped tool for the frequent simple case** (85% simple fact-checks → `verify_fact`), while complex cases still go **through the coordinator**.
- 🪤 **Batching all verifications until the end** creates blocking dependencies, because later synthesis steps need the verified facts. 🪤 **Speculative pre-caching** can't predict what will be needed. 🪤 **Give it all the search tools** over-provisions it and breaks separation of concerns.

**Error propagation traps (cross-cutting, sample Q8)**
- 🪤 **Retry internally, then return a generic "unavailable"** hides the failure type, the query and any partial results from the coordinator. 🪤 **Empty result marked success** suppresses the error. 🪤 **Throw to a top-level handler that kills the whole workflow** is too drastic when recovery is possible.

**Large-review traps (1.6, sample Q12)**
- 🪤 "Make developers split PRs into 3–4 files" shifts the burden onto people and doesn't fix the system. 🪤 "Run 3 full passes and keep issues found twice" is consensus voting, which doesn't fix attention dilution. 🪤 "Use a bigger context window" isn't the answer either. ✅ The fix is **per-file passes plus a cross-file integration pass**.

---

## One-screen cheat sheet

```
Loop ends on stop_reason == "end_turn".  Never on text, "done" phrases, or caps.
tool_use → run tool → append assistant turn + tool_result (matching tool_use_id) → repeat.
Subagents: empty context. Pass complete findings in the prompt. Structured metadata keeps attribution.
Coordinator: needs "Task" in allowedTools. Parallel = many Task calls in ONE response.
Coordinator prompt = goals + quality criteria, not step-by-step procedure.
Everything flows through the coordinator: observability, error handling, info control, QC.
Decomposition too narrow → coverage gaps. Check the subtopic list against the question.
Money/identity/compliance → hooks or prerequisite gates (deterministic). Style/format → prompt or few-shot.
PreToolUse = block or redirect.  PostToolUse = normalize or transform results.
Handoff = customer ID + root cause + amounts + actions taken + recommended action.
Predictable steps → prompt chaining.  Open-ended → adaptive decomposition.
Big review → per-file passes + integration pass (attention dilution).
Resume if context is valid. Fork to compare approaches. Fresh + summary if results are stale.
Resuming after edits → tell the agent WHICH files changed.
Skipped required step + money → prerequisite gate.  Wrong escalation choices → criteria + few-shot.  Smallest root-cause fix before infrastructure.
Subagents all did their job but coverage is missing → coordinator's decomposition.  Tool-subset routing ≠ ordering fix.
```

## Self-check (answer out loud, then check above)
1. Name three wrong ways to decide that an agent loop is finished.
2. A coordinator never manages to spawn its subagents. What config is the likely cause?
3. Why does a synthesis subagent lose source citations, and how do you fix it?
4. A refund rule fails 1 time in 60 despite clear instructions. What is the fix, and in what words would you justify it?
5. You come back to a session after a teammate refactored three files. Resume, fork, or start fresh, and what do you tell the agent?
