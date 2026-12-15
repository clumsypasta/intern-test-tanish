# Course assistant

Answers learner questions about the fictional course *Data Literacy for Managers*, using only its six-section guide (`guide.py`). Every reply ends in one of three ways:

- **Answer**, with the section it came from, e.g. `(§3)`.
- **Calculate**: access and extension dates for a given enrolment date, worked out in code (`calc.py`). The model never does date maths.
- **Hand off**: if the guide doesn't say, it declines and points to the forum or the Help button. Each decline is logged to `unanswered.jsonl`.

## Setup

Python 3.10 or newer.

```
git clone <repo-url> && cd intern-test-<first-name>
python -m venv .venv && .venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env                                   # macOS/Linux: cp
```

Then fill the three variables in `.env`. Any OpenAI-compatible provider works; `.env.example` lists base URLs for Groq, Gemini and Ollama.

| Variable | Example |
|---|---|
| `LLM_API_KEY` | your key (`ollama` for Ollama) |
| `LLM_BASE_URL` | `https://api.groq.com/openai/v1` |
| `LLM_MODEL` | `openai/gpt-oss-120b` |

Leave `LLM_API_KEY` empty and the assistant runs on keyword retrieval with no model at all.

## Run

```
python assistant.py "When will I get my certificate?"     # one question
python assistant.py                                        # ask in a loop, blank line quits
python assistant.py --today 2026-12-11 "I enrolled on 1 Oct 2026, when does my access end?"
python assistant.py --gaps                                 # what learners asked that the guide didn't cover
python evaluate.py                                         # 19 tests, writes eval_results.md
python web.py                                              # web page on http://127.0.0.1:8000
```

`python calc.py` runs a self-check of the date parser.

The web page is an addition beyond the CLI. It runs on the standard library (no new dependencies) and calls the same `answer()` function. Clicking a citation highlights the passage it came from in the guide, and date answers draw the access timeline.

## How a model plugs in

`llm.py` sends the question and a fixed system prompt holding the whole guide to `{LLM_BASE_URL}/chat/completions`, temperature 0, and asks for JSON: status, answer, sections. `assistant.py` then checks that reply. It declines if the model says "not covered", cites no valid section, or gives an answer containing a number that the cited sections don't contain. It also adds the citation itself. On any network error or unparseable reply, it falls back to retrieval and prints the reason to stderr.

Rate limits: model calls go out one at a time. On a 429 or 503 the assistant waits as long as the provider's `Retry-After` header asks (2s, then 4s, if there is none) and tries up to 3 times. If the provider asks for more than 20 seconds, that usually means a daily cap, so it falls back at once instead of hanging. In model mode `evaluate.py` reports how many tests fell back, so a mixed score is never reported as a model score. Groq's free tier (8,000 tokens a minute) allows about ten answers a minute, because every call sends the whole guide.

## Evaluation

Model used: Groq free tier, `openai/gpt-oss-120b`, temperature 0.

**Score: 18/19 with the model** (`eval_results.md`, run on 15 Dec 2026). Twelve tests reached the model, two went to the date calculator and five to the out-of-scope rules. None fell back to retrieval.

Test 2, "How many attempts do I get per quiz, and which score counts?", fails by declining. The model's answer was right: "You get two attempts per quiz, and the higher (better) score is the one that counts." The grounding check turns number words into digits, so the pronoun in "the one that counts" became 1. §3 contains no 1, so the check declined. This is the over-decline the spec accepts ("rare false declines are acceptable; wrong answers are not"). The test is unchanged.

Without a key, retrieval mode also scores 18/19 but fails test 6 instead. After stopwords are dropped, "When will I get my certificate?" shares only "certificate" with §4, and retrieval needs two shared words. Its pass on test 17 (fail a quiz twice) is luck: "quiz" is the only match, and retrieval cannot tell "the guide doesn't say" from "the guide says".

## Assumptions

- Access ends on the last day of 12 weeks: enrolment + 84 days. An extension adds 28 days. Access is active while today ≤ end date.
- Slashed dates are day first (01/10/2026 is 1 October). A date without a year takes this year, or last year if that would be in the future.
- "Working days" ignores public holidays.
- The decline text's suggestion to use the forum or the Help button is our advice. It isn't presented as a guide fact.

## Known limits

- Retrieval mode is best effort. It returns a whole section and can over-answer when a question shares words with the guide but isn't covered by it.
- The grounding check can over-decline. Any number word in an answer must appear in the cited section, so "one" used as a pronoun counts as the number 1 (test 2 above).
- Out-of-scope rules are a word list. "How much is the course?" has no listed word, so it reaches the model.
- The gap log is a local file with no rotation.

## Next

Stop the grounding check from reading "one" as a number when it is a pronoun ("the one that counts"), then rerun the evaluation. Then test with real, anonymised learner questions, because how learners actually phrase things is the biggest unknown. After that, add a "was this right?" button and a weekly report from the gap log.
