The Claude Certified Architect – Foundations (CCAR-F) syllabus is divided into five exam domains. These are the official knowledge areas listed in the certification guide you shared.

A domain simply means a major subject area of the exam. The percentage tells you how much that subject contributes to the exam.

## 1. Official exam syllabus

| Domain                                    | Exam weight | What it covers                                                                                |
| ----------------------------------------- | ----------- | --------------------------------------------------------------------------------------------- |
| 1. Agentic Architecture & Orchestration   | 27%         | Designing agents, agentic loops, multi-agent systems, orchestration, subagents, and workflows |
| 2. Tool Design & MCP Integration          | 18%         | Designing tools, integrating MCP servers, tool selection, configuration, and error handling   |
| 3. Claude Code Configuration & Workflows  | 20%         | CLAUDE.md, custom skills, rules, hooks, plan mode, and Claude Code workflows                  |
| 4. Prompt Engineering & Structured Output | 20%         | Prompt design, few-shot examples, JSON schemas, structured outputs, validation, and retries   |
| 5. Context Management & Reliability       | 15%         | Managing context, handling failures, escalation, reliability, and human review                |

Source: CCAR-F Certification Guide, Version 1.0, July 2026.

## 2. What you will actually study in each domain

### Domain 1 — Agentic Architecture & Orchestration (27%)

This is the largest section.

- Agentic loops and execution flow.
- Tool-use cycles and stopping conditions.
- Coordinator and subagent architectures.
- Multi-agent orchestration.
- Parallel versus sequential execution.
- Context passing between agents.
- Fixed versus adaptive task decomposition.
- Session resume and session fork.
- Error propagation between agents.

### Domain 2 — Tool Design & MCP Integration (18%)

- Designing effective tool descriptions.
- Tool selection and tool-use strategies.
- MCP architecture and integration.
- MCP server configuration and scopes.
- Tool-choice modes: `auto`, `any`, and forced tool selection.
- Handling tool errors.
- Understanding built-in tools such as Read, Write, Edit, Bash, Grep, and Glob.

### Domain 3 — Claude Code Configuration & Workflows (20%)

- `CLAUDE.md` configuration and hierarchy.
- `.claude/rules/` and path-specific rules.
- Custom skills and slash commands.
- Hooks for enforcement and output normalization.
- MCP configuration in Claude Code.
- Plan mode.
- Team development workflows.
- Claude Code in CI/CD pipelines.
- Headless execution using `-p` and JSON output.

### Domain 4 — Prompt Engineering & Structured Output (20%)

- Effective prompt construction.
- Few-shot prompting.
- Structured data extraction.
- JSON schema and `tool_use`.
- Validation of model outputs.
- Retry strategies.
- Message Batches API.
- Human review for uncertain or incorrect outputs.

### Domain 5 — Context Management & Reliability (15%)

- Managing context across agent workflows.
- Explicit context passing.
- Handling failures and recovery.
- Escalation logic.
- Reliability strategies.
- Human-in-the-loop workflows.
- Provenance and traceability.

## 3. Practical scenarios used in the exam

The guide also describes six scenario themes. Four are randomly selected for your exam.

1. Customer Support Resolution Agent — designing an agent that resolves customer issues and escalates when necessary.
2. Code Generation with Claude Code — configuring Claude Code for software development.
3. Multi-Agent Research System — coordinating agents to research and combine information.
4. Developer Productivity with Claude — improving developer workflows using Claude.
5. Claude Code for CI/CD — integrating Claude Code into automated development pipelines.
6. Structured Data Extraction — extracting reliable structured information from unstructured inputs.

## 4. Exam structure

| Detail          | Official guide                        |
| --------------- | ------------------------------------- |
| Total questions | 60                                    |
| Duration        | 120 minutes                           |
| Scenarios       | 4 randomly selected from 6            |
| Question types  | Multiple-choice and multiple-response |
| Passing score   | 720 on a scaled score of 100–1000     |
| Validity        | 12 months                             |

## 5. How I suggest we approach preparation

I would use these five domains as our curriculum, rather than studying Claude generally.

The order I'd recommend is:

1. Agentic Architecture & Orchestration
2. Tool Design & MCP Integration
3. Claude Code Configuration & Workflows
4. Prompt Engineering & Structured Output
5. Context Management & Reliability

For each domain, we'll follow three steps:

- Understand: Learn the concepts and architecture.
- Implement: Build small practical examples.
- Evaluate: Solve scenario-based questions similar to the certification exam.

One important distinction: the percentages above are the official exam weights. The order I recommended is my suggested learning sequence, not an official Anthropic sequence.

The aim should be to understand why an architect would choose one design over another, not just memorize Claude terminology.