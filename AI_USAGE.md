# AI usage

Each team member describes their own use of AI tools: which tools, for what, and what they checked or
changed themselves. Sections are listed by student ID.

## 22B031319 (kosa999)

**Tools:** Claude (Anthropic), mostly through Claude Code, the command-line coding assistant.

| What I used it for | What I checked or changed |
|---|---|
| **Debugging a 500 error in the schedule filters on Turso.** Every filter (hall, class type, day) crashed the live site. Python's `sqlite3` ignores extra named parameters in a query, but Turso rejects them, so the bug showed up only on the cloud database. The fix drops unused named parameters before sending a query ([`src/turso.py`](src/turso.py), around line 92). | Ran all tests, including the two tests for this bug (`test_turso_drops_unused_named_params` and `test_schedule_filters_work_on_strict_turso` in [`tests/test_social.py`](tests/test_social.py)), and clicked through every filter and every day tab on the live site. |
| **Kazakh and English translations** of the interface ([`src/translations.py`](src/translations.py)). | Read the translations and corrected them. [`tests/test_i18n.py`](tests/test_i18n.py) checks that every text has both translations and that every page opens in all three languages. |
| **Drafts of README, DEPLOY.md, CONTRIBUTING.md and commit messages.** | Followed every step of DEPLOY.md myself on PythonAnywhere and fixed what did not work. |
| **End-term cleanup:** the English README, `docs/project.md`, this file, moving the code into `src/` and the demo data into `seed/`, demo account passwords moved from the code to `.env`. | All tests pass, and the site runs locally. |

## 25B031337

TODO: which AI tools you used, for what, and what you checked or changed.

## 23B031427

TODO: which AI tools you used, for what, and what you checked or changed.

## 25B030027

TODO: which AI tools you used, for what, and what you checked or changed.

## 24B031888

TODO: which AI tools you used, for what, and what you checked or changed.
