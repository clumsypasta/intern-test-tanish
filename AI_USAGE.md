# How I used AI

## Tools and what I used them for

- Claude, in a separate chat, to work out the approach and turn the assignment and my own plan for it into the build spec.
- Claude Code (model: Claude Opus 5.5) wrote the code, tests, web page and drafts of these documents, working from that spec.
- Skills loaded in Claude Code: `ponytail` (smallest working code), `humanizer` and `no-ai-slop` (plain writing), `creative-motion` and `no-ai-design-slop` (the web page). I set up ponytail first: less code costs fewer tokens, and it usually does the same job better than a lot of code. `creative-motion` is a skill I built with Claude from my own prompt research and references, so the UI comes out specific instead of looking like a generic generated template.
- Playwright, used by Claude Code, rendered the web page at desktop and phone widths so the layout could be checked from screenshots.
- My own coding harness, which I built for a larger client project. I didn't run it on this take-home, but it's how I want a coding agent to work:
  - Nothing counts as done until the agent restates the ask as a checklist, checks each item against fresh output after its last edit, runs the gate scripts, reviews its own work looking for what's missing, and states what risk is left.
  - Red-green tests: every user-visible fix comes with a test that fails on the old code and passes on the new code, so a fix that doesn't really work can't pass.
  - Scripted gates run from hooks: a fast check at the end of every agent turn, the full check before every commit, and a context pack loaded at session start and after the context is compacted.
  - The agent stops and asks me before anything client-facing or any change to the core logic, and a subagent's report counts as a claim until it's checked again.

## The prompts that mattered most

1. The ideation prompt, in a Claude chat before any code: come up with 15 ideas, cut the most obvious ones against criteria like technical feasibility, return on investment and how much they would help a learner, narrow it to three, then run a verdict on those three to pick the best approach.
2. The build spec (`Build Spec: AI Course Assistant`) that came out of that chat: the pipeline order, exact output strings, the grounding check and the 19 tests. Most of the design decisions are in it.
3. My first prompt to Claude Code: set up ponytail globally from its GitHub repo, follow the build spec in the folder, add a web UI on top of the CLI, and use humanizer and no-ai-slop for the writing and creative-motion for the UI, so nothing reads or looks like generic AI output.

## What the AI got wrong, and how it was noticed

Caught during the session:

- Retrieval tie-breaking: the first version used `max()` over `(score, section)` tuples, which picks the higher section number on a tie. Spotted on rereading the code before commit, then changed to a key function so the first section wins.
- `§` printed as ` ` in the Windows console. Seen in the smoke-test output; fixed by switching the CLI's output to UTF-8.
- The web page's guide column ran off the bottom of a 900px screen, so §6 could not be seen when it was cited. Seen in a screenshot; the column now scrolls on its own.

Caught by me:

- I rejected the generic result at the ideation stage. None of the final three satisfied me as they stood. The pick was close to the example in Kintric's brief, noticing when a learner is near their access deadline, so I changed it: the code works out the dates instead of the model, and the answer turns into an action, giving the extension date and, in the last 14 days, saying how many days are left and to request the extension now.

## What I wrote or changed by hand

I didn't write the code by hand. Claude Code wrote it from my spec, and I added my own Groq key to `.env`. What I did by hand was go through every file. This is how I understand them:

- `guide.py` has the whole corpus the assistant uses to answer: the six sections of the course guide. Nothing outside it counts.
- `calc.py` has all the time and date calculations. There's regex to extract the enrolment date from the question, and it checks for words about enrolling and about access. From that date it works out when access ends, how far an extension would take it, and how many days are left from today. If the question has two dates, or a date in the future, it asks the learner to clarify instead of guessing.
- `llm.py` has the system prompt and calls the LLM through the API. The prompt holds the rules the model has to follow: use only the guide, never calculate dates or numbers, and say "not covered" when the guide doesn't answer the question.
- `assistant.py` orchestrates all the scripts. When a user asks a question, it runs the whole flow from the question to the response, step by step: it calls the right script in a fixed order and stops at the first one that gives a result, and that's how the response gets crafted. It also runs the guardrail checks on the model's reply, for example that every number in the answer appears in the cited section, and it logs every decline with the reason, so it's easy to debug and to see what the guide is missing.
- `evaluate.py` runs the test questions in `tests.json` through the assistant and checks each response against what we expected: the status, the cited sections, and the words the answer must include. It prints pass or fail for every test along with where the answer came from (rule, calculator, model or retrieval), so when a test fails it's easier to see why.
