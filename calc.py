"""Access-deadline maths, done in code so the model never touches a date (Guide §5)."""
import re
from datetime import date, timedelta

MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
MON = r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?"
ORD = r"(?:st|nd|rd|th)?"
DATE = re.compile(
    r"\b(\d{4})-(\d{1,2})-(\d{1,2})\b"                       # 2026-10-01
    r"|\b(\d{1,2})/(\d{1,2})/(\d{4})\b"                       # 01/10/2026, day first
    rf"|\b(\d{{1,2}}){ORD}\s+{MON}(?:,?\s+(\d{{4}}))?\b"      # 1 Oct 2026, 1st October 2026, 3 Oct
    rf"|\b{MON}\s+(\d{{1,2}}){ORD}(?:,?\s+(\d{{4}}))?\b",     # Oct 1, 2026
    re.I,
)
ENROL = re.compile(r"\b(enrol|enrolled|enrolment|enroll|signed up|joined|started|registered)\b", re.I)
ACCESS = re.compile(r"\b(access|extend|extension|expire|expires|end|ends|left|still|valid|until|deadline)\b", re.I)


def _make(y, m, d, today):
    try:
        if y:
            return date(int(y), int(m), int(d))
        found = date(today.year, int(m), int(d))
        return found if found <= today else date(today.year - 1, int(m), int(d))
    except ValueError:  # 31 Feb and friends are ignored
        return None


def find_dates(text, today):
    found = []
    for g in DATE.finditer(text):
        g = g.groups()
        if g[0]:
            ymd = g[0], g[1], g[2]
        elif g[3]:
            ymd = g[5], g[4], g[3]
        elif g[6]:
            ymd = g[8], MONTHS.index(g[7].lower()[:3]) + 1, g[6]
        else:
            ymd = g[11], MONTHS.index(g[9].lower()[:3]) + 1, g[10]
        d = _make(*ymd, today)
        if d and d not in found:
            found.append(d)
    return found


def show(d):
    return f"{d.day} {d:%b %Y}"


def access(question, today):
    """Return an answer dict for enrolment-date questions, or None to let the pipeline continue."""
    if not (ENROL.search(question) and ACCESS.search(question)):
        return None
    dates = find_dates(question, today)
    if not dates:
        return None
    if len(dates) > 1:
        return _result("clarify", "Please give just your enrolment date.", [])
    enrol = dates[0]
    if enrol > today:
        return _result("clarify", "That enrolment date is in the future, please check it.", [])
    end = enrol + timedelta(days=84)  # 12 weeks; end is the last day of access
    extended = end + timedelta(days=28)
    timeline = {"enrolled": str(enrol), "today": str(today), "end": str(end), "extended": str(extended)}
    if today > end:
        return _result("answered", f"Your 12 weeks of access ended on {show(end)} (§5). "
                                   "Extensions cannot be granted after access has ended (§5).", [5], timeline)
    text = (f"Your 12 weeks of access run until {show(end)} (§5). You can request one 4-week extension "
            f"through the Help button before then, which would take access to {show(extended)} (§5).")
    days_left = (end - today).days
    if days_left <= 14:
        text += f" Only {days_left} day(s) left, so request any extension now."
    return _result("answered", text, [5], timeline)


def _result(status, text, sections, timeline=None):
    # timeline carries the computed dates for the web UI; the CLI and evaluation ignore it
    return {"status": status, "text": text, "sections": sections, "source": "calc", "timeline": timeline}


if __name__ == "__main__":  # self-check: python calc.py
    t = date(2026, 12, 11)
    for s in ["2026-10-01", "1 Oct 2026", "1st October 2026", "Oct 1, 2026", "01/10/2026", "1 oct"]:
        assert find_dates(f"I enrolled on {s}", t) == [date(2026, 10, 1)], s
    assert find_dates("joined 20 Dec", t) == [date(2025, 12, 20)]   # no year, would be future -> last year
    assert find_dates("31/02/2026 or 2026-13-01", t) == []           # invalid dates ignored
    assert access("I enrolled on 2026-10-01. When does my access end?", t)["text"].endswith("13 day(s) left, so request any extension now.")
    assert "ended on 24 Oct 2026" in access("I enrolled on 1 August 2026, can I still get an extension?", t)["text"]
    assert access("I enrolled 1 Oct 2026 or 2 Oct 2026, when does access end?", t)["status"] == "clarify"
    assert access("I enrolled on 2027-01-05, when does access end?", t)["status"] == "clarify"
    assert access("Is 2026-10-01 a holiday?", t) is None
    print("calc ok")
