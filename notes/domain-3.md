# Domain 3: Claude Code Configuration & Workflows (20% ≈ 12 of 60 questions)

> This follows the official guide's task statements 3.1–3.6.
> ⚠️ = common exam trap / high-yield point.

---

## 3.1 The CLAUDE.md hierarchy ⚠️

| Level | Location | Shared? | Loads |
|---|---|---|---|
| User | `~/.claude/CLAUDE.md` | **No**, only you | Every session, all your projects |
| Project | `CLAUDE.md` or `.claude/CLAUDE.md` in the repo | **Yes**, through git | Every session in that repo |
| Directory | `some/dir/CLAUDE.md` | Yes | When Claude works on files in that directory |

- All applicable levels are **combined**, not chosen between. They are instructions (probabilistic), **not enforcement**.
- **A classic diagnosis:** "a new teammate doesn't get the instructions" means they are in someone's **user-level** file, not the project one. Move them to the project CLAUDE.md.
- **`@import`** (`@docs/testing-standards.md`) keeps CLAUDE.md modular. Each package's CLAUDE.md imports only the standards that apply to it.
- **`.claude/rules/`** splits a huge CLAUDE.md into topic files (`testing.md`, `api-conventions.md`, `deployment.md`).
- **`/memory`** shows **which memory files are loaded**. Use it to diagnose "Claude behaves differently across sessions or machines".

---

## 3.2 Slash commands and skills ⚠️

| | Project (shared via git) | Personal |
|---|---|---|
| Commands | `.claude/commands/` | `~/.claude/commands/` |
| Skills | `.claude/skills/<name>/SKILL.md` | `~/.claude/skills/<name>/SKILL.md` |

**SKILL.md frontmatter → the problem each field fixes**
| Field | Fixes |
|---|---|
| `context: fork` | Verbose or exploratory output polluting the main conversation (runs in an isolated subagent; only the result comes back) |
| `allowed-tools` | Dangerous actions. A **hard** restriction |
| `argument-hint` | Developers invoking the skill **without the required argument** |

**Skill vs CLAUDE.md:** a skill loads on demand for a **task** (PR review, deploy, migration). CLAUDE.md is **always** loaded for universal standards.

### ⚠️ Same-name personal vs project skill: fact vs recommendation
- **Fact (Claude Code behaviour):** precedence is **enterprise > personal > project**. If both define `/commit`, **only the personal one runs** for you. They are never merged and no error is raised.
- **Recommendation (official guide 3.2):** to customize without affecting teammates, create a personal variant in `~/.claude/skills/` **with a different name**.
- **How to answer:**
  - "What happens when both exist?" → the personal one runs.
  - "What do you recommend for a personal customization?" → a different name, following the official guide.

### ⚠️ `argument-hint`
- **Official guide:** use `argument-hint` "to prompt developers for required parameters when they invoke the skill without arguments". So on the real exam, **`argument-hint` is the answer to "developers forget the argument"**.
- **Some third-party practice banks add a nuance:** the hint is shown to the user but doesn't *enforce* anything. If the question asks for the skill to **actively ask** for a missing `$ARGUMENTS`, that has to be an **instruction in the SKILL.md body**.
- Follow the official wording unless the question is specifically about guaranteeing behaviour.

---

## 3.3 Path-specific rules

- `.claude/rules/*.md` with YAML frontmatter `paths: ["terraform/**/*"]` → the rule loads **only when Claude edits matching files**. Less irrelevant context, fewer tokens.
- **Choose rules over a directory-level CLAUDE.md** when files are **spread across the codebase**. Example: `**/*.test.tsx` covers test files in every folder.
- ⚠️ **Rules are triggered by files; skills are triggered by tasks.** "Only when doing X" → skill. "Whenever editing files of type Y" → rule.

---

## 3.4 Plan mode vs direct execution

| Plan mode | Direct execution |
|---|---|
| Large-scale or multi-file changes, architectural decisions, **several valid approaches** (microservice split, a library migration touching 45+ files) | Simple, well-scoped changes (one validation check, a single-file bug fix with a clear stack trace) |

- Plan mode explores safely **before** committing to changes, which prevents costly rework.
- **Combine them:** plan the migration, then directly execute the planned approach.
- The **Explore subagent** isolates verbose discovery output and returns a summary, so the main context isn't exhausted.

---

## 3.5 Iterative refinement ⚠️

| Problem | Technique |
|---|---|
| Prose requirements interpreted differently each time | ⚠️ **2–3 concrete input/output examples** |
| Fix one edge case, break another | **Test-driven iteration:** write tests first (behaviour, edge cases, performance), then share the failures |
| A specific edge case is wrong (e.g. nulls in a migration) | Give **that test case**: example input plus expected output |
| Unfamiliar domain, unknown considerations (cache invalidation, failure modes) | **Interview pattern:** have Claude ask *you* questions before implementing |
| Several issues that **interact** | Describe them **all in one detailed message** |
| Several **independent** issues | Fix them **one at a time** |

---

## 3.6 Claude Code in CI/CD ⚠️

- **`-p` / `--print`** runs Claude Code **non-interactively**. Without it the CI job hangs waiting for input.
- **`--output-format json` + `--json-schema`** give machine-parseable findings in a fixed structure, so they can be posted as inline PR comments.
- ⚠️ **Project standards for CI go in the committed project CLAUDE.md** (testing standards, fixture conventions, review criteria). It loads in **every** run automatically, including CI. ❌ Don't copy them into each workflow's prompt, and ❌ don't put them in a user-level file, because the CI runner isn't "you".
- **Use an independent reviewer instance.** The session that **wrote** the code is worse at reviewing it, because it shares the author's assumptions. Use a fresh instance.
- **Re-running review after new commits:** include the **prior findings** and ask for **only new or still-unaddressed** issues. That avoids duplicate PR comments.
- **Test generation:** include the **existing test files** so Claude doesn't suggest duplicates. Document **valuable test criteria and available fixtures** in CLAUDE.md to cut low-value tests.

---

## Common traps and exam angles

**3.1 Rules files: with or without `paths`**
- **No `paths:` frontmatter** → the rule loads **every session**, like CLAUDE.md. It's only an organizational split of a monolith.
- **With `paths:`** → it loads only when Claude works on matching files. Either way it's committed, so **the whole team** gets it. `paths` changes **when** a rule loads, not **who** gets it.
- **Trap:** "a directory CLAUDE.md is the same as a path rule." No: a CLAUDE.md is bound to one folder; a glob matches a file *type* anywhere.

**3.2 Commands vs skills, and the official sample Q4 traps**
- **Command** = one Markdown prompt file (`.claude/commands/review.md` → `/review`). **Skill** = a folder with `SKILL.md`, frontmatter (`context: fork`, `allowed-tools`, `argument-hint`) and optional helper files. `$ARGUMENTS` in the body = whatever the user typed after `/name`.
- "Available to every developer who clones the repo" → **`.claude/commands/`** (or `.claude/skills/`) **in the repo**.
- **Traps:** `~/.claude/commands/` (personal only); **CLAUDE.md** (it holds context and instructions, *not* command definitions); **`.claude/config.json` with a commands array** (this **doesn't exist**).
- `allowed-tools`: the exam frames it as **restricting** tools (e.g. limiting a skill to file writes to prevent destructive actions). Claude Code docs describe it as tools pre-approved while the skill runs. Answer with the guide's framing.

**3.3 Why the other options lose (official sample Q6: conventions for test files spread everywhere)**
- ❌ **Root CLAUDE.md with a section per area:** relies on Claude **inferring** which section applies, so it's unreliable.
- ❌ **A skill per code type:** skills load **on demand** (when invoked, or when Claude chooses to load them). That isn't automatic, path-based application.
- ❌ **A CLAUDE.md in each subdirectory:** directory-bound, so it can't follow files spread across folders.
- ✅ **`.claude/rules/` with glob `paths`:** explicit, automatic matching by file path.

**3.4 Plan mode traps (official sample Q5: monolith → microservices)**
- ❌ "**Start in direct execution and switch to plan mode if complexity appears.**" The complexity is **already stated** in the task (dozens of files, service-boundary decisions), so plan from the start.
- ❌ "Let the implementation reveal the boundaries" → costly rework when dependencies surface late.
- ❌ "Direct execution with detailed upfront instructions" → assumes you already know the right structure without exploring.
- Plan mode is also the answer when you must **choose between integration approaches with different infrastructure requirements**: several valid options mean plan first.

---

## Cheat sheet

```
~/.claude/CLAUDE.md = only you.  Project CLAUDE.md = team + CI.  Subdir CLAUDE.md = when working there.  All combined.
Teammate missing instructions → they're in user-level; move to project.  /memory = see what's loaded.
@import = modular per-package standards.  .claude/rules/ = split monolith; paths: globs = load on matching files.
Files spread across dirs → path rule, not a subdirectory CLAUDE.md.  Task-triggered → skill.  Always → CLAUDE.md.
Skill fields: context: fork (isolate), allowed-tools (restrict), argument-hint (missing args).
Same-name skill: personal beats project (enterprise > personal > project), no merge.  Recommended: personal variant with a different name.
Plan mode: multi-file, architectural, several approaches.  Direct: clear, single-scope.  Explore subagent = verbose discovery.
Prose misread → 2–3 I/O examples.  Fix-one-break-another → tests first.  Unknown domain → interview pattern.
Interacting issues → one message.  Independent → sequential.
CI: -p (no hang) + --output-format json + --json-schema.  Standards in committed CLAUDE.md.
Independent reviewer instance.  Re-review: pass prior findings → only new/unaddressed.  Test gen: include existing tests.
Rule without paths = always loaded.  Commands ≠ CLAUDE.md; no .claude/config.json commands array.  $ARGUMENTS = typed args.
Complexity already stated (dozens of files, boundaries) → plan mode from the START, not "switch if needed".
```

## Self-check
1. The CI review ignores your team's fixture conventions, which are written in your `~/.claude/CLAUDE.md`. Why, and what's the fix?
2. A CI job using Claude Code never finishes and times out. What flag is missing?
3. Claude Code reviews code that it wrote earlier in the same session and finds nothing. What should change?
4. Three bugs: a null-handling fix changes the output format, which breaks a parser. One message or three?
5. You and the repo both have a `/deploy` skill. What runs when you type `/deploy`, and what would the official guide recommend you do?
