# Execution Plan - Module 5

## Files to Change

### `links.py` (modify)
Implement the four empty functions:
1. `sign(payload, key)` - HMAC-SHA256 signature generation
2. `make_token(claim_id, decision, expires_at, key)` - Token assembly
3. `check_token(token, key, now)` - Token validation with 5-step process
4. `record_decision(conn, claim_id, new_status)` - Guarded UPDATE with row count check

**Order of implementation:**
1. `sign()` first - it's the foundation for `make_token()` and `check_token()`
2. `make_token()` second - straightforward assembly using `sign()`
3. `check_token()` third - most complex, needs careful validation order
4. `record_decision()` last - simple SQL but critical for concurrency safety

## Tests to Run

### Unit Tests
- `uv run pytest tests/test_module5.py` - Locked tests for the four functions
- `uv run pytest` - Full test suite including earlier modules

### Integration Tests
- `uv run approvals.py list` - Shows waiting claims with Approve/Reject links
- `uv run approvals.py decide "<approve_link>"` - First click records decision
- `uv run approvals.py decide "<approve_link>"` - Second click changes nothing

### Code Quality
- `uv run check.py` - Style and format checks

### Secret Protection
- `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` - No API keys in staged files
- `git check-ignore data/approval.key` - Key file is gitignored

## What We Will NOT Do

1. **Not modifying locked tests:** `tests/test_module5.py` is locked and cannot be changed.

2. **Not changing given files:** `approvals.py`, `approval_pages.py`, `claims_store.py` already work and must not be modified.

3. **Not adding extra validation beyond the contract:** The docstrings define what to validate. We won't add restrictions like maximum expiry timestamp length unless the contract requires it.

4. **Not implementing separate token parsing utility:** Parse inline in `check_token()` since it's the only function that needs it.

5. **Not adding logging or key exposure:** Functions receive the key as a parameter but never print, log, or store it.

6. **Not reading claim status before UPDATE:** The guarded UPDATE WHERE clause does the check atomically to prevent race conditions.

7. **Not committing in record_decision():** Transaction management belongs to the caller (`approvals.py`).

8. **Not creating extra test files:** The locked tests are sufficient. If we wanted additional tests, we'd create a new file like `test_module5_extra.py`, but we won't need to for this module.

## Estimated Scope

**One unit of work:** Four related functions in one file (`links.py`), implementing cryptographic signature generation, token assembly/validation, and database concurrency control. All functions are small (5-20 lines each) and have clear contracts defined by their docstrings and locked tests.
