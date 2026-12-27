# CCAR-F study kit: Claude Certified Architect – Foundations

This kit takes you from zero to exam-ready for **Claude Certified Architect – Foundations (CCAR-F)**. It has:
- one study note per exam domain
- a local exam simulator with 31 original drill questions
- a guided study path through the best free and third-party resources, each credited and linked

**The core of this kit is [`guide_en.md`](https://github.com/paullarionov/claude-certified-architect/blob/main/guide_en.md): it's the primary study text.** The notes here consolidate it, and every other resource is secondary.

The approach that works: **learn the concepts first, then practise applying them to long scenario questions.** The real exam rewards picking the *right reason*, not just recognizing terms.

> **About third-party material:** this repo contains only original work (notes, simulator, drills, README). The official guide, the main study text, the mock exam and the articles belong to their authors. They're **credited and linked, not copied**. Get them from the links in [Study resources](#study-resources).

---

## The exam at a glance (official exam guide v1.0)

| | |
|---|---|
| Questions | **60**, from **4 of 6** scenarios picked at random |
| Time | **120 minutes**, so about 2 minutes per question |
| Format | Multiple choice, plus multiple-response ("select TWO"). Each item says how many to pick |
| Pass mark | **720** on a 100–1000 scaled score. This is *not* the same as 72% correct |
| Price / validity | $125; the certificate is valid for 12 months |
| Booking | Through the Anthropic Partner Academy, then Pearson VUE (online proctored). Reportedly only for Claude Partner Network companies |

| Domain | Weight |
|---|---|
| D1 Agentic Architecture & Orchestration | 27% |
| D3 Claude Code Configuration & Workflows | 20% |
| D4 Prompt Engineering & Structured Output | 20% |
| D2 Tool Design & MCP Integration | 18% |
| D5 Context Management & Reliability | 15% |

The six scenarios are Customer Support Resolution Agent, Code Generation with Claude Code, Multi-Agent Research System, Developer Productivity with Claude, Claude Code for Continuous Integration, and Structured Data Extraction.

When sources disagree, **trust the official exam guide** (see [Study resources](#study-resources)).

---

## What's in this repo

```
notes/    one revision note per domain: domain-1.md … domain-5.md (original)
quiz/     local exam simulator + 31 original drill questions (original)
docs/     a short syllabus summary and a raw link list
          (put the third-party files you download here too; they're git-ignored)
```

## Study resources

**Priority:** `guide_en.md` is the **one primary resource**. Read it fully. Everything else is **secondary**: the official guide is for a first skim and as the tie-breaker, the mock and CertSafari are for practice, and the articles and summary are optional. Each resource is listed with what it contains, when to use it and when to skip it. **None of the third-party files is included in this repo**; use the links.

| Resource | What it contains | Use it when | Skip it when |
|---|---|---|---|
| ⭐ **PRIMARY:** **`guide_en.md`**, a community study guide by paullarionov. Get it from [github.com/paullarionov/claude-certified-architect](https://github.com/paullarionov/claude-certified-architect/blob/main/guide_en.md) | **The main study text** (about 3,400 lines). **Part I** has 13 theory chapters (API, tools, Agent SDK, MCP, Claude Code, prompting, Batches, decomposition, escalation, errors, context, provenance, built-in tools). **Part II** covers the per-domain task statements. It also has 12 explained sample questions, a 76-question practice test, 4 hands-on exercises, the out-of-scope list and a tech appendix | **Your primary learning source**: read Part I in order, then Part II and the practice material | Never skip it. If time is short, read Part I and do the practice test |
| Secondary: **Official exam guide v1.0** (Anthropic). Get it from the [official prep course on the Anthropic Partner Academy (Skilljar)](https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification) | Format, the 6 scenarios, the 5 domains with all 30 task statements (each a list of "Knowledge of" and "Skills in" items), sample questions with explanations, the technology appendix and the out-of-scope list | **At the start**, skim it to see what's tested. **Any time sources disagree**, it's the tie-breaker | Don't treat it as a textbook. It lists *what* is tested, not *how things work* |
| Secondary: **CCAR-F Practice Questions, a 60-question mock** by Matthew Purcell. Get it from [his LinkedIn](https://www.linkedin.com/in/purcellmatthew/) (shared as a document post) | A full mock (6 scenarios × 10) with the answer key and rationales at the end | **After you've studied**, as a timed readiness check. Load it into the simulator (below) so the answer key isn't in view | Before you've studied. You'll only waste fresh questions. The style is direct concept recall, a bit easier than the real exam |
| Secondary: **"Claude Certified Architect Foundations: 200-Question Flashcard Deck"**, shared on LinkedIn (original author unknown; search LinkedIn for the title) | 200 short recall questions grouped by domain (D1 45, D2 36, D3 40, D4 40, D5 39), with the answers marked ✓ | Quick recall drills on one domain after reading its chapters, or on a commute | As a mock or to score yourself, since the answers are visible. Low priority if time is short |
| Secondary: **"Claude Certified Architect Foundations: A Complete Beginner-Friendly Guide (Part I: Theory Foundations)"** by Deep concept, in [Let's Code Future on Medium](https://medium.com/lets-code-future). Search the title there; it's a member-only story | A gentle theory introduction to the same topics | You're **new** to LLM APIs and agents. Read it before or alongside `guide_en.md` Part I | You're already comfortable with the Claude API and agents |
| Secondary: **"How I Got Claude Certified in 90 Minutes (And How You Can Too)"** by [Nayan Paul on Medium](https://medium.com/@nayan.j.paul) | One candidate's exam strategy and mental models | Once, **in the last few days**, for strategy and mindset | As a source of facts. It's one person's experience |
| Secondary: **[CertSafari](https://www.certsafari.com/anthropic/claude-certified-architect-foundations)** practice bank | 435+ application-style questions with per-option explanations, filterable by subdomain, plus a 60-question timed simulation | **The closest style to the real exam.** Use it after the notes; aim for ≥ 80% on its simulation before booking | Before you've learned the concepts |
| Secondary: [`docs/chatgpt_summary_guide.md`](docs/chatgpt_summary_guide.md) (in this repo) | A short AI-generated summary of the syllabus | You want a 10-minute overview before starting | Checking facts. It can be wrong, and the official guide wins |
| Secondary: [`docs/important_links.txt`](docs/important_links.txt) (in this repo) | The raw link list | (The same links are in [Links](#links) below, cleaned up) | Usually; use the README links |

**To use them with the simulator,** save the files into `docs/`. Everything there is git-ignored except the two files above:
- `guide_en.md` → save as `docs/guide_en.md`. This turns on the 76-question **Practice test** set.
- Purcell's mock PDF → run `pip install pypdf`, then `python quiz/build_mock.py path/to/the-mock.pdf`. This creates the **60-question mock** set.

---

## Recommended study path

### Step 1: Know what's tested (30 min)
Skim the **official exam guide** (see [Study resources](#study-resources)). Pay attention to the **5 domains, the 30 task statements (1.1–5.6)** and the sample questions. Don't try to learn it yet; just see the shape.

### Step 2: Learn the concepts with `guide_en.md` Part I (the main text)
Read the 13 chapters in order, because each one builds on the last:

| # | Chapter | Domains |
|---|---|---|
| 1 | API fundamentals | all |
| 2 | Tools & `tool_use` | D2, D4 |
| 3 | Agent SDK | D1 |
| 4 | MCP | D2 |
| 5 | Claude Code configuration | D3 |
| 6 | Prompt engineering | D4 |
| 7 | Message Batches API | D4 |
| 8 | Task decomposition | D1 |
| 9 | Escalation & human-in-the-loop | D5 |
| 10 | Multi-agent error handling | D1, D5 |
| 11 | Context management | D5 |
| 12 | Provenance | D5 |
| 13 | Built-in tools (Read/Write/Edit/Bash/Grep/Glob) | D2 |

If you're new to all of this, the beginner-friendly Medium guide (in [Study resources](#study-resources)) is a gentler first pass.

### Step 3: Consolidate with the domain notes
After the chapters, read [`notes/domain-1.md`](notes/domain-1.md) to [`notes/domain-5.md`](notes/domain-5.md). Each note:
- follows the official task statements for its domain
- explains each concept from first principles, with the **deciding detail** and the **trap option**
- ends with a **Common traps and exam angles** section, a **cheat sheet** and a 5-question **self-check**

⚠️ marks common exam traps and high-yield points.

### Step 4: Practise, first on concepts, then on application
1. **`guide_en.md` Part II:** the worked sample questions and the practice test.
2. **The simulator** (below): the practice test, topic drills, then the **60-question mock, timed**.
3. **[CertSafari](https://www.certsafari.com/anthropic/claude-certified-architect-foundations):** longer, application-style questions with per-option explanations, filterable by subdomain. **This style is the closest to the real exam.** Aim for **≥ 80%** on its 60-question simulation before booking.

After each mock, **review every question, including the ones you got right**. Check that your *reason* was right, not just your pick. A lucky right answer is a hidden miss.

### Step 5: Final revision (the day before)
For each domain, read the **Common traps** section, then the **cheat sheet**. That's about 10 minutes per domain. Don't take new mocks the day before; rest instead.

---

## Exam simulator (`quiz/`)

### Why it exists
Most practice questions come as Markdown or PDF, and that format makes them poor practice for the real exam:
- **The answers sit right there.** A PDF's answer key is a scroll away. It's too easy to peek, even without meaning to.
- **No exam conditions.** There's no timer, no "select TWO" handling, no flagging, and no feel for whether you're at 2 minutes per question.
- **No record.** You can't see your score per domain, or whether you're improving across attempts.

The simulator turns the same questions into an **exam-like, timed test that you can't peek at**:
- Scoring happens on a small local server, so the correct answers never reach the page until you submit.
- Multi-select items are scored all-or-nothing, as on the real exam.
- Every attempt is saved, so you can see your progress.

### Run it
```bash
python quiz/server.py        # then open http://localhost:8000
python quiz/server.py 8765   # or choose a port
```
Requires Python 3 only; there's nothing to install and no internet needed.

### Question sets
| Set | What it is | When to use it | Availability |
|---|---|---|---|
| **Topic drills** | 31 original questions on topics that commonly trip people up: error handling and propagation, root cause and least privilege, few-shot, Claude Code mechanisms, review trust and false positives, Message Batches, and mixed exam topics | After the notes, to tighten weak areas | ✅ Included |
| **Practice test** | The 76-question practice test from `guide_en.md`, grouped by scenario | After reading Part I, as your first scenario-style practice | Appears once you save `docs/guide_en.md` |
| **60-question mock** | Matthew Purcell's 60-question mock, converted. Real-exam length and timing | Once you feel ready, as a full timed readiness check | Appears once you run `quiz/build_mock.py` on the PDF |

See [Study resources](#study-resources) for where to get the two source files.

### Two modes
- **Full test:** all questions in the set, with a timer at 2 minutes per question. **Use this for mocks** and don't pause; pauses are allowed but counted in your history.
- **One scenario:** a single scenario's questions. **Use this for focused practice** after studying a topic.

### Suggested workflow
1. Read `guide_en.md` Part I → **Practice test, one scenario at a time**.
2. Read the domain notes → **Topic drills**.
3. Feeling ready → **60-question mock, full test**, at 90–120 seconds per question, without pausing.
4. After every attempt, open **Review**, tick **"Show only wrong / unanswered"**, and read each explanation. Then untick it and **check the ones you got right too**: was your *reason* right?
5. Look at the **per-domain table** and the **score trend** on the start page. Re-read the notes for any domain below about 75%.

### Features
- Flag for review (F)
- An answer grid showing answered, partly answered and flagged questions
- Pause (P)
- Keyboard shortcuts: 1–5 or A–E to select, ← → to move
- Per-scenario and per-domain results
- Attempt history, with a Review button per attempt
- A score-trend chart for each set
- Light and dark themes

### Good to know
- "Select TWO" items are scored **all-or-nothing**.
- Option order is shuffled each attempt, **except in the 60-question mock** and a few practice questions whose explanations refer to option letters. Don't hunt for answer-letter patterns; read every option.
- Your attempts are saved to `quiz/results/`. It's git-ignored, so your results stay on your machine.

---

## Studying with Claude Code (optional)

Open this folder in Claude Code and it reads [`CLAUDE.md`](CLAUDE.md) automatically, so Claude acts as your study tutor:
- It explains from first principles and treats the official guide as the source of truth.
- It quizzes you in exam style.
- It marks your **reasoning**, not just the letter you picked.

Try prompts like:
- "Explain the CLAUDE.md hierarchy from scratch"
- "Quiz me on domain 3, 5 questions"
- "Here's my answer and why. Is my reasoning right?"

It keeps your scores, weak spots and next step in **`my-progress.md`**. That file is git-ignored, so your progress stays private to you.

---

## Exam-day tips

- **Pace: 90–120 seconds per question.** Real questions are reportedly 1.5–2× longer than practice ones, with 2–3 plausible options.
- **Read the question line first** (*root cause? first step? most effective? which two?*), then the scenario, then **all** the options.
- When two options look right, ask: **which detail in the scenario rules one out?** Words like *always, must, despite instructions, without changing, only* usually decide it.
- Default tie-breakers:
  - the **smallest change that fixes the root cause**
  - **deterministic enforcement (hooks)** when a rule must never be broken
  - no extra machinery "just in case" when the scenario says the need won't arise
- **Stamina:** split the exam into 3 × 20 questions. Take a 20-second eyes-off-screen reset every 10, and **slow down deliberately from Q40**, when careless reading creeps in.
- Flag and move on; one hard question is worth the same as one easy one.
- Online check-in starts about 30 minutes early: selfie, ID photo and room photos. Clear your desk.

---

## Links

**Official (Anthropic)**
- Official prep course and guide (Skilljar): https://anthropic-partners.skilljar.com/claude-certified-architect-foundations-certification
- CCAR-F prep courses: https://anthropic-partners.skilljar.com/page/claude-certified-architect-foundations-prep-courses

**Study text and articles**
- `guide_en.md`, the community study guide by paullarionov: https://github.com/paullarionov/claude-certified-architect/blob/main/guide_en.md
- CCAR-F Practice Questions (60-question mock) by Matthew Purcell: https://www.linkedin.com/in/purcellmatthew/
- "Claude Certified Architect Foundations: 200-Question Flashcard Deck", shared on LinkedIn (original author unknown)
- "Claude Certified Architect Foundations: A Complete Beginner-Friendly Guide (Part I: Theory Foundations)" by Deep concept, Let's Code Future: https://medium.com/lets-code-future
- "How I Got Claude Certified in 90 Minutes (And How You Can Too)" by Nayan Paul: https://medium.com/@nayan.j.paul

**Practice**
- CertSafari, with practice questions and a 60-question exam simulation: https://www.certsafari.com/anthropic/claude-certified-architect-foundations
- aicertguides, with 30 lessons mapped to the task statements, plus mocks and drills: https://aicertguides.com/learn
- Claude Certification Guide: https://claudecertificationguide.com/

**Candidate experiences**
- r/ClaudeAI, "Passed the Claude Certified Architect Foundations": https://www.reddit.com/r/ClaudeAI/comments/1u43exm/passed_the_claude_certified_architect_foundations/
- r/ClaudeAI, "Passed CCAF on my second attempt": https://www.reddit.com/r/ClaudeAI/comments/1w04zq6/passed_ccaf_on_my_second_attempt_sharing_what/

Third-party sites aren't affiliated with Anthropic. Where they disagree with the official guide, follow the guide.
