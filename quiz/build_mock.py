"""One-off: convert the 60-question mock PDF into quiz/data/mock60.json.

Run:  python quiz/build_mock.py
Needs pypdf (already installed). The server itself only reads the JSON.
"""

import json
import re
from pathlib import Path

import sys
import pypdf

ROOT = Path(__file__).resolve().parent
PDF = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT.parent / "docs" / "1784098676248 (1) 1.pdf"
OUT = ROOT / "data" / "mock60.json"
SCENARIOS = ["Customer Support Resolution Agent", "Code Generation with Claude Code", "Multi-Agent Research System",
             "Developer Productivity with Claude", "Claude Code for Continuous Integration", "Structured Data Extraction"]
D = r"\S"  # the PDF's em dashes don't extract reliably, so match any single non-space character

text = "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(PDF).pages)
text = re.sub(r"\s+", " ", text)
text = re.sub(rf"CCAR-F Practice Questions {D} Matthew Purcell {D} linkedin\.com/in/purcellmatthew \d+ ?", "", text)
text = text.replace("�", "—")
body, key = text.split("Answer Key & Rationales", 1)

scenario_hdr = re.compile(r"Scenario (\d): (" + "|".join(map(re.escape, SCENARIOS)) + r") ")
q_hdr = re.compile(rf"Question (\d)\.(\d+) {D} Multiple (?:choice|response) {D} select (ONE|TWO) {D} Domain (\d) ")

# Scenario context paragraphs (shown above each question, as on the real exam).
contexts = {}
for m in scenario_hdr.finditer(body):
    end = body.find(f"Question {m.group(1)}.1 ", m.end())
    contexts[m.group(1)] = (m.group(2), body[m.end():end].strip())

questions = []
heads = list(q_hdr.finditer(body))
for i, m in enumerate(heads):
    end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
    seg = body[m.end():end]
    seg = scenario_hdr.split(seg)[0]  # drop a following scenario header + context
    n_opts = 5 if m.group(3) == "TWO" else 4
    cuts, pos = [], 0
    for letter in "ABCDE"[:n_opts]:
        pos = seg.find(f" {letter}. ", pos)
        assert pos >= 0, f"Q{m.group(1)}.{m.group(2)}: option {letter} not found"
        cuts.append(pos)
        pos += 3
    stem = seg[:cuts[0]].strip()
    opts = [seg[a + 4:b].strip() for a, b in zip(cuts, cuts[1:] + [len(seg)])]
    name, context = contexts[m.group(1)]
    questions.append({"qid": f"m{m.group(1)}.{m.group(2)}", "number": f"{m.group(1)}.{m.group(2)}",
                      "scenario": name, "context": context, "domain": int(m.group(4)),
                      "select": 2 if m.group(3) == "TWO" else 1, "stem": stem, "options": opts})

k_hdr = re.compile(rf"(\d)\.(\d+) {D} Correct: ([A-E](?:, [A-E])*) ")
k_heads = list(k_hdr.finditer(key))
answers = {}
for i, m in enumerate(k_heads):
    end = k_heads[i + 1].start() if i + 1 < len(k_heads) else len(key)
    why = scenario_hdr.split(key[m.end():end])[0].strip()
    answers[f"m{m.group(1)}.{m.group(2)}"] = (["ABCDE".index(x) for x in m.group(3).split(", ")], why)

for q in questions:
    q["correct"], q["why"] = answers[q["qid"]]
    assert len(q["correct"]) == q["select"], f"{q['qid']}: key/selection count mismatch"

assert len(questions) == 60, len(questions)
OUT.parent.mkdir(exist_ok=True)
OUT.write_text(json.dumps(questions, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"Wrote {len(questions)} questions to {OUT.relative_to(ROOT.parent)}")
