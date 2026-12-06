# Module 3a - Requirements Verification Questions

## Question 1: Return format for claims
When the tool returns expense claims as JSON, should it return:
- **A. A JSON array of claim objects (recommended)** - Each claim is an object with fields like claim_id, employee_id, expense_date, etc., matching the structure in `data/expense_claims.csv`
- B. A JSON object with metadata (count, page info) plus an array of claims
- C. A single JSON object with claim_id as keys
- D. Other (please describe)

**Why I recommend A:** The tests expect a simple list that can be iterated directly. The CSV structure already has all needed fields. Keep it simple.

[Answer]: Return a JSON array of claim objects. The tool takes no inputs at all; it must identify the employee from the asker_id in the request metadata (`_meta`), not from a model-supplied employee ID.

---

## Question 2: Sorting order
The requirement says "newest first". Should this be sorted by:
- **A. submitted_on date (recommended)** - When the claim was submitted to the system
- B. expense_date - When the expense actually occurred
- C. claim_id (they appear sequential)
- D. Other (please describe)

**Why I recommend A:** "Newest" typically means when it entered the system, not when the expense happened. An old receipt might be submitted today.

[Answer]: Sort by `expense_date` descending (newest expense first), not by `submitted_on`.

---

## Question 3: Empty result handling
When an employee has no claims (or an unknown employee_id is passed), should the tool:
- **A. Return an empty array [] (recommended)**
- B. Return null
- C. Raise an error
- D. Other (please describe)

**Why I recommend A:** The tests check for `claims_for("E999") == []`. An empty list is the natural way to say "no matches".

[Answer]: Return an empty JSON array `[]` when the asker has no claims or the asker ID has no matching claims.

---

## Question 4: Date format in output
The CSV has dates like "2026-11-28". In the JSON output, should dates be:
- **A. String in YYYY-MM-DD format, unchanged from CSV (recommended)**
- B. ISO 8601 datetime string with time (2026-11-28T00:00:00Z)
- C. Unix timestamp
- D. Other (please describe)

**Why I recommend A:** The rule states "dates as YYYY-MM-DD" and the test expects `claim["expense_date"] == "2026-12-07"` as a string.

[Answer]: Return dates as strings in `YYYY-MM-DD` format, unchanged from the CSV.

---

## Question 5: Fields to include
Should the tool return:
- **A. All fields from expense_claims.csv (recommended)** - claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on
- B. Only the fields the test checks (claim_id, employee_id, expense_date, vendor, category, amount, status, submitted_on)
- C. A subset excluding internal fields like decided_by
- D. Other (please describe)

**Why I recommend A:** More data is usually better for a tool. The test checks the described fields exist but doesn't prohibit extra fields. Include everything from the CSV.

[Answer]: Return every column from `data/expense_claims.csv`: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Preserve an empty `decided_by` as an empty string. Return `amount` as a whole number, with no currency symbol.

---

## Question 6: Missing asker_id error message
When a call has no asker_id in the request meta, the error should say:
- **A. "No asker_id in request metadata" or similar technical message (recommended)**
- B. "Authentication required"
- C. "Access denied"
- D. Other (please describe)

**Why I recommend A:** The test checks that "asker" appears in the error message (case-insensitive). A clear technical message helps debugging. This is an internal tool error, not a user-facing auth failure.

[Answer]: Raise an error whose message says the asker is missing, for example: `No asker_id in request metadata`. The error message must contain the word `asker`.

---

## Assumptions

Based on the given files and requirements, use these assumptions:

1. **CSV structure is stable**: Read all columns from `data/expense_claims.csv`; the expected columns are `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`.

2. **Employee IDs are case-sensitive**: Match the `asker_id` exactly as it appears in the CSV (for example, `E017` is not `e017`).

3. **No pagination needed**: Return all claims belonging to the asker in one response.

4. **Status field is as-is**: Return status values exactly as they appear in the CSV, without translation.

5. **Amount is numeric**: Return the amount as a whole number, as stored in the CSV, with no currency symbol. The tool description should state that amounts are in rupees.

6. **Empty `decided_by` stays an empty string**: Do not convert an empty CSV value to `null` or omit the field.

7. **No matching claims means an empty array**: Return `[]` if the asker has no claims. Do not accept an employee ID as a tool argument.

8. **Read the CSV on every tool call**: The file is small, and reading it each time ensures the returned claims reflect the current file.

9. **Identity comes only from request metadata**: Read the asker with `getattr(ctx.request_context.meta, "asker_id", None)`. If it is missing, raise an error whose message contains the word `asker`. The model must not supply or choose the employee identity.

10. **Sort by expense date**: Sort claims by `expense_date` descending, newest first.

Please confirm these assumptions or let me know if any need adjustment.