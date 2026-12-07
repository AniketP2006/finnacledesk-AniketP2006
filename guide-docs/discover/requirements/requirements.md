# Requirements - Module 5: Signed Links and First Click Wins

## Goal

Implement four functions in `links.py` that allow the manager to approve or reject expense claims through signed links that cannot be forged, and ensure only the first click counts even if two clicks arrive at the same moment.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
`sign(payload, key)` creates a cryptographic signature of the payload string using HMAC-SHA256 with the provided key. The signature is returned as 64 lowercase hexadecimal characters. The payload is encoded as UTF-8 before signing.

**Test:** Given payload "EXP-0035.approve.1800172800" and a 32-byte key, the signature must be "c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c". Different payloads or keys produce different signatures.

### FR2: Token Generation
`make_token(claim_id, decision, expires_at, key)` creates a token in the format `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**Test:** A token for claim "EXP-0035", decision "approve", with an expiry timestamp, starts with "EXP-0035.approve." and contains exactly three dots separating four parts.

### FR3: Token Validation - Structure and Signature
`check_token(token, key, now)` validates a token in this order:

1. **Empty check:** Empty or whitespace-only tokens immediately return ("invalid", "", "")
2. **Four-part structure:** Split on dots; must produce exactly 4 parts
3. **Field format validation:**
   - Part 0 (claim ID): Must match pattern `EXP-` followed by one or more digits
   - Part 1 (decision): Must be exactly "approve" or "reject"
   - Part 2 (expiry): Must contain only digits (no length restriction)
   - Part 3 (signature): Must be exactly 64 characters, all lowercase hexadecimal
4. **HMAC verification:** Recompute HMAC-SHA256 of parts 0, 1, and 2 joined by dots. Compare using `hmac.compare_digest()` to prevent content-dependent short-circuit timing leaks that could reveal partial signature matches.

Invalid tokens (wrong structure, wrong format, or signature mismatch) return ("invalid", "", "") regardless of expiry. Only tokens that pass all structure and signature checks proceed to expiry validation.

**Test:** Changing any character in the token (claim ID, decision, expiry, or signature) makes it invalid. A token signed with a different key is invalid. Empty strings, tokens with wrong structure, and tokens with "nonsense" values return ("invalid", "", "").

### FR4: Token Validation - Expiry
After passing all structure and signature checks in FR3, `check_token()` checks whether the token has expired. A token is expired when `now >= expires_at` (the boundary condition where now equals expires_at counts as expired).

Invalid tokens (from FR3) return ("invalid", "", "") and never reach expiry checking - invalid takes precedence over expired. Expired tokens that have valid structure and signature return ("expired", claim_id, decision) so the system can show why the link didn't work. Valid, non-expired tokens return ("ok", claim_id, decision).

**Test:** A token with expiry of NOW-1 checked at NOW is expired. A token with expiry of NOW checked at NOW is expired. Both return ("expired", "EXP-0035", "reject").

### FR5: First Click Wins
`record_decision(conn, claim_id, new_status)` records the manager's decision only if the claim is still waiting. It uses one guarded SQL UPDATE statement:

```sql
UPDATE claims 
SET status = ?, decided_by = 'manager' 
WHERE claim_id = ? AND status = 'manager_review'
```

The function returns True if the row count is 1 (this click was first and the decision was recorded), or False if the row count is 0 (the claim doesn't exist or someone already decided). The function performs no commit; the caller manages the transaction.

**Test:** The first call to `record_decision()` for a waiting claim returns True and updates the status to the new value with decided_by set to "manager". A second call with a different status returns False and changes nothing. A call for a claim that is not waiting (status != 'manager_review') returns False and changes nothing.

## Guardrails

### G1: Signature Timing Attack Prevention
Signature comparison uses `hmac.compare_digest()`, never the `==` operator. The `==` operator short-circuits on the first mismatched character, creating a content-dependent timing leak: the time taken reveals how many characters matched. This would allow an attacker to forge signatures one character at a time by measuring response times. `hmac.compare_digest()` is designed to prevent such content-dependent short-circuit timing leaks, though absolute constant-time execution cannot be guaranteed in every environment.

**Enforcement:** Code review confirms `hmac.compare_digest()` is used for all signature comparisons in `check_token()`.

### G2: Race Condition Prevention
Two concurrent clicks on different links (Approve and Reject) for the same claim must result in exactly one decision being recorded, with no possibility of a race condition. This is enforced by the WHERE clause including both `claim_id = ?` AND `status = 'manager_review'` in a single atomic UPDATE. Reading the status first and then updating would create a race: both clicks could pass the read and both would update. The row count from the guarded UPDATE determines which click was first.

**Enforcement:** Code review confirms `record_decision()` performs no SELECT before UPDATE, and the WHERE clause includes the status check.

### G3: Transaction Management Boundary
`record_decision()` performs no commit or rollback. The caller (`approvals.py`) wraps the call in its own transaction that includes updating the `approval_requests` table. If `record_decision()` committed, it would break the caller's ability to roll back both tables together on error.

**Enforcement:** Code review confirms no `conn.commit()` or `conn.rollback()` calls in `record_decision()`.

### G4: Secret Key Protection
The secret key in `data/approval.key` must never be printed, logged, or committed to version control. The key is already in `.gitignore`. Our functions receive the key as a parameter but never output it.

**Enforcement:** At Finish stage, run `git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` to confirm no API keys are staged, and `git check-ignore data/approval.key` confirms the key file is ignored.

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module5.py`** (locked, cannot be changed):
   - Signature generation with known input produces expected output
   - Valid tokens are accepted
   - Tokens with any altered character are rejected
   - Tokens signed with wrong key are rejected
   - Badly formed tokens are rejected
   - Expired tokens are rejected with claim_id and decision returned
   - First click records the decision
   - Second click changes nothing
   - Claims not waiting are never changed

2. **Integration test with `uv run approvals.py list`**: Shows a waiting claim with Approve and Reject links.

3. **End-to-end test with `uv run approvals.py decide "<link>"`**: First execution prints "Decision recorded: approved", second execution prints "Decision already recorded".

4. **Code quality with `uv run check.py`**: All style and format checks pass.

5. **Full test suite with `uv run pytest`**: All tests from earlier modules still pass.
