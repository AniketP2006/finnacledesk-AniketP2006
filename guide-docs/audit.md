# Module 6 Audit Trail

## Start, 2026-12-07T12:42:09Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the existing code, found the recordings for RC-01.png and RC-10.png exist, understood the task.
**Decision:** Starting Module 6 from the Requirements stage.

## Requirements, 2026-12-07T12:46:52Z
**Student said:** "i have answered the questions you can proceed"
**Done:** Wrote requirement verification questions, received all answers as A (use exact structure, "yes" confirmation, standard expect blocks, add at end, test module6 first).
**Decision:** Proceeding to write requirements.md.

## Requirements approval, 2026-12-07T13:03:15Z
**Student said:** "approved"
**Done:** Wrote requirements.md with 4 functional requirements and 4 guardrails, all checked against module-6 checklist.
**Decision:** Requirements approved. Moving to Execution plan stage.

## Execution plan approval, 2026-12-07T13:05:28Z
**Student said:** "proceed"
**Done:** Wrote execution-plan.md showing one file (scenarios.yaml), two steps (add both cases), three tests to run, and what we won't do.
**Decision:** Execution plan approved. Moving to Code generation plan stage.

## Code generation plan approval, 2026-12-07T13:06:34Z
**Student said:** "proceed\n\ndont run the tests yet"
**Done:** Wrote code-generation-plan.md with 7 steps including reading the file, adding both cases, and running three test commands.
**Decision:** Code generation plan approved. Moving to Code and test run stage. Will write code first, wait for instruction to run tests.

## Code and test run, 2026-12-07T13:37:41Z
**Student said:** (provided test results showing 3 passed for module 6, 14 of 14 passed for evals with hallucination/cost/latency metrics, 62 passed for all tests)
**Done:** Added both cases to scenarios.yaml, all tests passed. Wrote test-report.md quoting the actual output.
**Decision:** Code and test run complete. All success criteria met. Ready for Finish stage.

## Finish, 2026-12-07T13:38:44Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 6: evals in CI\"."
**Done:** Updated guide-state.md to Finish stage. Now staging files and running key check.
**Decision:** Proceeding with git operations.
