# Review: enrolment lookup and notify

Thanks for this. The two lookups only return active enrolments and the result is a list of small dicts, which is the shape the caller wants. A few things should change before it merges, most important first.

1. Line 3: the API key is in the code. It looks like a live key, so please treat it as leaked: rotate it, then read it from an environment variable (`os.environ["MAIL_API_KEY"]`) and keep the value in `.env`.

2. Lines 8 and 19: SQL injection. The learner and course IDs are glued into the SQL string, so an ID like `' OR '1'='1` returns every row. Use parameters: `cur.execute("... WHERE learner_id = ?", (learner_id,))`.

3. Lines 32-33: `except: pass` hides every failure. If the mail API is down, nobody will know an email was never sent. Catch `requests.RequestException`, log it, and return something the caller can check, such as `True`/`False`.

4. Line 29: no timeout and no response check. Without a timeout one slow request can hang the worker. A 401 or 500 currently counts as success. Add `timeout=10` and call `raise_for_status()`.

5. Lines 6 and 17: connections are opened twice and never closed. Use one shared helper that closes it: `with closing(sqlite3.connect(DB)) as conn:` (from `contextlib`). A bare `with sqlite3.connect(...)` only commits or rolls back; it leaves the connection open.

6. Lines 8, 12-13, 19, 23-24: `SELECT *` with `r[1]`, `r[2]`, `r[3]`. Adding a column to the table will silently shift these indexes. Select the named columns, or set `conn.row_factory = sqlite3.Row` and use `r["status"]`.

7. Lines 5 and 16: `get`, `get2` and `d` don't say what they do. Something like `active_courses(learner_id)` and `active_learners(course_id)`, taking plain arguments instead of a dict, would read better at the call site.

8. Lines 12 and 23: filter in SQL. Put `AND status = 'active'` in the query so the database does the filtering. The two functions then differ only in the column they filter on, so they can share one query helper.

9. Whole file: no tests, type hints or docstrings. One test per lookup against an in-memory database (`sqlite3.connect(":memory:")`), plus one for `notify` with the HTTP call mocked, would cover the risky parts.

Happy to pair on any of these.
