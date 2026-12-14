"""Run tests.json through answer(), print PASS/FAIL per test and the score, and save it to eval_results.md."""
import json
import os
import sys
from datetime import date

import assistant
from assistant import answer, digits

assistant.GAP_LOG = None  # test questions are not real learner gaps


def passes(test, got):
    if got["status"] != test["expect"]:
        return False
    if test["expect"] != "answered":
        return True
    text = digits(got["text"]).lower()
    return (set(test["sections"]) <= set(got["sections"])
            and all(digits(m).lower() in text for m in test["must_include"]))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    tests = json.load(open("tests.json", encoding="utf-8"))
    mode = f"model ({os.getenv('LLM_MODEL')})" if os.getenv("LLM_API_KEY") else "retrieval only (no LLM_API_KEY)"
    lines, score, fell_back = [], 0, 0
    for i, t in enumerate(tests, 1):
        got = answer(t["q"], date.fromisoformat(t["today"]) if t.get("today") else None)
        ok = passes(t, got)
        score += ok
        fell_back += bool(os.getenv("LLM_API_KEY")) and got["source"] == "retrieval"
        lines.append(f"{'PASS' if ok else 'FAIL'} {i:2} [{got['status']}/{got['source']}] {t['q']}")
        if not ok:
            lines.append(f"        expected {t['expect']} {t['sections']} {t['must_include']}, got: {got['text']}")
    lines.append(f"\nScore: {score}/{len(tests)}  mode: {mode}  run: {date.today()}")
    if fell_back:
        lines.append(f"Warning: {fell_back} test(s) fell back to retrieval because the model call failed "
                     "(reasons above on stderr), so this is not a pure model score. Rerun later.")
    print("\n".join(lines))
    with open("eval_results.md", "w", encoding="utf-8") as f:
        f.write("# Evaluation results\n\n```\n" + "\n".join(lines) + "\n```\n")


if __name__ == "__main__":
    main()
