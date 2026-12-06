# Requirements Verification Questions - Module 4

## Questions for the Student

### 1. Date Format in Expense Date
The `expense_date` arrives as a string "YYYY-MM-DD". Should we parse it to a `datetime.date` object for comparison with `today`?

A. Yes, parse it to `datetime.date` for the comparison  
B. Compare the strings directly  
C. Convert both to timestamps  
D. Other (please describe)  

**Recommended:** A - Parse to `datetime.date` for safe date arithmetic, following the rule "Compare dates as dates (datetime.date), never as text."

[Answer]: A. Parse the expense date to a datetime.date and compare dates as dates, never as text. The claim's age is today (the course date, APP_NOW) minus the expense date: 30 days passes, 31 fails and is refused under FIN-003.

---

### 2. Vendor Normalization Details
When normalizing vendor names for duplicate detection, what level of normalization should we apply?

A. Convert to uppercase and collapse multiple spaces to single spaces, but keep all characters  
B. Remove all whitespace entirely  
C. Remove all punctuation as well  
D. Other (please describe)  

**Recommended:** A - Convert to uppercase and collapse multiple spaces to single spaces, as shown in the example: "Cafe  Aroma" matches "CAFE AROMA"

[Answer]: A. Change both names to capitals and remove extra spaces before comparing them. Build a set of (vendor, date) pairs once from earlier_claims, and look each new claim up in it, so each check is one lookup however many claims there are.

---

### 3. Grade Not on Rule Card
If the employee has a grade (e.g., "4" or "Manager") that is not in the meal_limit dictionary, what should happen?

A. Send to manager_review with decided_by ""  
B. Refuse the claim  
C. Use a default limit  
D. Other (please describe)  

**Recommended:** A - The docstring says "anything not clearly fine goes to manager_review" and gives "no limit known for the grade" as an example

[Answer]: D (Other). Send it to manager_review, never to approved: a grade with no limit on the rule card can't be checked. Not clearly fine goes to a person. I don't accept the suggested decided_by of an empty string as given: use what the docstring contract in claim_rules.py and the tests in tests/test_module4.py say.

---

### 4. Checks List Order
The tests expect checks in the order FIN-001, FIN-003, FIN-008. Should we always build them in this order regardless of which rule causes a refusal?

A. Yes, always build checks in this order: FIN-001, FIN-003, FIN-008  
B. Only include the check that failed  
C. Order them by which failed first  
D. Other (please describe)  

**Recommended:** A - The test checks that the rule_id list is ["FIN-001", "FIN-003", "FIN-008"], so all three checks must always appear in this order

[Answer]: A. Yes, record all three checks, in the order FIN-001, FIN-003, FIN-008. A claim exactly at the meal limit passes; one rupee over goes to manager_review, never to approval. If a claim is both a duplicate and late, refuse it under FIN-008, the more serious reason. When all three rules pass, decided_by is AUTO-001.

---

### 5. Deadline Boundary
The docstring says "30 days passes, 31 fails". Should we calculate the age as `(today - expense_date).days`?

A. Yes, use `(today - expense_date).days` and check if it's <= max_age_days  
B. Use a different calculation  
C. Consider business days only  
D. Other (please describe)  

**Recommended:** A - Straightforward calendar day arithmetic using Python's date subtraction

[Answer]: A. Yes, today (the course date) minus the expense date, using (today - expense_date).days. 30 days passes, 31 fails and is refused under FIN-003.

---

### 6. Amount Comparison Precision
The claim amount arrives as a number. Should we compare it directly to the meal limit, or round it first?

A. Compare directly (e.g., 2500.0 <= 2500.0 passes)  
B. Round to two decimal places first  
C. Round to whole rupees  
D. Other (please describe)  

**Recommended:** A - Direct comparison; the tests use exact values and Python handles float comparison correctly for these cases

[Answer]: A. Compare directly: a claim exactly at the limit passes and one rupee over goes to manager_review. In each check's description, show amounts as whole rupees with commas, for example '₹1,200 against the grade 3 limit of ₹2,500'.

---

## Assumptions

Based on the code, tests, and task description, I'm making these assumptions:

1. **All three checks are always performed and recorded**, even if an earlier rule would refuse the claim. This matches the test expectation that all three rule_ids appear in the checks list.

2. **The duplicate check takes priority over the deadline check** when both fail. The test `test_a_duplicate_wins_over_the_deadline` confirms this: decided_by should be "FIN-008" when both rules fail.

3. **The function is purely deterministic** - same inputs always produce the same output. No randomness, no external state.

4. **Empty or missing grade string** (e.g., "") means we can't find a limit, so the claim goes to manager_review.

5. **The checks list documents what was compared**, not just pass/fail. For example, a check might say "checked: 1200 against limit of 2500 for grade 3".

6. **All amounts are in rupees** and are non-negative (the system would validate this earlier in the flow).

7. **Expense dates are valid ISO format strings** (YYYY-MM-DD) that can be parsed by `datetime.date.fromisoformat()`.

8. **The earlier_claims list contains only relevant fields** (vendor and expense_date) for this employee, already filtered by the caller.
3.