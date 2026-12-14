# How I used AI

The notes under each heading come from the session record. Lines marked `<FILL IN: ...>` are mine to write, in my own words.

## Tools and what I used them for

- Claude Code (model: Claude Opus 5.5) wrote the code, tests, web page and drafts of these documents, working from a build spec I gave it.
- Skills loaded in Claude Code: `ponytail` (smallest working code), `humanizer` and `no-ai-slop` (plain writing), `creative-motion` and `no-ai-design-slop` (the web page).
- Playwright, driven by Claude Code, rendered the web page at desktop and phone widths so the layout could be checked from screenshots.
- `<FILL IN: anything else you used, e.g. ChatGPT to draft the build spec, and for what>`

## The prompts that mattered most

1. The build spec (`Build Spec: AI Course Assistant`): the pipeline order, exact output strings, the grounding check and the 19 tests. Most of the design decisions are in it.
2. `<FILL IN: your first prompt to Claude Code, in your words, e.g. "follow the spec, add a UI, use these skills">`
3. `<FILL IN: a later prompt that changed the result, if any>`

## What the AI got wrong, and how it was noticed

Caught during the session:

- Retrieval tie-breaking: the first version used `max()` over `(score, section)` tuples, which picks the higher section number on a tie. Spotted on rereading the code before commit, then changed to a key function so the first section wins.
- `§` printed as `�` in the Windows console. Seen in the smoke-test output; fixed by switching the CLI's output to UTF-8.
- The web page's guide column ran off the bottom of a 900px screen, so §6 could not be seen when it was cited. Seen in a screenshot; the column now scrolls on its own.

`<FILL IN: something you disagreed with or caught yourself, and how you noticed it>`

## What I wrote or changed by hand

`<FILL IN: be specific; you must be able to explain every file in the interview>`
