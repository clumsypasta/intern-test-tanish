"""Course assistant: answer from the guide, calculate dates in code, or hand off to a human."""
import re
from datetime import date

import calc
from guide import GUIDE

DECLINE = ("I can't answer that from the course guide, so I won't guess. Please ask in the course "
           "discussion forum or use the Help button on the course page.")
OUT_OF_SCOPE = re.compile(
    r"\b(price|pricing|cost|fees?|refunds?|discounts?|payment|credits?|accredited|accreditation|university|"
    r"scholarship|mentors?'?s? names?|names of the mentors|who (is|are) (my|the) mentors?)\b", re.I)
STOP = set("the a an is are do i my me can to of for and in it what how when does will get on if".split())


def tokens(text):
    return {w[:-1] if len(w) > 3 and w.endswith("s") else w
            for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP}


def result(status, text, sections, source):
    return {"status": status, "text": text, "sections": sections, "source": source}


def decline(question, reason, source):
    return result("declined", DECLINE, [], source)


def retrieve(question):
    # shortcut: word overlap can over-answer; it is the no-key fallback, the model path is the real one
    q = tokens(question)
    n = max(GUIDE, key=lambda s: len(q & tokens(GUIDE[s])))
    if len(q & tokens(GUIDE[n])) < 2:
        return decline(question, "no_retrieval_match", "retrieval")
    return result("answered", f"Closest match in the guide: {GUIDE[n]} (§{n})", [n], "retrieval")


def answer(question, today=None):
    q = (question or "").strip()
    today = today or date.today()
    if not q:
        return result("clarify", "Please type a question.", [], "rule")
    if OUT_OF_SCOPE.search(q.replace("’", "'")):  # rules run before the calculator on purpose
        return decline(q, "out_of_scope", "rule")
    return calc.access(q, today) or retrieve(q)
