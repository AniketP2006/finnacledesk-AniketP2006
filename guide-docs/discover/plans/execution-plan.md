# Execution Plan - Module 4

## Files to Change

### 1. `claim_rules.py`
**What:** Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three business rules.

**Why:** This is the only file that needs to change. The function signature and docstring are already defined; we're filling in the body.

**Changes:**
- Parse `expense_date` from string to `datetime.date` object
- Build a set of normalized (vendor, date) pairs from `earlier_claims` for efficient duplicate lookup
- Check FIN-001: compare claim amount against the meal limit for the employee's grade
- Check FIN-003: calculate claim age and compare against max_age_days
- Check FIN-008: look up (normalized vendor, date) in the earlier claims set
- Build the checks list with all three checks in order
- Determine decision and decided_by based on which rules passed
- Return the result dictionary

## Tests to Run

### Unit tests
- `uv run pytest tests/test_module4.py` - the locked tests for this module
- `uv run pytest` - all tests including earlier modules

### Integration test
- `uv run ask.py --receipt receipts/RC-14.png --as E012` - read a receipt
- `uv run ask.py "Yes, file it" --as E012` - file it and verify it's approved (AUTO-001)

### Code quality
- `uv run check.py` - formatting, linting, type hints

## What We Will Not Do

- **Not changing** `claim_decision.py`, `tests/test_module4.py`, or any other given files
- **Not adding** configuration files or changing the rule card
- **Not implementing** logging, monitoring, or other infrastructure concerns
- **Not adding** validation of input data (the caller handles that)
- **Not adding** extra features like claim history reports or analytics

## Implementation Notes

This is a small, focused module: one function in one file, about 50-60 lines of code. The challenge is getting the logic exactly right - the boundary conditions (30 vs 31 days, at the limit vs over), the priority order (duplicate beats late), and the conservative approval rule (unclear cases go to review).

The pure function design makes this easier: we can test every edge case without setting up databases or mocking the clock.
