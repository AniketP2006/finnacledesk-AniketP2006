# Code Generation Plan - Module 4

## Steps to Implement `decide_claim()`

- [x] **Step 1:** Create helper function `_normalize_vendor(vendor: str) -> str` that converts a vendor name to uppercase and collapses multiple spaces to single spaces. This keeps the normalization logic in one place and makes it easy to test.

- [x] **Step 2:** Parse `claim["expense_date"]` from string "YYYY-MM-DD" to a `datetime.date` object using `date.fromisoformat()`. Store it in a variable `expense_date`.

- [x] **Step 3:** Build a set of (normalized_vendor, expense_date) tuples from `earlier_claims`. Use a set comprehension that normalizes each vendor and keeps the date as-is: `{(_normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}`.

- [x] **Step 4:** Check FIN-001 meal limit. Look up `claim["grade"]` in `rules["meal_limit"]`. If the grade exists and `claim["amount"] <= limit`, the check passes. If the grade doesn't exist in the dictionary, the check fails. Store the result and build the check dictionary with rule_id "FIN-001", a descriptive name, what was checked (amount vs limit for the grade), and the pass/fail boolean.

- [x] **Step 5:** Check FIN-003 deadline. Calculate `age_days = (today - expense_date).days`. If `age_days <= rules["max_age_days"]`, the check passes. Build the check dictionary with rule_id "FIN-003", name, what was checked (age vs max age), and pass/fail.

- [x] **Step 6:** Check FIN-008 duplicate. Normalize the claim's vendor and look up `(_normalize_vendor(claim["vendor"]), claim["expense_date"])` in the earlier claims set. If found, it's a duplicate and the check fails. Build the check dictionary with rule_id "FIN-008", name, what was checked (vendor and date vs earlier claims), and pass/fail.

- [x] **Step 7:** Build the checks list in order: `[fin001_check, fin003_check, fin008_check]`.

- [x] **Step 8:** Determine decision and decided_by based on priority rules:
  - If FIN-008 failed (duplicate): `decision = "refused"`, `decided_by = "FIN-008"`
  - Else if FIN-003 failed (late): `decision = "refused"`, `decided_by = "FIN-003"`
  - Else if all three passed: `decision = "approved"`, `decided_by = "AUTO-001"`
  - Else (FIN-001 failed or unclear): `decision = "manager_review"`, `decided_by = ""`

- [x] **Step 9:** Return the result dictionary: `{"decision": decision, "decided_by": decided_by, "checks": checks}`.

- [x] **Step 10:** Format amounts in check descriptions as rupees with commas and the ₹ symbol. Use a helper or inline formatting: `f"₹{amount:,.0f}"` for whole rupees or `f"₹{amount:,.2f}"` if decimals are needed.

## Implementation Notes

**Helper function rationale:** The vendor normalization happens in two places (building the set and looking up the claim's vendor), so a helper function avoids duplication and makes the logic clear.

**Date parsing:** `date.fromisoformat()` is the standard way to parse ISO date strings in Python 3.7+. It validates the format and raises `ValueError` if the string is malformed, which fails safely.

**Set for duplicates:** A set gives O(1) lookup time. Building it once at the start means each claim check is fast regardless of how many earlier claims exist.

**Decision logic:** The priority order is explicit: duplicate wins, then late, then all pass for approval, else manager review. This matches the test `test_a_duplicate_wins_over_the_deadline`.

**Conservative approval:** Any case where we can't verify the meal limit (grade not in dictionary, or amount over limit) goes to manager review with empty decided_by. The only path to automatic approval is passing all three rules.
