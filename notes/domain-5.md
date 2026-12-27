# Domain 5: Context Management & Reliability (15% ≈ 9 of 60 questions)

> This follows the official guide's task statements 5.1–5.6.
> ⚠️ = common exam trap / high-yield point.

---

## 5.1 Keeping critical information across long interactions

**Foundation ⚠️.** The API is **stateless**, so you must send the **complete conversation history** with every request. If the model "forgets" something from two turns ago, the app didn't send it. It is not context-window overflow.

**Three ways information gets lost, and the fix for each**
| Problem | What happens | Fix |
|---|---|---|
| **Progressive summarization** | Repeated summaries blur **numbers, percentages, dates and what the customer said they expect** ("$247.50 refund by Friday" becomes "a refund was discussed") | Pull transactional facts (amounts, dates, order numbers, statuses) into a persistent **"case facts" block** that is included in every prompt, **outside** the summarized history. For multi-issue sessions, keep a **separate structured layer per issue** (order ID, amount, status) |
| **Lost in the middle** | Models reliably use the **start and end** of long inputs and may skip findings in the **middle** | Put a **key-findings summary at the beginning** of aggregated input, and organize the details under **explicit section headers** |
| **Tool-result bloat** | Each order lookup returns 40+ fields when 5 matter. These pile up and use tokens out of proportion to their relevance | **Trim tool outputs to the relevant fields** before they accumulate (e.g. a PostToolUse hook that keeps only the return-relevant fields) |

**Multi-agent version**
- **Upstream agents return structured data** (key facts, citations, relevance scores), not raw content and reasoning chains, when the downstream agent has a limited context budget. ⚠️
- Subagents include **metadata** (dates, source locations, methodological context) so synthesis stays accurate.

---

## 5.2 Escalation and ambiguity ⚠️

**Valid reasons to escalate**
1. The **customer explicitly asks for a human** → escalate **immediately**, without investigating first.
2. **Policy exception or gap:** the policy is **ambiguous or silent** on this request. Example: a request to match a **competitor's** price when the policy only covers price adjustments on your own site. Escalate. Refusing would be inventing policy, and so would approving.
3. **No meaningful progress** is possible.

**Not valid on their own**
- **Frustration or negative sentiment.** First acknowledge the frustration and **offer a resolution** if the issue is within the agent's ability. Escalate if the customer **repeats** that they want a human.
- **"The case seems complex."** Complexity alone isn't a trigger; a policy gap or a lack of progress is.
- **Self-reported confidence scores.** They are unreliable stand-ins for how complex a case actually is.

| Situation | Action |
|---|---|
| "I want to talk to a person." | Escalate now |
| "This is ridiculous, my order is late!" (and the agent can fix it) | Acknowledge, offer the fix; escalate if they ask again |
| A request the policy doesn't cover | Escalate |
| A tool returns **multiple customer matches** | **Ask for more identifiers** (email, order number). ❌ Don't pick one by heuristic, such as the most recent |

**How to implement it:** put **explicit escalation criteria with few-shot examples** in the system prompt, showing when to escalate and when to resolve.

**Handoff content** (from D1): customer ID, root cause, amounts, actions taken, recommended action. Not raw tool JSON.

---

## 5.3 Error propagation across agents

- **Structured error context:** failure type, **what was attempted**, **partial results**, and **possible alternatives**. This lets the coordinator recover intelligently.
- **An access failure is not a valid empty result.** A timeout needs a retry decision; "searched, found nothing" is an answer.
- Generic statuses ("search unavailable") hide the information the coordinator needs.
- **Two anti-patterns:**
  - **silently suppressing errors** (returning empty results as success)
  - **ending the entire workflow** because of one failure
- Subagents **recover locally** from transient failures and propagate only what they can't resolve.
- **Coverage annotations** in the synthesis show which findings are well supported and which areas have **gaps because sources were unavailable**. ⚠️

---

## 5.4 Context in large codebase exploration

**The symptom:** in long sessions the model starts giving **inconsistent answers** and talking about **"typical patterns"** instead of the **specific classes it found earlier**. That's context degradation.

| Technique | What it does |
|---|---|
| **Scratchpad files** | The agent writes key findings to a file and re-reads it for later questions, so they survive context boundaries |
| **Subagent delegation** | Spawn subagents for specific questions ("find all test files", "trace refund-flow dependencies"). Their verbose output stays isolated, and the main agent keeps the high-level coordination |
| **Summarize between phases** | Summarize phase 1's key findings, then inject that summary into the initial context of the phase-2 subagents |
| **Crash recovery with manifests** | Each agent exports its state to a **known location**. On resume, the coordinator **loads the manifest** and injects it into the agents' prompts |
| **`/compact`** | Shrinks context when it's filling with verbose discovery output during a long exploration. It **loses detail**, so it isn't a way to reload files ⚠️ |

(Related, D1 1.7: transcripts live on local disk. For fresh containers, persist findings in application state. ⚠️)

---

## 5.5 Human review and confidence calibration ⚠️

- **Aggregate accuracy can hide weak segments.** 97% overall can hide 70% on one document type or one field. **Check accuracy by document type and by field** before you reduce human review.
- **Field-level confidence scores** are useful **only when calibrated** against a **labelled validation set**. That's how you set the review thresholds. Raw self-rated confidence is unreliable.
- **Routing limited reviewer capacity:**
  - low-confidence extractions → human review
  - **ambiguous or contradictory source documents** → human review
  - ❌ not the highest-confidence items
- **Stratified random sampling** of the **high-confidence** extractions, on an ongoing basis. It measures their real error rate and catches **new error patterns** the confidence signal misses.

---

## 5.6 Provenance and uncertainty in multi-source synthesis

- **Attribution is lost when summaries compress findings** and drop the link between each claim and its source.
- **Fix:** subagents output **structured claim-source mappings** (source URL, document name, relevant excerpt). The synthesis agent must **keep and merge** them.
- ⚠️ **Conflicting statistics from credible sources:** finish the analysis with **both values**, annotated with their sources. The **coordinator** reconciles them. ❌ Don't pick one arbitrarily.
- **Dates matter:** require **publication or data-collection dates** in outputs. "12% (2022 data)" vs "40% (2024 data)" may be a **change over time, not a contradiction**.
- **Report structure:** separate sections for **well-established** vs **contested** findings, keeping each source's original wording and methodological context.
- **Match the format to the content:** financial data as **tables**, news as **prose**, technical findings as **structured lists**. Don't force everything into one format.
- **Search-result blocks (API):** passing retrieved passages as `search_result` blocks enables **inline citations** that tie claims to sources. That's provenance, not a freshness check.

---

## Common traps and exam angles

Every 5.1–5.6 bullet in the official guide is covered above. These are **application angles** (how the trap options are built), mostly from the guide's own sample questions.

**5.6: Verifiable citations = API citations, not model-written quotes** ⚠️
- If the requirement is *exact, checkable, clickable* support, send sources as **document or `search_result` blocks with citations enabled**. The API returns the exact cited text and its location in your source.
- *Trap:* prompting Claude to "include the source name / quote / [1] markers" in its answer, or a JSON schema with source and quote fields. That text is model-written, so it can be wrong or point at the wrong passage.
- (Detail seen in third-party practice banks; consistent with the official guide's claim-source mappings.)

**5.2: Escalation is miscalibrated in BOTH directions** (official sample Q3)
- *Scenario:* the agent escalates easy cases (a standard damage replacement with photos) but tries to handle cases that need a policy exception. First-contact resolution is low.
- *Deciding detail:* the root cause is **unclear decision boundaries**, so the fix is **explicit escalation criteria + few-shot examples** in the system prompt. It's the **proportionate first step**.
- *Traps:* ❌ a **separate classifier model** trained on old tickets (over-engineered: needs labelled data and ML infrastructure before the prompt fix has been tried) · ❌ self-rated confidence 1–10 (poorly calibrated, and the agent is already confidently wrong on hard cases) · ❌ sentiment-based routing (sentiment ≠ complexity).
- *Rule:* **try the prompt fix before building new infrastructure**, unless the question says the prompt fix already failed.

**5.3: "Retry, then report a generic status" is still wrong** (official sample Q8)
- Retrying locally is good (subagents recover from transient failures). The trap is what comes **after** the retries run out: returning a generic "search unavailable".
- *Deciding detail:* even after retries, the coordinator needs **failure type + attempted query + partial results + alternatives**, so it can choose: retry with a modified query, try another source, or go ahead with partial results.
- Recognize the other wrong options: an empty result **marked as success** (silent suppression) · an exception that **kills the whole workflow**.

**5.1: Lost in the middle is fixed by POSITION, not size**
- *Deciding detail:* the model skips the middle **however big the context window is**. Fix the **layout**: key-findings summary at the **start**, details under **explicit section headers**.
- *Trap:* ❌ "use a model with a larger context window". A bigger window holds more text, but the middle still gets skipped.

**5.4: Match the symptom to the technique**
| Symptom in the question | Pick |
|---|---|
| Same long session; answers drift to "typical patterns" | **Scratchpad file** of key findings, re-read for later questions |
| Verbose discovery output is about to flood the main context | **Subagent** for that specific question (or `/compact` if it's already full) |
| Moving to the next exploration phase with new subagents | **Summarize phase 1**, inject it into the phase-2 subagents' initial context |
| An agent **crashed** or the run restarted | **Manifest**: state exported to a known location, loaded by the coordinator on resume |

**5.5: What "calibrating confidence" actually means**
- The model outputs a **confidence score per field**, for example `po_number: 0.95`. On its own, that number means nothing.
- Run it on a **labelled validation set** (documents with known correct answers) and measure, for example, "fields scored ≥ 0.9 were right 99% of the time; fields at 0.6–0.9 were right 85%". **That measurement sets the review threshold.**
- *Trap:* ❌ "auto-accept anything the model rates above 0.9" without measuring against labelled data.

---

## Cheat sheet

```
"Forgets" → the app didn't send the history (stateless). Not overflow.
Summaries blur numbers → persistent "case facts" block outside the summary; per-issue structured layer.
Lost in the middle → key findings at the START + section headers.
Tool bloat → trim to relevant fields before they accumulate.  Upstream → structured facts, not transcripts.
Escalate: explicit human request (immediately), policy gap/ambiguity, no progress.
NOT: sentiment alone, "complex", self-rated confidence.  Frustrated + fixable → acknowledge + offer; escalate if repeated.
Multiple customer matches → ask for more identifiers, never guess.  Criteria + few-shot in the system prompt.
Errors: type + attempted + partial + alternatives.  Access failure ≠ empty result.
Anti-patterns: silent suppression; killing the whole workflow.  Coverage annotations for gaps.
Long exploration: scratchpad files, subagents for specific questions, summary between phases, manifests, /compact.
97% overall can hide weak segments → check by doc type and field.  Calibrate confidence on labelled data.
Review: low confidence + contradictory sources first; stratified random sample of high confidence.
Provenance: claim→source mappings kept through synthesis.  Conflicts annotated; coordinator reconciles.
Dates on every stat (temporal ≠ contradiction).  Established vs contested sections.  Tables/prose/lists by type.
Miscalibrated escalation → criteria + few-shot FIRST (not classifier, confidence score or sentiment).  Retry then "unavailable" = still generic ✗.
Lost in middle → fix layout (summary first + headers), not a bigger window.  Confidence threshold = set from a labelled validation set.
```

## Self-check
1. After 30 turns, the agent says "your refund is being processed" but has forgotten the amount and the promised date. What caused it, and what's the fix?
2. A customer writes "This is the third time I'm asking. Just get me a manager." Do you investigate first?
3. `get_customer("John Smith")` returns 3 matches. What does the agent do?
4. Overall extraction accuracy is 97%, and leadership wants to remove human review for high-confidence items. What do you check first, and what ongoing control do you keep?
5. Two reports give 12% and 40% growth for the same market. What two things must the subagent output include before anyone reconciles them?
