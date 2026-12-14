"""Course assistant: answer from the guide, calculate dates in code, or hand off to a human."""
import argparse
import json
import os
import re
import sys
from collections import Counter
from datetime import date, datetime
from pathlib import Path

from dotenv import load_dotenv

import calc
import llm
from guide import GUIDE

load_dotenv()

GAP_LOG = Path(__file__).with_name("unanswered.jsonl")
DECLINE = ("I can't answer that from the course guide, so I won't guess. Please ask in the course "
           "discussion forum or use the Help button on the course page.")
OUT_OF_SCOPE = re.compile(
    r"\b(price|pricing|cost|fees?|refunds?|discounts?|payment|credits?|accredited|accreditation|university|"
    r"scholarship|mentors?'?s? names?|names of the mentors|who (is|are) (my|the) mentors?)\b", re.I)
NUMBERS = "zero one two three four five six seven eight nine ten eleven twelve".split()
NUMBER_WORD = re.compile(r"\b(" + "|".join(NUMBERS) + r")\b", re.I)
STOP = set("the a an is are do i my me can to of for and in it what how when does will get on if".split())


def tokens(text):
    return {w[:-1] if len(w) > 3 and w.endswith("s") else w
            for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}


def digits(text):
    """Number words zero to twelve become digits, so "two" and "2" compare equal."""
    return NUMBER_WORD.sub(lambda m: str(NUMBERS.index(m.group().lower())), text)


def section(s):
    try:
        n = int(str(s).strip().lstrip("§"))
    except ValueError:
        return None
    return n if n in GUIDE else None


def result(status, text, sections, source):
    return {"status": status, "text": text, "sections": sections, "source": source}


def decline(question, reason, source):
    """Every decline is logged so the team can see what the guide is missing."""
    if GAP_LOG:
        with open(GAP_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": datetime.now().isoformat(timespec="seconds"),
                                "question": question, "reason": reason}) + "\n")
    return result("declined", DECLINE, [], source)


def retrieve(question):
    # shortcut: word overlap can over-answer; it is the no-key fallback, the model path is the real one
    q = tokens(question)
    n = max(GUIDE, key=lambda s: len(q & tokens(GUIDE[s])))
    if len(q & tokens(GUIDE[n])) < 2:
        return decline(question, "no_retrieval_match", "retrieval")
    return result("answered", f"Closest match in the guide: {GUIDE[n]} (§{n})", [n], "retrieval")


def from_model(question, out):
    """Validate the model's reply; anything doubtful becomes a decline."""
    if out.get("status") != "answered":
        return decline(question, "llm_not_covered", "llm")
    sections = sorted({n for n in map(section, out.get("sections") or []) if n})
    text = out.get("answer")
    if not sections or not isinstance(text, str) or not text.strip() or len(text) > 600:
        return decline(question, "failed_grounding", "llm")
    text = re.sub(r"\s*\(?§\s*\d+\)?", "", text).strip()
    # Grounding: every number in the answer must appear in the sections it cites.
    cited = set(re.findall(r"\d+", digits(" ".join(GUIDE[n] for n in sections))))
    if not set(re.findall(r"\d+", digits(text))) <= cited:
        return decline(question, "failed_grounding", "llm")
    return result("answered", f"{text} ({', '.join(f'§{n}' for n in sections)})", sections, "llm")


def answer(question, today=None):
    q = (question or "").strip()
    today = today or date.today()
    if not q:
        return result("clarify", "Please type a question.", [], "rule")
    if OUT_OF_SCOPE.search(q.replace("’", "'")):  # rules run before the calculator on purpose
        return decline(q, "out_of_scope", "rule")
    if found := calc.access(q, today):
        return found
    if os.getenv("LLM_API_KEY"):
        out = llm.ask(q)
        if out is not None:
            return from_model(q, out)
    return retrieve(q)  # no key, or the model failed


def print_gaps():
    rows = [json.loads(line) for line in GAP_LOG.open(encoding="utf-8")] if GAP_LOG.exists() else []
    for reason, n in Counter(r["reason"] for r in rows).most_common():
        print(f"{n:4}  {reason}")
    print(f"\n{len(rows)} declines. Distinct questions:")
    for q in dict.fromkeys(r["question"] for r in rows):
        print(f"  - {q}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # § breaks the default Windows console encoding
    p = argparse.ArgumentParser(description="Ask the Data Literacy for Managers course assistant.")
    p.add_argument("question", nargs="?", help="ask once; leave out for an interactive loop")
    p.add_argument("--today", type=date.fromisoformat, help="override today's date (YYYY-MM-DD)")
    p.add_argument("--gaps", action="store_true", help="summarise questions the assistant declined")
    args = p.parse_args()
    if args.gaps:
        return print_gaps()
    if args.question is not None:
        return print(answer(args.question, args.today)["text"])
    print("Ask about the course. A blank line quits.")
    while True:
        try:
            q = input("> ").strip()
        except EOFError:
            break
        if not q:
            break
        print(answer(q, args.today)["text"] + "\n")


if __name__ == "__main__":
    main()
