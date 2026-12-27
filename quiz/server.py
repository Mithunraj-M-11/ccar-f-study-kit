"""Local CCAR-F exam simulator.

Run:  python quiz/server.py [port]      (default port 8000)
Open: http://localhost:8000

Question sets:
- practice: the "Practice Test" section of docs/guide_en.md (parsed at startup)
- mock60:   quiz/data/mock60.json (built once by quiz/build_mock.py from the 60-question mock PDF)

Correct answers never leave the server until you submit. Each submitted attempt is
saved to quiz/results/ as JSON and Markdown; the start page lists them as history.
"""

import json
import random
import re
import sys
import uuid
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
GUIDE = ROOT.parent / "docs" / "guide_en.md"
MOCK = ROOT / "data" / "mock60.json"
GAP = ROOT / "data" / "gap31.json"  # 31 original drill questions on high-yield topics
RESULTS = ROOT / "results"
ATTEMPTS = RESULTS / ".attempts"
SECONDS_PER_QUESTION = 120  # real exam: 60 questions in 120 minutes
LETTERS = "ABCDE"
DOMAINS = {1: "Agentic Architecture & Orchestration", 2: "Tool Design & MCP Integration",
           3: "Claude Code Configuration & Workflows", 4: "Prompt Engineering & Structured Output",
           5: "Context Management & Reliability"}

Q_HEADER = re.compile(r"^## Question (\d+) \(Scenario: (.+?)\)\s*$")
OPTION = re.compile(r"^- ([A-D])\) (.*)$")
CORRECT_MARK = "**[CORRECT]**"
LETTER_REF = re.compile(r"\([A-D]\)|\b[B-D]\b|\bA (?:works|is|does|would|helps|fails|requires|adds|only)\b")

# The practice key says Q36's personal skill should reuse the team skill's name; the official
# exam guide says "personal variants in ~/.claude/skills/ with different names". Accept both.
ACCEPT_ALSO = {("practice", "q36"): {0: "Accepted: matches the official exam guide (personal variants use different names)"}}


def parse_practice_test(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    start = next(i for i, l in enumerate(lines) if l.strip() == "# Practice Test")
    end = next(i for i, l in enumerate(lines) if i > start and l.startswith("# ") and "Practice Test" not in l)

    questions, cur = [], None
    section = None  # stem | options | why
    for line in lines[start:end]:
        m = Q_HEADER.match(line)
        if m:
            cur = {"qid": f"q{int(m.group(1))}", "number": int(m.group(1)), "scenario": m.group(2).strip(),
                   "stem": [], "options": [], "correct": [], "why": [], "select": 1, "domain": None, "context": None}
            questions.append(cur)
            section = "stem"
            continue
        if cur is None or line.startswith("## ") or line.strip() == "---":
            if line.startswith("## "):
                cur, section = None, None
            continue
        m = OPTION.match(line)
        if m and section in ("stem", "options"):
            section = "options"
            text = m.group(2)
            if CORRECT_MARK in text:
                cur["correct"] = [len(cur["options"])]
                text = text.replace(CORRECT_MARK, "").strip()
            cur["options"].append(text.strip())
        elif line.startswith("**Why"):
            section = "why"
            cur["why"].append(re.sub(r"^\*\*Why [A-D]:\*\*\s*", "", line))
        elif section == "stem":
            cur["stem"].append(line)
        elif section == "why":
            cur["why"].append(line)

    for q in questions:
        q["stem"] = "\n".join(q["stem"]).strip()
        q["why"] = "\n".join(q["why"]).strip()
        # Explanations that cite options by letter ("(C) relies on...") would be wrong after shuffling.
        q["fixed_order"] = bool(LETTER_REF.search(q["why"]))
        assert len(q["options"]) == 4 and q["correct"], f"bad question {q['qid']}"
    return questions


def load_sets():
    sets = {}
    if GUIDE.exists():  # third-party file: download it into docs/ to enable this set (see README)
        sets["practice"] = {"title": "Practice test (guide_en)", "questions": parse_practice_test(GUIDE),
                            "unofficial": {"Conversational AI Architecture Patterns"}}
    if MOCK.exists():
        mock = json.loads(MOCK.read_text(encoding="utf-8"))
        for q in mock:
            q["fixed_order"] = True  # its rationales cite options by letter
        sets["mock60"] = {"title": "60-question mock (Purcell)", "questions": mock, "unofficial": set()}
    if GAP.exists():
        gap = json.loads(GAP.read_text(encoding="utf-8"))
        for q in gap:
            q["fixed_order"] = False  # written without letter references, so options can be shuffled
        sets["gap31"] = {"title": "Topic drills (31 original questions)", "questions": gap, "unofficial": set()}
    for sid, s in sets.items():
        s["by_id"] = {q["qid"]: q for q in s["questions"]}
        s["scenarios"] = list(dict.fromkeys(q["scenario"] for q in s["questions"]))
    for (sid, qid) in ACCEPT_ALSO:
        if sid not in sets:
            continue
        assert sets[sid]["by_id"][qid]["fixed_order"], "alternative answers rely on the original option order"
    return sets


SETS = load_sets()


def start_attempt(set_id, mode, scenario):
    s = SETS[set_id]
    pool = s["questions"] if mode == "full" else [q for q in s["questions"] if q["scenario"] == scenario]
    if not pool:
        raise ValueError("unknown scenario")
    n = lambda q: len(q["options"])
    attempt = {"id": uuid.uuid4().hex[:12], "set": set_id, "mode": mode, "scenario": scenario if mode != "full" else None,
               "started_at": datetime.now().isoformat(timespec="seconds"),
               "duration_sec": len(pool) * SECONDS_PER_QUESTION,
               "order": {q["qid"]: list(range(n(q))) if q["fixed_order"] else random.sample(range(n(q)), n(q))
                         for q in pool}}
    ATTEMPTS.mkdir(parents=True, exist_ok=True)
    (ATTEMPTS / f"{attempt['id']}.json").write_text(json.dumps(attempt), encoding="utf-8")
    public = [{"qid": q["qid"], "number": q["number"], "scenario": q["scenario"], "context": q.get("context"),
               "select": q["select"], "stem": q["stem"],
               "options": [{"id": i, "text": q["options"][i]} for i in attempt["order"][q["qid"]]]}
              for q in pool]
    return {"attempt_id": attempt["id"], "set": set_id, "set_title": s["title"],
            "duration_sec": attempt["duration_sec"], "questions": public}


def tally(rows):
    n, ok = len(rows), sum(r["ok"] for r in rows)
    return {"correct": ok, "total": n, "pct": round(100 * ok / n, 1) if n else 0.0}


def summarize(review, unofficial):
    """Score breakdowns, always derived from the review rows so old and new attempts agree."""
    out = {"overall": tally(review), "unanswered": sum(not r["answered"] for r in review)}
    official = [r for r in review if r["scenario"] not in unofficial]
    out["official_only"] = tally(official) if len(official) != len(review) else None
    out["per_scenario"] = {s: tally([r for r in review if r["scenario"] == s])
                           for s in dict.fromkeys(r["scenario"] for r in review)}
    domains = sorted({r["domain"] for r in review if r.get("domain")})
    out["per_domain"] = {f"D{d} {DOMAINS[d]}": tally([r for r in review if r.get("domain") == d])
                         for d in domains} or None
    return out


def submit_attempt(body):
    path = ATTEMPTS / f"{body['attempt_id']}.json"
    attempt = json.loads(path.read_text(encoding="utf-8"))
    set_id = attempt.get("set", "practice")
    s, order = SETS[set_id], attempt["order"]
    flagged = set(body.get("flagged", []))

    review = []
    for qid, display in order.items():
        q = s["by_id"][qid]
        raw = body.get("answers", {}).get(qid)
        pick = sorted({int(raw)} if isinstance(raw, int) else {int(x) for x in (raw or [])})
        alt = ACCEPT_ALSO.get((set_id, qid), {})
        note = alt.get(pick[0]) if len(pick) == 1 else None
        letters = lambda ids: ", ".join(sorted(LETTERS[display.index(i)] for i in ids)) or "—"
        review.append({"qid": qid, "number": q["number"], "scenario": q["scenario"], "domain": q.get("domain"),
                       "select": q["select"], "stem": q["stem"],
                       "options": [{"letter": LETTERS[pos], "text": q["options"][i]} for pos, i in enumerate(display)],
                       "your_letter": letters(pick), "correct_letter": letters(q["correct"]),
                       "ok": pick == sorted(q["correct"]) or note is not None, "answered": len(pick) == q["select"],
                       "accepted_note": note, "flagged": qid in flagged, "why": q["why"]})

    summary = {"set": set_id, "set_title": s["title"], "mode": attempt["mode"], "scenario": attempt["scenario"],
               "started_at": attempt["started_at"], "submitted_at": datetime.now().isoformat(timespec="seconds"),
               "elapsed_sec": int(body.get("elapsed_sec", 0)), "duration_sec": attempt["duration_sec"],
               "auto_submitted": bool(body.get("auto_submitted")), "pauses": int(body.get("pauses", 0)),
               **summarize(review, s["unofficial"])}
    result = {"summary": summary, "review": review}
    result["saved_to"] = save_result(result)
    path.unlink(missing_ok=True)
    return result


def save_result(result):
    s = result["summary"]
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    scope = "full" if s["mode"] == "full" else re.sub(r"[^a-z0-9]+", "-", s["scenario"].lower()).strip("-")
    tag = scope if s["set"] == "practice" else f"{s['set']}-{scope}"
    base = RESULTS / f"attempt-{stamp}-{tag}"
    base.with_suffix(".json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    o = s["overall"]
    md = [f"# Attempt {stamp}: {s['set_title']} ({scope})", "",
          f"- Score: **{o['correct']}/{o['total']} ({o['pct']}%)**"
          + (f" | official scenarios only: {s['official_only']['correct']}/{s['official_only']['total']}"
             f" ({s['official_only']['pct']}%)" if s["official_only"] else ""),
          f"- Time used: {s['elapsed_sec'] // 60}m {s['elapsed_sec'] % 60}s of {s['duration_sec'] // 60}m"
          + (" (auto-submitted at time-out)" if s["auto_submitted"] else "")
          + (f", paused {s['pauses']} time(s)" if s["pauses"] else ", no pauses (exam conditions)"),
          f"- Unanswered or incomplete: {s['unanswered']}", ""]
    for title, block in (("Scenario", s["per_scenario"]), ("Domain", s["per_domain"])):
        if block:
            md += [f"| {title} | Score |", "|---|---|"]
            md += [f"| {name} | {t['correct']}/{t['total']} ({t['pct']}%) |" for name, t in block.items()] + [""]
    md += ["| Q | Scenario | Yours | Correct | | Flagged |", "|---|---|---|---|---|---|"]
    md += [f"| {r['number']} | {r['scenario']} | {r['your_letter']} | {r['correct_letter']} | "
           f"{'✅' if r['ok'] else '❌'} | {'🚩' if r['flagged'] else ''} |" for r in result["review"]]
    md += ["", "## Missed questions", ""]
    for r in (r for r in result["review"] if not r["ok"]):
        md += [f"### Q{r['number']} ({r['scenario']})", "", r["stem"], ""]
        md += [f"- {opt['letter']}) {opt['text']}" for opt in r["options"]]
        md += ["", f"Yours: **{r['your_letter']}** | Correct: **{r['correct_letter']}**", "", f"Why: {r['why']}", ""]
    base.with_suffix(".md").write_text("\n".join(md), encoding="utf-8")
    return str(base.with_suffix(".md").relative_to(ROOT.parent))


def load_result(stem):
    """A saved attempt, upgraded to the current format (older files predate sets, domains and ACCEPT_ALSO)."""
    if not re.fullmatch(r"attempt-[A-Za-z0-9-]+", stem):
        raise ValueError("bad attempt id")
    path = RESULTS / f"{stem}.json"
    result = json.loads(path.read_text(encoding="utf-8"))
    s = result["summary"]
    set_id = s.setdefault("set", "practice")
    s.setdefault("set_title", SETS[set_id]["title"] if set_id in SETS else set_id)
    s.setdefault("pauses", 0)
    for r in result["review"]:
        alt = ACCEPT_ALSO.get((set_id, r["qid"]), {})
        if not r["ok"] and not r.get("accepted_note") and r["your_letter"] in {LETTERS[i] for i in alt}:
            r["ok"], r["accepted_note"] = True, alt[LETTERS.index(r["your_letter"])]
    unofficial = SETS[set_id]["unofficial"] if set_id in SETS else set()
    s.update(summarize(result["review"], unofficial))
    result["saved_to"] = str(path.with_suffix(".md").relative_to(ROOT.parent))
    return result


def history():
    out = []
    for path in sorted(RESULTS.glob("attempt-*.json")):
        try:
            s = load_result(path.stem)["summary"]
        except (ValueError, KeyError, json.JSONDecodeError):
            continue
        out.append({"id": path.stem, **{k: s.get(k) for k in ("set", "set_title", "mode", "scenario", "submitted_at",
                    "overall", "official_only", "elapsed_sec", "duration_sec", "pauses", "auto_submitted")}})
    return out


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        try:
            if url.path in ("/", "/index.html"):
                self._send(200, (ROOT / "index.html").read_bytes(), "text/html; charset=utf-8")
            elif url.path == "/api/sets":
                self._send(200, {"seconds_per_question": SECONDS_PER_QUESTION, "sets": [
                    {"id": sid, "title": s["title"], "total": len(s["questions"]),
                     "scenarios": [{"name": n, "count": sum(q["scenario"] == n for q in s["questions"]),
                                    "official": n not in s["unofficial"]} for n in s["scenarios"]]}
                    for sid, s in SETS.items()]})
            elif url.path == "/api/history":
                self._send(200, history())
            elif url.path == "/api/attempt":
                self._send(200, load_result(parse_qs(url.query).get("id", [""])[0]))
            else:
                self._send(404, {"error": "not found"})
        except FileNotFoundError:
            self._send(404, {"error": "attempt not found"})
        except ValueError as e:
            self._send(400, {"error": str(e)})

    def do_POST(self):
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            if self.path == "/api/start":
                self._send(200, start_attempt(body.get("set", "practice"), body.get("mode", "full"), body.get("scenario")))
            elif self.path == "/api/submit":
                self._send(200, submit_attempt(body))
            else:
                self._send(404, {"error": "not found"})
        except FileNotFoundError:
            self._send(410, {"error": "attempt not found (already submitted?)"})
        except (ValueError, KeyError) as e:
            self._send(400, {"error": str(e)})

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    for sid, s in SETS.items():
        print(f"{s['title']}: {len(s['questions'])} questions in {len(s['scenarios'])} scenarios")
    print(f"Exam simulator: http://localhost:{port}   (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
