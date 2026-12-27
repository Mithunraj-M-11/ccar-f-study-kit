# Domain 2: Tool Design & MCP Integration (18% ≈ 11 of 60 questions)

> This follows the official guide's task statements 2.1–2.5.
> ⚠️ = common exam trap / high-yield point. 2.5 (built-in tools) and 2.4 (MCP) are the areas candidates most often trip on.

---

## 2.1 Tool descriptions are how Claude chooses tools

**Concept.** Claude picks a tool mainly from its **description**. A minimal or overlapping description leads to unreliable choices.

A good description includes:
- what the tool does
- its input formats
- example queries
- edge cases
- **when to use it vs similar tools** (its boundaries)

**Fixes, from smallest to biggest**
1. **Improve the descriptions** first. ⚠️ The typical clue is "descriptions are minimal and similar".
2. **Rename plus a differentiated description** to remove overlap. Example: `analyze_content` becomes `extract_web_results`.
3. **Split a generic tool** into purpose-specific tools with clear input/output contracts. Example: `analyze_document` becomes `extract_data_points`, `summarize_content` and `verify_claim_against_source`.

**Hidden trap: system prompt wording.** A keyword-heavy instruction (for example "always *analyze* everything carefully") can pull Claude towards a tool *named* `analyze_…`, overriding a good description. Check the system prompt for wording like that.

---

## 2.2 Structured errors from MCP tools

- MCP tools report failures with **`isError: true`** plus structured fields:
  - `errorCategory` (transient / validation / business / permission)
  - `isRetryable`
  - a human-readable message
- A generic "Operation failed" leaves the agent unable to choose between retrying, fixing the input, or escalating.
- **Business errors** get `retryable: false` plus a **customer-friendly explanation**, so the agent can explain the policy to the customer.
- ⚠️ **An access failure is not an empty result.** "Search timed out" (needs a retry decision) is different from "the search worked and found 0 matches" (a valid answer). Don't let either look like the other.
- Subagents recover locally from transient errors, and propagate only what they can't fix, together with what they attempted and any partial results.

---

## 2.3 Distributing tools and `tool_choice`

- **Too many tools degrades selection.** 18 tools is worse than 4–5. Give each agent only the tools for its role.
- An agent with tools outside its specialty **misuses them**. Example: a synthesis agent starts doing web searches.
- ⚠️ **Constrain rather than remove.** Example: replace `fetch_url` with `load_document`, which validates document URLs.
- ⚠️ **Scoped cross-role tool for frequent needs.** Example: give synthesis a limited `verify_fact` tool, and route complex cases through the coordinator. (Least privilege plus an escalation path.)

**`tool_choice` options**
| Value | Effect | Use when |
|---|---|---|
| `"auto"` (default) | Claude may call a tool or answer in text | Normal agent turns |
| `"any"` | Claude **must call some tool** | You need structured output, never chat text |
| `{"type":"tool","name":"X"}` | Claude **must call X** | X must run first (e.g. `extract_metadata` before enrichment), then later steps happen in follow-up turns |

---

## 2.4 MCP servers in Claude Code and agents ⚠️

| Where | Scope | Use for |
|---|---|---|
| **`.mcp.json`** in the project (committed) | **Shared with the team** | Team tooling. Secrets go in as **`${ENV_VAR}`**, never literal tokens |
| **`~/.claude.json`** (user) | **Only you**, across your projects | Personal or experimental servers |

- **All configured servers' tools are discovered when Claude Code connects, and are all available at once.** You don't "switch servers".
- **MCP resources** expose **content catalogs** (issue summaries, documentation trees, database schemas) so the agent can see what exists **without making exploratory tool calls**. If the scenario says "the agent wastes calls listing or searching for what's available", the answer is resources.
- **Agent prefers built-in Grep over a better MCP tool?** **Improve the MCP tool's description** (its capabilities and outputs). Don't remove Grep.
- **Community servers for standard integrations** (Jira, GitHub). Build a **custom** server only for workflows unique to your team.

---

## 2.5 Built-in tools ⚠️

| Tool | Does | Never does |
|---|---|---|
| **Glob** | Matches file **paths/names** (`**/*.test.tsx`) | Read contents, run anything |
| **Grep** | Searches file **contents** (callers, imports, error messages) | Match by filename alone |
| **Read** | Loads a whole file | |
| **Edit** | Replaces **one unique** text span in place | Relocate text, reflow a whole file, handle a non-unique match |
| **Write** | **Replaces the entire file** with what you send | Patch one section: sending only a section **truncates the rest** |
| **Bash** | **Runs** commands (tests, builds) and captures stdout/stderr | |

**Edit vs Write** ⚠️
| Change | Tool |
|---|---|
| Small, isolated change with a unique anchor | **Edit** |
| Anchor text isn't unique | Add surrounding context to make it unique; otherwise **Read + Write** |
| **Sweeping change**: re-indent a 900-line file, rename throughout, **move or consolidate** scattered code | **Read, then ONE Write with the complete new file** |
| ❌ Many small Edits, one per line | Slow, fragile, and can't move content |
| ❌ Write with only the changed section | **Deletes everything else in the file** |

**Search patterns**
- **All callers of a function:** Grep, because they live in files with any name. ⚠️
- **All dependents of a package:** one Grep pattern covering `from 'x'`, `require('x')` and `import('x')`. ⚠️
- **Usages through re-exporting wrapper modules:** find all **exported names** first, then Grep for each one. ⚠️
- **Learn a codebase incrementally:** Grep for entry points, then Read to follow imports. Don't read every file up front.

**Ask yourself:** is the match on the **name** (Glob), the **content** (Grep), or do I need to **run** something (Bash)? Is the change **one spot** (Edit) or **most of the file** (Read + Write)?

---

## Common traps and exam angles

**2.4 MCP scopes: there are three, and a precedence order** ⚠️
| Scope | How it's added | Stored in | Who gets it |
|---|---|---|---|
| **Local** (the default) | `claude mcp add ...` | `~/.claude.json`, under **this project** | Only you, only this project, not in git |
| **Project** | `--scope project` | `.mcp.json`, committed | The whole team |
| **User** | `--scope user` | `~/.claude.json` | Only you, in all your projects |
- **Same server name in two scopes → local > project > user.** The winner is used **whole**; no fields are merged.
- ❌ Traps: "the committed project file wins" and "the two definitions are merged".
- Same pattern as skills: on a name collision, the more personal definition wins outright.

**2.2 What the agent should do for each error category** (that's why the category is in the error)
| Category | Example | Agent's next step |
|---|---|---|
| Transient | Timeout, service unavailable | Retry (`isRetryable: true`), locally in the subagent first |
| Validation | Bad date format, missing field | **Fix the input** and call again. Retrying unchanged won't help |
| Business | Refund over policy limit | Don't retry. Explain the policy to the customer, or escalate |
| Permission | 403 on a record, token scoped too narrowly | Don't retry. Escalate or ask for access |
- The deciding detail is that structured metadata **prevents wasted retries**. A generic "Operation failed" leads the agent to retry errors that can never succeed.
- ⚠️ Memory aid: there are **four** categories. *Transient = try again. Validation = fix the input. Business = explain the rule. Permission = get access.*

**2.3 `"any"` vs forcing one tool, in an agent loop**
- `"any"` guarantees **a** tool call, but Claude still chooses **which** one. If one specific tool must run, force it by name.
- Force a tool **only for the turn that needs it** (for example the first, `extract_metadata`), then go back to `"auto"` in follow-up turns. If you force it on every turn, Claude can never call anything else or finish.
- ❌ Trap: "put 'always call extract_metadata first' in the system prompt". That's probabilistic; `tool_choice` enforces it.

**2.4 Resources vs tools**
- **Resource** = read-only content the agent can **see is available** (a catalog, schema or doc tree). **Tool** = an action the agent **calls** (search, create, update).
- Deciding detail: "the agent makes many list or search calls just to find out what exists" → expose a **resource**. "The agent needs to do something" → a **tool**.

**2.1 Tool misrouting: rule out the bigger fixes**
- When two tools have overlapping descriptions, the smallest fix that solves the root cause is to **rewrite the descriptions** (or rename them and differentiate).
- ❌ Traps: adding a separate routing classifier, putting few-shot routing examples in the prompt, or merging everything into one generic tool. These are bigger or indirect changes, and the root cause (the descriptions) would remain.

---

## Cheat sheet

```
Selection problem → fix descriptions → rename/differentiate → split generic tools. Check the system prompt for keyword pulls.
Errors: isError + errorCategory + isRetryable + message. Business error → retryable:false + customer-friendly text.
Access failure ≠ empty result.
4–5 tools per agent. Constrain (load_document), don't remove. Scoped verify_fact + coordinator for complex cases.
tool_choice: auto = may call; any = must call some tool; {"type":"tool","name"} = must call that tool first.
.mcp.json = team, committed, ${TOKEN}.  ~/.claude.json = personal.  All servers' tools available at once.
Resources = catalogs, so fewer exploratory calls.  Agent ignores a better MCP tool → improve its description.
Community server for Jira/GitHub; custom only for team-unique workflows.
Glob = names. Grep = contents. Bash = run. Edit = one unique span. Write = WHOLE file.
Sweeping or moving change → Read + one full Write. Non-unique anchor → more context, else Read + Write.
MCP name collision: local > project > user, whole entry, no merge.  Validation error → fix input; business/permission → don't retry.
"any" = some tool (Claude picks); force by name for one turn, then back to auto.  Resource = see what exists; tool = act.
```

## Self-check
1. A tool returns `[]` after a database timeout. What's wrong with that, and what should it return?
2. You must guarantee Claude calls `extract_metadata` before anything else. Which `tool_choice` value?
3. Teammates need a GitHub MCP server; each has their own token. Which file, and how is the token referenced?
4. Convert a 700-line file from tabs to spaces. Edit or Write, and what must the Write contain?
5. Find every caller of `format_currency`, which is re-exported as `fmtCurrency` and `money` by two wrapper modules. What are the steps?
