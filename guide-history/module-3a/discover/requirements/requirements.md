# Module 3a - Requirements: get_my_expense_claims Tool

## Goal

Add the `get_my_expense_claims` tool to FinnacleDesk's MCP server. This tool returns an employee's own expense claims, sorted newest first, as JSON. The critical security requirement: an employee must never see another employee's claims, regardless of how the question is worded.

## Functional Requirements

### FR1: Identity from system only
The tool reads who is asking using exactly `getattr(ctx.request_context.meta, "asker_id", None)`, which the desk's runtime sets. The tool function signature has only `ctx: Context` as its parameter - `ctx` is injected by FastMCP and is not a model-supplied argument. The tool uses a zero-field Pydantic `BaseModel` with `extra = "forbid"` to reject any input arguments, so the AI model has no way to name or choose an employee. The tool checks for a missing asker before reading the CSV. If the request has no `asker_id`, the tool raises an error whose message contains the word "asker".

**Test:** Call the tool through MCP with no `asker_id` in the metadata. The call fails with an error message containing "asker".

### FR2: Return only the asker's claims
The tool reads `data/expense_claims.csv` and returns only the rows where `employee_id` matches the `asker_id` from the request metadata. If the asker has no claims, the tool returns an empty JSON array `[]`.

**Test:** Call the tool as employee E017. The result contains only claim EXP-0033 (the only claim with `employee_id` E017). Call it as employee E999 (who has no claims). The result is an empty array.

### FR3: Complete claim data
Each claim in the returned JSON array includes all nine fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates are preserved as YYYY-MM-DD strings from the CSV. The `amount` is kept as a whole number without currency symbols. Empty `decided_by` values are preserved as empty strings. The tool returns all nine columns even though the tests explicitly check only eight fields.

**Test:** Call the tool as E017 and check the returned claim. It has all nine CSV fields including `decided_by`. The `expense_date` field equals "2026-12-07" as a string.

### FR4: Newest expense first
Claims are sorted by `expense_date` descending (most recent expense date first). This shows the asker their latest spending activity at the top of the list.

**Test:** Call the tool as employee E012, who has two claims: EXP-0031 (expense_date 2026-12-02) and EXP-0027 (expense_date 2026-11-20). The returned array has EXP-0031 first, then EXP-0027.

### FR5: Clear tool description
The tool's docstring describes what the tool returns for the AI model: a JSON array of the asker's expense claims, sorted by expense date (newest first), with each field's name and format. The description states that amounts are in rupees and that the tool takes no input.

**Test:** List the MCP server's tools. The `get_my_expense_claims` tool's input schema has no properties (the tool accepts no arguments).

## Guardrails

**G1: No cross-employee access**  
The tool never accepts an employee ID as an input parameter. The `asker_id` comes only from the request's `_meta`, which the desk's runtime controls. A Pydantic input model with zero fields and `extra = "forbid"` enforces that the tool rejects any arguments. This design ensures the AI model cannot ask for another employee's claims, even if the user's prompt tries to trick it.

**How the code enforces it:** The tool function is decorated with `@mcp.tool()` and its signature has only `ctx: Context` as its parameter. A Pydantic `BaseModel` subclass with no fields and `extra = "forbid"` validates the (empty) input and rejects additional fields.

**G2: No secrets in output**  
The MCP server logs to stderr only. It never prints to standard output except through the FastMCP framework's response mechanism, because a stray print statement breaks the MCP connection.

**How the code enforces it:** Use `logger.info(...)` for logging (which writes to stderr). No `print()` calls anywhere in the tool code.

**G3: Failed authentication stops immediately**  
If the request metadata has no `asker_id`, the tool raises an error before reading the CSV. The error message contains the word "asker" so the test can confirm the right failure path.

**How the code enforces it:** The tool checks `asker_id = getattr(ctx.request_context.meta, "asker_id", None)` at the start. If `asker_id is None`, it raises a `ValueError` or `RuntimeError` with a message like "No asker_id in request metadata".

## Changes Summary

One file changes: `finnacle_mcp_server/server.py`. Add the `get_my_expense_claims` tool after the existing `search_handbook` tool, following the same pattern. The tool reads the CSV, filters by `employee_id`, sorts by `expense_date` descending, and returns JSON. The pinned library versions (`mcp==1.30.0`) stay unchanged.
