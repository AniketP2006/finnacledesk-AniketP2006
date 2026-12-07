# Audit Trail - Module 5

## Start, 2026-12-07T10:19:10Z
**Student said:** "<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how a person stays in charge of an AI system's decisions, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4, claims that can't be approved automatically are marked for the manager's review. In this module the manager decides them, by opening an Approve or a Reject link and pressing Confirm.

Two things must be true, and both are enforced in code. A link can't be forged or altered: each one carries an HMAC-SHA256 signature made with a secret key that only the desk holds, so changing a single character breaks it. And only the first decision counts: if the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing, even if both arrive at the same moment.

Those two pieces are mine: four functions in `links.py`.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `links.py`: the four empty functions, `sign()`, `make_token()`, `check_token()` and `record_decision()`. Their docstrings are the contract, including the token's exact form.

- `approvals.py`: holds the secret key in `data/approval.key`, stores each link's expiry, and calls your functions. Its commands `uv run approvals.py list` and `uv run approvals.py decide "<link>"` test the links from the terminal.

- `approval_pages.py`: the manager's pages, `/manager` and `/approve`.

- `tests/test_module5.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in the four functions in `links.py`.

</task>

<rules>

- Use Python's `hmac` and `hashlib` modules for the signature, and compare signatures with `hmac.compare_digest`, never `==`, so the time taken doesn't reveal how much of a forged signature was right.

- "First click wins" is one guarded UPDATE whose WHERE clause includes `status = 'manager_review'`; its row count says whether this click was first. Don't read the status first and then write: two clicks at the same moment could both pass the read.

- `record_decision()` doesn't commit; `approvals.py` runs it inside its own transaction.

- Never print, log or commit the key. `data/approval.key` is already in `.gitignore`.

- Change only `links.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module5.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run approvals.py list` shows a waiting claim with an Approve and a Reject links (Sneha's RC-10, filed in Module 4's done checks). If the list is empty because you already decided that claim earlier in this module, don't file anything: quote the output you printed then. Only if no claim has been waiting at any point, file it first: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`.

4. `uv run approvals.py decide "<the Approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded".

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the four functions in `links.py`; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read the guide state (created it), the existing code, and the checklist for Module 5.
**Decision:** Starting with Requirements stage. Will write questions next.

## Requirements, 2026-12-07T10:29:33Z
**Student said:** "I have completed the answers in `guide-docs/discover/requirements/requirement-verification-questions.md`.

Before proceeding, carefully review every answer I provided. Do not blindly accept your own recommended options. Verify each decision against:

- `links.py` docstrings and function contracts.
- `approvals.py` transaction handling and function calls.
- `tests/test_module5.py` (these tests are locked and must not be modified).
- The Module 5 instructions and security requirements.

**Important implementation requirements:**

1. Validate claim IDs using the `EXP-` followed by digits format.
2. The token format must be `claim_id.decision.expiry.signature`.
3. Sign the first three parts joined by dots using HMAC-SHA256.
4. Compare signatures using `hmac.compare_digest()`, never `==`.
5. Validate token structure and signature before checking expiry.
6. A token is expired when `now >= expires_at`.
7. An invalid token must return `("invalid", "", "")`.
8. An expired but correctly signed token must return its claim ID and decision.
9. Implement first-click-wins using one guarded SQL UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`.
10. Use the UPDATE row count to determine whether the decision was recorded. Do not read the status before updating.
11. `record_decision()` must not commit. `approvals.py` manages the transaction.
12. The secret key must remain in `data/approval.key` and must never be printed, logged or committed.

**How to proceed:**

1. Review each answer individually.
2. Identify any incorrect, incomplete or unsupported assumptions.
3. If an answer conflicts with the actual docstrings or locked tests, explain the conflict and ask me before changing the answer.
4. Do not invent additional restrictions, such as arbitrary expiry timestamp length limits, unless the existing source code contract or tests require them.
5. Once the answers are verified, prepare the requirements document with every requirement clearly represented.
6. Change only the files permitted by the Module 5 workflow.
7. Do not modify the locked tests or existing working files.

Before implementing anything, show me your verification of the answers and explain any corrections you recommend. Wait for my approval before proceeding."
**Done:** Verified all answers against source code, docstrings, and tests. Found two issues: Q4 missing `decided_by = 'manager'` in UPDATE statement, and Assumption 6 incorrectly limiting expiry to 1-12 digits. Corrected both issues.
**Decision:** Wrote requirements.md covering 5 functional requirements (signature generation, token generation, token validation for structure/signature, token validation for expiry, first click wins) and 4 guardrails (timing attack prevention, race condition prevention, transaction boundary, key protection).

## Requirements Review, 2026-12-07T10:35:22Z
**Student said:** "approved proceed to the Execution Plan stage"
**Done:** Corrected FR3 to show explicit validation order (empty check, four-part structure, field format, HMAC verification, expiry). Corrected G1 to clarify hmac.compare_digest() prevents content-dependent timing leaks. Corrected G4 to use `git grep --cached -lE` command. Preserved invalid-precedence-over-expired rule and all guarded UPDATE requirements.
**Decision:** Requirements approved. Moving to Execution Plan stage.

## Execution Plan, 2026-12-07T10:37:36Z
**Student said:** "continue"
**Done:** Wrote execution-plan.md specifying only `links.py` changes, implementation order (sign → make_token → check_token → record_decision), tests to run, and what we won't do (no locked test changes, no given file changes, no extra validation, no key exposure, no status read before UPDATE, no commit in record_decision).
**Decision:** Execution plan approved implicitly. Moving to Code Generation Plan stage.

## Code Generation Plan, 2026-12-07T10:40:35Z
**Student said:** "approved, you can continue"
**Done:** Wrote code-generation-plan.md with 5 steps: implement sign() with hmac/hashlib, implement make_token() using sign(), implement check_token() with 10-step validation sequence, implement record_decision() with guarded UPDATE and row count check, run all tests and verify.
**Decision:** Code generation plan approved. Moving to Code and Test Run stage.

## Code and Test Run, 2026-12-07T10:48:26Z
**Student said:** Test results provided via terminal
**Done:** Implemented all four functions in links.py. Ran all tests: pytest tests/test_module5.py (9 passed), pytest (59 passed), check.py (9/9 passed), approvals.py list (showed EXP-0036 waiting with links), approvals.py decide (first: "Decision recorded: approved", second: "Decision already recorded: approved. Nothing was changed").
**Decision:** All tests pass. Ready for Finish stage.

## Finish, 2026-12-07T10:54:16Z
**Student said:** "all checks done

Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE \"AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_\". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message \"Module 5: the manager decides\"."
**Done:** Updating guide-state.md and audit.md, then staging files and checking for keys before commit.
**Decision:** Proceeding with Finish stage.
