# Requirements Verification Questions - Module 5

## Q1: Token format validation strictness
When checking a token's form, should we validate that the claim_id strictly matches the pattern `EXP-` followed by digits (as shown in the examples), or accept any non-empty claim_id string?

A. Strictly validate `EXP-\d+` pattern (recommended)  
B. Accept any non-empty claim_id string  
C. Accept any claim_id that contains no dots  
D. Other (please describe)

**Recommended:** A - The examples and test show `EXP-0035` pattern, and strict validation prevents malformed tokens from passing initial checks.

[Answer]: Choose A. Strictly validate the claim ID using the EXP-\d+ pattern. The token signature must cover the first three parts joined by dots: claim ID, decision and expiry. Generate the signature using HMAC-SHA256 and verify it using hmac.compare_digest(), never ==.

## Q2: Expiry timestamp boundary behavior
When checking if a token is expired, the rule is "now is at or after the expiry". Should we treat the exact expiry timestamp as:

A. Expired (now >= expires_at) (recommended)  
B. Still valid (now > expires_at)  
C. Other (please describe)

**Recommended:** A - The docstring says "at or after", and the test confirms this with `check_token(..., NOW)` where token expiry is NOW.

[Answer]: Choose A. The token is expired when now >= expires_at. This means it is invalid at the exact expiry timestamp as well as after it. Validate the token's format and signature before checking expiry. Invalid tokens must return invalid, even if their expiry timestamp is in the past.

## Q3: Empty or whitespace-only tokens
How should `check_token()` handle empty strings or whitespace-only input?

A. Return ("invalid", "", "") immediately (recommended)  
B. Try to parse them and let them fail naturally  
C. Raise an exception  
D. Other (please describe)

**Recommended:** A - Fail fast on clearly invalid input, as shown in the test with empty string `""`.

[Answer]: Choose A. Return ("invalid", "", "") immediately for empty or whitespace-only tokens. For any invalid token, return empty strings for the claim ID and decision. For an expired but correctly signed token, return its claim ID and decision along with the expired status.

## Q4: Database row count interpretation
In `record_decision()`, when the UPDATE statement returns a row count of 0, this means:

A. The claim_id doesn't exist OR the status is not 'manager_review' (recommended)  
B. Only that the status is not 'manager_review'  
C. Only that the claim_id doesn't exist  
D. Other (please describe)

**Recommended:** A - The WHERE clause checks both conditions, so either could cause zero rows changed. The calling code doesn't need to distinguish.

[Answer]: Choose A. Use one guarded SQL UPDATE:
UPDATE claims
SET status = ?, decided_by = 'manager'
WHERE claim_id = ?
AND status = 'manager_review'
Use the UPDATE's row count to determine whether the decision was recorded. A row count of zero means the claim does not exist or is no longer awaiting manager review. Do not read the status before updating, because concurrent clicks could both pass the initial check. record_decision() must not commit; approvals.py manages the transaction.

## Assumptions

1. **Character encoding**: The payload for signing is encoded as UTF-8 (as stated in the `sign()` docstring).

2. **Hexadecimal case**: The signature uses lowercase hexadecimal characters (as stated in the `sign()` docstring: "64 lower-case hexadecimal characters").

3. **Token parsing**: The token format is exactly `claim_id.decision.expiry.signature` with three dots, so splitting on "." gives exactly 4 parts.

4. **Valid decisions**: Only "approve" and "reject" are valid decision values in tokens.

5. **Signature length**: The signature must be exactly 64 hexadecimal characters (HMAC-SHA256 produces 32 bytes = 64 hex chars).

6. **Expiry format**: The expiry timestamp is seconds since Unix epoch (1970-01-01 UTC), represented as a decimal integer string containing only digits (no specific length limit enforced in check_token).

7. **Thread safety**: The guarded UPDATE in `record_decision()` is sufficient for concurrent access because SQLite serializes writes automatically.

8. **Transaction management**: `record_decision()` performs no commit or rollback; the caller (`approvals.py`) manages the transaction.
