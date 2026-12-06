# Module 3a - Execution Plan

## Files to change

### 1. finnacle_mcp_server/server.py
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. The addition includes:

**Input validation model (about 5 lines):**
- A Pydantic `BaseModel` subclass with zero fields
- Configuration: `model_config = {"extra": "forbid"}` to reject any arguments
- This ensures the AI model cannot pass an employee ID or any other parameter

**Tool function (about 35-40 lines):**
- Decorated with `@mcp.tool()`
- Signature: only `ctx: Context` as the parameter (injected by FastMCP, not model-supplied)
- Docstring describing what the tool returns, each field format, and that it takes no input
- Read `asker_id` using exactly: `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- Check for missing asker **before** reading the CSV, raise error with "asker" in message if None
- Read `data/expense_claims.csv` using Python's csv module
- Filter rows where `employee_id` matches `asker_id`
- Sort by `expense_date` descending (newest expense first)
- Return all nine CSV columns as JSON: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`
- Preserve dates as YYYY-MM-DD strings from CSV
- Keep amounts as whole numbers (no currency symbols)
- Preserve empty `decided_by` as empty strings
- Return empty array `[]` if no claims match
- Log to stderr only using `logger.info()` - no `print()` statements

**Estimated total:** About 45 lines including the input model, tool function, and CSV processing logic

## Tests to run

### 1. uv run pytest tests/test_module3a.py
Runs all seven locked tests that verify:
- The tool exists in the MCP server's tool list
- An employee sees only their own claims (E017 sees only EXP-0033)
- Claims are sorted by expense_date descending (E012's claims: EXP-0031 before EXP-0027)
- Each claim has all required fields (test checks 8 of the 9 fields)
- The tool's input schema has no properties (zero parameters enforced)
- A call with no asker_id is refused with error message containing "asker"
- An unknown employee gets an empty array

### 2. uv run tools_check.py --as E017
Manual verification that E017 sees only their claim EXP-0033, with no other employee's claims.

### 3. uv run tools_check.py --as E012
Manual verification that E012 sees only their two claims: EXP-0031 and EXP-0027, sorted newest first.

### 4. uv run check.py
Runs the project's style and correctness checks (linting, formatting, etc.).

## What we will not do

- **No changes to mcp_runtime.py:** Already correctly passes `asker_id` in request metadata
- **No changes to tests/test_module3a.py:** Locked tests that define the tool's contract
- **No changes to data/expense_claims.csv or data/employees.csv:** Given test data
- **No changes to pyproject.toml:** Library versions stay pinned (`mcp==1.30.0`)
- **No changes to handler.py:** Part 3b (later) will build the agent that calls this tool
- **No pagination parameters:** Return all claims for the asker in one response
- **No filtering parameters:** No date range, status filter, or amount filter
- **No authentication beyond asker_id check:** Trust that the desk authenticated the user
- **No data validation beyond missing asker_id:** Return CSV data as-is
- **No caching:** Read CSV fresh on every call to ensure current data
- **No extra test files:** The locked tests are sufficient for this module

## Work units

This module has one unit of work: add the `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`. It's a straightforward implementation following the existing `search_handbook` tool pattern, with strict security controls to prevent cross-employee data access.
