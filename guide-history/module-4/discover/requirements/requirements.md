# Requirements - Module 4: Claim Decision Rules

## Goal

Implement `decide_claim()` in `claim_rules.py` to enforce three business rules that decide whether an expense claim is approved, refused, or sent to a manager for review. This function keeps the decision logic in pure Python code that cannot be manipulated by prompt injection attacks, unlike an AI model that could be fooled by malicious text on a receipt.

## Functional Requirements

### FR-1: Meal Limit by Grade (FIN-001)
The function checks the claim amount against the meal limit for the employee's grade from the rule card:
- Grade 1: ₹1,500
- Grade 2: ₹2,000  
- Grade 3: ₹2,500

A claim at or under the limit passes. One rupee over goes to manager_review.

**Test:** `test_exactly_at_the_meal_limit_passes` verifies ₹2,500 for grade 3 passes; `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` verifies ₹2,501 goes to manager_review.

### FR-2: 30-Day Deadline (FIN-003)
The function calculates the claim's age as `(today - expense_date).days` where `today` is the course's business date and `expense_date` is parsed from the string "YYYY-MM-DD" to a `datetime.date` object.

Claims 30 days old or less pass. Claims 31 days old or more are refused with `decided_by` "FIN-003".

**Test:** `test_thirty_days_old_passes` verifies 30 days passes; `test_thirty_one_days_old_is_refused_by_fin_003` verifies 31 days is refused under FIN-003.

### FR-3: Duplicate Detection (FIN-008)
The function builds a set of (vendor, date) pairs from `earlier_claims`, normalizing vendor names to uppercase with extra spaces collapsed to single spaces. When checking the new claim, it normalizes its vendor the same way and looks it up in the set.

A claim with the same normalized vendor and exact date as an earlier claim is refused with `decided_by` "FIN-008".

**Test:** `test_a_duplicate_is_refused_by_fin_008` verifies "Cafe  Aroma " on 2026-12-07 matches "CAFE AROMA" on the same date; `test_same_vendor_on_another_day_is_not_a_duplicate` verifies different dates don't match.

### FR-4: Decision Priority
- If the claim is a duplicate (FIN-008 fails), refuse it with `decided_by` "FIN-008", even if other rules also fail.
- If the claim is not a duplicate but is over 30 days old (FIN-003 fails), refuse it with `decided_by` "FIN-003".
- If all three rules pass, approve with `decided_by` "AUTO-001".
- Otherwise (for example, over the meal limit or unknown grade), return `manager_review` with `decided_by` "".

**Test:** `test_a_duplicate_wins_over_the_deadline` verifies FIN-008 takes priority over FIN-003.

### FR-5: Edge Cases
- If the employee's grade is not in the `meal_limit` dictionary (for example, grade "" or "4"), the function cannot verify the meal limit, so it returns `manager_review` with `decided_by` "".
- The function is pure: no AI calls, no file access, no database queries, no system clock. All inputs arrive as arguments.

**Test:** `test_no_known_limit_for_the_grade_goes_to_the_manager` verifies grade "" goes to manager_review.

### FR-6: Checks List
The function returns a list of three checks, one per rule, always in the order FIN-001, FIN-003, FIN-008. Each check records:
- `rule_id`: the rule identifier
- `name`: a short description of what the rule checks
- `checked`: what was compared, with amounts formatted as whole rupees with commas (e.g., "₹1,200 against the grade 3 limit of ₹2,500")
- `passed`: True or False

All three checks are recorded even if an earlier check fails.

**Test:** `test_each_check_says_what_was_compared` verifies each check has a non-empty `checked` field and a boolean `passed` field.

## Guardrails

### GR-1: Pure Function
The function has no side effects and no dependencies on external state. Same inputs always produce the same output. This makes the function:
- **Easy to test** with no mocking or setup
- **Impossible to manipulate** through prompt injection or other attacks
- **Predictable** in production because the logic is explicit in code

The function signature enforces this: all data arrives as arguments, nothing is read from the environment.

### GR-2: Conservative Approval
Anything not clearly fine goes to `manager_review`, never to `approved`. This includes:
- Claims over the meal limit
- Grades not on the rule card
- Any unexpected data

The only path to automatic approval is passing all three rules. This prevents the system from approving claims it cannot fully verify.

### GR-3: Date Comparison Safety
Dates are compared as `datetime.date` objects, never as strings. String comparison would fail across month and year boundaries (e.g., "2026-11-30" < "2026-12-01" works as strings by chance, but "2026-09-30" < "2026-10-01" also works while "2026-01-05" < "2025-12-20" would give the wrong answer if we relied on alphabetical ordering across years).

Parsing validates the date format and raises an error if the string is malformed, failing safely.

### GR-4: Efficient Duplicate Check
The duplicate check builds a set of (normalized_vendor, date) pairs once from `earlier_claims`, then each lookup is O(1) constant time. This prevents the check from slowing down as employees file more claims over time.

Normalization (uppercase, collapsed spaces) handles minor variations in vendor names without requiring exact string matches that would miss duplicates like "Cafe Aroma" vs "CAFE AROMA".

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module4.py`**: These locked tests verify each rule, edge cases, decision priority, and the checks list structure. All tests must pass.

2. **Integration test with real receipt**: `uv run ask.py --receipt receipts/RC-14.png --as E012` reads a receipt, then `uv run ask.py "Yes, file it" --as E012` files it. The result should be "Approved automatically (AUTO-001)".

3. **Full test suite**: `uv run pytest` runs all tests including earlier modules to verify the change doesn't break existing functionality.

4. **Code quality check**: `uv run check.py` verifies formatting, linting, and type hints.
