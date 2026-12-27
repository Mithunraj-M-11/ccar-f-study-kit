# Domain 4: Prompt Engineering & Structured Output (20% ≈ 12 of 60 questions)

> This follows the official guide's task statements 4.1–4.6.
> ⚠️ = common exam trap / high-yield point.

---

## 4.1 Explicit criteria beat vague instructions ⚠️

**Concept.** "Be conservative", "only report high-confidence findings" and "only flag what you're very sure about" **don't improve precision**. The model has no shared definition of "sure". **Specific categorical criteria** do.

| ❌ Vague | ✅ Explicit |
|---|---|
| "Check that comments are accurate" | "Flag a comment **only when the behaviour it claims contradicts what the code actually does**" |
| "Only report issues you're very sure about" | "Report: bugs (null dereference on a reachable path, type/contract contradiction, off-by-one), security issues. **Skip**: minor style, local patterns the team accepts" |
| "Rate severity appropriately" | Severity levels defined **with a concrete code example for each level** |

**Trust and false positives**
- ⚠️ **Halo effect.** Developers judge the tool **as a whole**. One category with many false positives lowers trust in the accurate categories too: "half of these are wrong, so I'll ignore all of them". The problem is not a counting error or the aggregate rate. It's the *visible* noise in the weakest category.
- **Fix:** **temporarily disable** the high-false-positive categories, keep the precise ones, improve the noisy ones, then re-enable them.
- Track precision **per category**, not just overall.
- If the constraint is "no filtering allowed" → put the rationale and confidence **inline in each finding**.

---

## 4.2 Few-shot examples ⚠️

**Concept.** Examples show the pattern directly, so the model doesn't have to interpret prose. It **generalizes the judgement** to new cases; it doesn't just copy the examples.

**When few-shot is THE answer**
- Detailed instructions, but output is still **inconsistent** (format, actionability).
- **Ambiguous cases:** which tool to use for an ambiguous request, or borderline categories. Use **2–4 targeted examples**, each showing **why** one option beats the plausible alternatives.
- **Output format:** examples showing location, issue, severity and suggested fix.
- **Reducing false positives:** examples that contrast acceptable code patterns with genuine issues.
- **Extraction from varied documents:** inline citations vs a bibliography, or methodology in its own section vs embedded in the text. This also fixes **empty or null extraction of required fields** and **reduces hallucination**, for example with informal measurements like "a couple of cups".

**When it's NOT the answer:** critical rules involving money, identity or compliance. Those need hooks or programmatic gates, because examples are still probabilistic.

**Trap list:** "more detailed instructions", "capitals / IMPORTANT", "two-pass pipeline", "add a schema" (a schema fixes structure, not judgement), "10–15 clear-cut examples" (they don't teach the edge case).

---

## 4.3 Structured output: tool use + JSON schema

**Concept.** Define a tool whose `input_schema` is the shape you want, then read the structured data from the `tool_use` block. This is the **most reliable** way to get schema-compliant output.

**What it guarantees, and what it doesn't**
| Eliminated | NOT prevented |
|---|---|
| JSON **syntax** errors (trailing commas, broken quotes) | **Semantic** errors: line items that don't sum to the total, a value in the wrong field, a wrong category choice |

**`tool_choice`**
| Value | Meaning | Use when |
|---|---|---|
| `"auto"` | May answer in text instead of calling a tool | Normal agent use |
| `"any"` | **Must call a tool**, but can choose which | Several extraction schemas exist and the **document type is unknown** |
| `{"type":"tool","name":"extract_metadata"}` | Must call **that** tool | One extraction must run **before** enrichment steps |

**Schema design (very testable)**
- **Make a field optional / nullable if the source may not contain it.** A required field pressures the model to **invent** a value.
- Enums with **`"unclear"`** for ambiguous cases, and **`"other"` + a detail string** so categories can be extended.
- Put **format normalization rules** in the prompt alongside the schema. Example: "dates as YYYY-MM-DD, currency as a number without a symbol".

---

## 4.4 Validation, retry and feedback loops

**Retry with error feedback.** The follow-up request contains three things:
1. the **original document**
2. the **failed extraction**
3. the **specific validation errors** (e.g. "line items sum to 940 but total says 1,040")

**When retry works and when it doesn't** ⚠️
| Retry helps | Retry is useless |
|---|---|
| Format mismatches, structural mistakes, arithmetic slips | **The information isn't in the source.** For example, it's in an external document that wasn't provided. Pushing harder leads to **fabrication** |

**Self-correction design**
- Extract **`calculated_total` alongside `stated_total`** and flag any difference.
- Add a **`conflict_detected`** boolean for inconsistent source data.

**Feedback loop for reviews.** Add a **`detected_pattern`** field to each finding. When developers dismiss findings, you can analyse **which code constructs** produce false positives, and fix the prompt systematically.

---

## 4.5 Message Batches API

| Fact | Detail |
|---|---|
| Cost | **50% cheaper** |
| Time | Up to a **24-hour** window, **no latency guarantee** |
| Fits | Non-blocking, latency-tolerant work: overnight reports, weekly audits, nightly test generation |
| Doesn't fit | Blocking work such as **pre-merge checks** → use the synchronous API |
| Hard limit | **No multi-turn tool calling inside a request.** It can't pause for your code to run a tool |
| Matching | **`custom_id`** pairs each result with its request. Results can come back in **any order** |

**Skills**
- **SLA arithmetic.** For a 30-hour SLA with 24-hour processing, submit every **≤ 6 hours**. The guide's example uses **4-hour windows**, giving 4 + 24 = 28 ≤ 30 with margin. In general: submission interval + 24 h must stay within the SLA.
- **Failures:** resubmit **only the failed** requests (found by `custom_id`), **modified** where needed. For example, **split documents into chunks** if they exceeded the context limit.
- **Refine the prompt on a sample set first**, then batch the full volume. A higher first-pass success rate means fewer costly resubmissions.

---

## 4.6 Multi-instance and multi-pass review

- **Self-review is weak.** The model that generated the code still has its own reasoning in context, so it's unlikely to question its own decisions.
- **An independent instance works better.** A second Claude instance **without the generator's reasoning context** catches subtle issues better than "please review your own work" instructions or **extended thinking**.
- **Multi-pass:** per-file passes for local issues, plus a separate **integration pass** for cross-file data flow. This avoids attention dilution **and contradictory findings**. ⚠️ Run the per-file passes in parallel, and the integration pass **after** them, using their findings.
- **Verification pass:** the model reports a **confidence** with each finding, so the findings can be **routed** for review (calibrate the confidence against labelled data, see 5.5).

---

## Also good to know (not in the guide's list, but they come up in scenarios)

- ⚠️ **Dynamic per-request data goes in the user turn.** The system prompt stays static, which keeps caching working and keeps policy separate from data.
- ⚠️ **Prompt injection:** wrap untrusted content in tags (it's data, not instructions) **and** remove dangerous tools from the step that reads it.
- **XML tags** separate the parts of a prompt (instructions, documents, examples).
- **Prefill:** start the assistant's reply yourself to control how it opens or its format.
- **Chain-of-thought** helps with multi-step reasoning. It's not the fix for format inconsistency (that's few-shot).

---

## Common traps and exam angles

**4.1 Review criteria = checkable conditions**
- ⚠️ **Review criteria = checkable conditions.** A reportable issue must be something a reviewer can **verify against the code**: "the function returns null where its type says non-null", "the query is built from user input", "the code contradicts the documented contract". ❌ "Only report issues you're confident about" or "be strict" gives Claude no rule. **Test:** could someone confirm the finding by checking one stated condition, without judging how sure it feels?

**4.3 How tool-based structured output actually works**
- **Concept.** You define a "tool" such as `record_invoice` that is **never executed**. Its `input_schema` is only the output format. Claude reads the document **and** fills the schema in **one response**. Your code reads `tool_use.input`, which is already parsed JSON. Nothing is sent back to Claude.
- **Deciding detail:** the schema alone isn't enough. With `tool_choice: "auto"`, Claude can still answer in prose. Defining the tool **plus forcing it** (or `"any"`) is what guarantees structured output.
- **In an agent loop:** use `auto` while Claude researches with its other tools, then **force** the extraction tool **on the final turn**. Forcing it from the start would stop Claude calling the tools it needs first.
- **Trap options:** "put the JSON schema in the system prompt and ask for JSON only" (that's a request, not enforcement); "post-process the text with a regex/JSON repair step".

**4.3/4.4 Semantic errors in valid JSON: what NOT to choose**
- **Concept.** The JSON parses, but a value is wrong: totals don't add up, a value is in the wrong field, or the category is wrong.
- **Deciding detail:** it's a meaning problem, so fix it with **validation in code + retry with the specific error**, or with cross-check fields such as `calculated_total`. It is not a schema problem.
- **Trap options:** "make the schema stricter / add more required fields" (more required fields → **more fabrication**); "switch to prompt-only JSON".

**4.1 vs 4.6: self-reported confidence for *filtering* vs *routing***
- **Concept.** 4.1: "only report findings above 0.8 confidence" is **confidence-based filtering**, and it doesn't improve precision. Use **explicit report/skip criteria** instead. 4.6: having the model report confidence **with each finding**, so findings can be **routed** to human review (after calibration), is valid.
- **Deciding detail:** *drop* findings by self-confidence → ❌. *Route* findings by calibrated confidence → ✅.

**4.5 Application traps in batch questions**
- "Use batch for the pre-merge check to save 50%" ❌: the check is blocking, so use the synchronous API.
- "Batch the agent workflow that needs tool results mid-task" ❌: a batch request can't run tools and continue.
- "Resubmit the entire batch after some failures" ❌: resubmit only the failed `custom_id`s, modified (for example, chunked).
- "Match results by order" ❌: they come back in **any order**, so match by `custom_id`.

**4.6 Application traps in review-architecture questions**
- "Add 'review carefully' to the same session" or "enable extended thinking" ❌ → use an **independent instance** without the generator's context.
- "One pass over all 14 files" ❌ → attention dilution and contradictory findings. Use **per-file passes plus an integration pass**.

**4.2 One more few-shot use the guide lists:** ambiguous-case examples for **branch-level test-coverage gaps**, showing which uncovered branch matters and why.

---

## Cheat sheet

```
Vague ("be sure", "conservative") ✗ → explicit report/skip criteria + severity levels with code examples.
Halo effect: one noisy category lowers trust in ALL. Fix: temporarily disable it, keep the precise ones, improve, re-enable.
Inconsistent despite instructions → few-shot (2–4, targeted at ambiguous cases, with why-not-the-alternative).
Few-shot also fixes: format, false positives, varied doc structures, null required fields, hallucination.
Critical rule → hook, not few-shot.
tool_use + schema = no syntax errors; semantic errors remain.
auto = may text; any = must call some tool (doc type unknown); forced = that tool first.
Field may be absent → optional/nullable (else fabrication). Enum + "unclear"; "other" + detail.
Retry = doc + failed output + specific errors. Info absent from source → retry useless.
calculated_total vs stated_total; conflict_detected; detected_pattern for dismissal analysis.
Batch: 50% off, ≤24h, no SLA, no mid-request tools, custom_id. Overnight yes, pre-merge no.
Batch SLA: interval + 24h ≤ SLA. Resubmit failures only (chunk if too long). Tune the prompt on a sample first.
Self-review weak → independent instance (beats self-review and extended thinking).
Per-file passes ∥, then integration pass on their findings.
Structured output = tool defined (never run) + FORCED/any tool_choice; read tool_use.input. Agent: auto → force on final turn.
Self-confidence: FILTER by it ✗ (use criteria); ROUTE by calibrated confidence ✓. Semantic error → validate + retry, not stricter schema.
```

## Self-check
1. Rewrite "only report important issues" for a security-focused reviewer.
2. Why does a noisy "naming" category make developers ignore real SQL-injection findings? Name the effect.
3. An invoice schema has a required `po_number`, and some invoices have none. What goes wrong, and what's the fix?
4. Extraction fails because the contract refers to "Appendix B", which wasn't provided. Will retrying with error feedback help?
5. Your SLA is 36 hours and batch processing takes up to 24 hours. What is the longest gap allowed between batch submissions?
