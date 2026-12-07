# Code Generation Plan - Module 5

## Step 1: Implement sign()
- [x] Import `hmac` and `hashlib` modules at the top of `links.py`
- [x] Encode the payload string as UTF-8 bytes
- [x] Use `hmac.new()` with the key, the encoded payload, and `hashlib.sha256` as the digest algorithm
- [x] Call `.hexdigest()` to get the lowercase hexadecimal string (64 characters)
- [x] Return the signature

**Why this order:** `sign()` is the foundation - both `make_token()` and `check_token()` depend on it.

## Step 2: Implement make_token()
- [x] Join the first three parts (claim_id, decision, expires_at converted to string) with dots
- [x] Call `sign()` with the joined payload and the key
- [x] Return the payload with the signature appended after a fourth dot

**Why this order:** Now that `sign()` works, `make_token()` is straightforward assembly.

## Step 3: Implement check_token()
- [x] Strip whitespace and check for empty string - return ("invalid", "", "") immediately
- [x] Split on "." and verify exactly 4 parts - return ("invalid", "", "") if not
- [x] Validate claim_id: use regex `^EXP-\d+$` - return ("invalid", "", "") if no match
- [x] Validate decision: check it equals "approve" or "reject" - return ("invalid", "", "") if not
- [x] Validate expiry: check all characters are digits using `.isdigit()` - return ("invalid", "", "") if not
- [x] Validate signature: check length is 64 and all characters are in "0123456789abcdef" - return ("invalid", "", "") if not
- [x] Recompute the expected signature by calling `sign()` on the first three parts joined by dots
- [x] Compare signatures using `hmac.compare_digest()` - return ("invalid", "", "") if they don't match
- [x] Check expiry: convert expiry string to int, compare with now using `>=` - return ("expired", claim_id, decision) if expired
- [x] Return ("ok", claim_id, decision)

**Why this order:** This is the most complex function and needs all validation steps in the correct sequence. We validate structure before signature, and signature before expiry, so invalid always takes precedence.

## Step 4: Implement record_decision()
- [x] Execute UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Bind parameters: new_status, claim_id (in that order for the SET clause, then WHERE clause)
- [x] Get the row count from the cursor: `cursor.rowcount`
- [x] Return `True` if row count is 1, `False` otherwise
- [x] Do not call `conn.commit()` or `conn.rollback()`

**Why this order:** This is the simplest function but most critical for concurrency. The WHERE clause with both conditions ensures atomic first-click-wins behavior.

## Step 5: Run tests and verify
- [x] Run `uv run pytest tests/test_module5.py` - all tests must pass
- [x] Run `uv run pytest` - all tests including earlier modules must pass
- [x] Run `uv run check.py` - all style checks must pass
- [x] Run integration test: `uv run approvals.py list` - verify claim with links appears
- [x] Run end-to-end test: `uv run approvals.py decide "<approve_link>"` twice - first prints "Decision recorded: approved", second prints "Decision already recorded"
- [x] Quote the actual test output in the test report

**Why this order:** Unit tests confirm the functions work in isolation. Integration tests confirm they work with the real system. Code quality checks ensure the code is clean.
