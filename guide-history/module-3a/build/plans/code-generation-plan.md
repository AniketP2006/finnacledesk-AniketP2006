# Module 3a - Code Generation Plan

## Steps

### Step 1: Add import for csv module
- [x] Add `import csv` after the existing imports in `finnacle_mcp_server/server.py`
- [x] Add `from pathlib import Path` after the existing imports (needed to read the CSV file)

### Step 2: Create the zero-field Pydantic input model
- [x] Add `GetMyExpenseClaimsInput` class after the `SearchHandbookInput` class
- [x] Define it as `class GetMyExpenseClaimsInput(BaseModel):`
- [x] Add docstring: `"""The checked input of get_my_expense_claims (which accepts no input)."""`
- [x] Add `model_config = {"extra": "forbid"}` to reject any arguments
- [x] No fields - leave the class body empty except for the config

### Step 3: Write the tool function signature and docstring
- [x] Add `@mcp.tool()` decorator
- [x] Define function: `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Write comprehensive docstring describing:
  - Takes no input
  - Returns JSON array of asker's claims
  - Sorted by expense_date descending (newest first)
  - All nine fields with types and formats
  - Amounts are in rupees (numbers)
  - Dates are YYYY-MM-DD strings
  - Returns empty array `[]` if no claims

### Step 4: Read and validate asker_id
- [x] Read asker with: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Add log statement: `logger.info("get_my_expense_claims called by %s", asker_id)`
- [x] Check if asker_id is None
- [x] If None, raise `ValueError("No asker_id in request metadata")`

### Step 5: Read the CSV file
- [x] Define CSV path: `claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open file with `with open(claims_file, "r", encoding="utf-8") as f:`
- [x] Create reader: `reader = csv.DictReader(f)`
- [x] Read all rows into a list

### Step 6: Filter claims by employee_id
- [x] Filter the list to include only rows where `row["employee_id"] == asker_id`
- [x] Build claim dictionaries with all nine fields
- [x] Convert `amount` to integer: `int(row["amount"])`
- [x] Preserve other fields as strings (dates stay YYYY-MM-DD, empty decided_by stays empty string)

### Step 7: Sort by expense_date descending
- [x] Sort the filtered claims list by `expense_date` in descending order (newest first)
- [x] Use: `claims.sort(key=lambda c: c["expense_date"], reverse=True)`

### Step 8: Return JSON
- [x] Return `json.dumps(claims, ensure_ascii=False)`
- [x] This returns all claims for the asker, or `[]` if none match

### Step 9: Verify the implementation
- [x] Run `uv run pytest tests/test_module3a.py` - all 7 tests must pass
- [x] Run `uv run tools_check.py --as E017` - must show only EXP-0033
- [x] Run `uv run tools_check.py --as E012` - must show EXP-0031, EXP-0027 in that order
- [x] Run `uv run check.py` - must pass all checks

## Implementation notes

- Follow the pattern of `search_handbook`: logger for stderr, json.dumps for output
- The zero-field Pydantic model ensures no inputs can be passed, but the real enforcement is the function signature having only `ctx: Context`
- CSV reading happens on every call (no caching) to ensure fresh data
- All string CSV values stay as strings except `amount` which becomes an integer
- Empty `decided_by` values stay as empty strings (not converted to null)
