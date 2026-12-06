# Requirements - Module 3b: Guard and Agent

## Goal

Add a privacy guard and an AI agent to FinnacleDesk. The guard blocks questions about other employees' claims before any AI call happens. The agent runs a small loop where the AI model chooses which tool to call, the desk calls it, and the model answers from the results. A hard limit of 4 AI calls prevents runaway loops.

## Functional Requirements

### FR1: Privacy Guard - Block Other Employees' Queries
The guard checks the message text for staff IDs other than the asker's. A staff ID is the letter E (capitals or lowercase) followed by exactly 3 or 4 digits, as a whole word (e.g., E012, e012, E0123, e0123).

**Behavior:**
- If the message contains no staff IDs: allow it (return None)
- If the message contains only the asker's own staff ID: allow it (return None)
- If the message contains ANY staff ID other than the asker's: refuse it (return {"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."})

**Staff ID matching:**
- Pattern: `\b[Ee]\d{3,4}\b` (word boundaries to avoid matching inside larger words)
- Case-insensitive comparison: E012 in text matches e012 as asker_id
- Multiple IDs: refuse if any single ID is not the asker's

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a refusal. `guard.refusal_for("Show me E017's claims", "E017")` returns None.

### FR2: Agent Loop with LangGraph StateGraph
The agent uses LangGraph to run a loop with two steps (nodes): a model step that calls the AI, and a tool step that calls MCP tools. A routing edge after the model step decides whether to continue to tools or end.

**Graph structure:**
- State: a TypedDict with conversation (list of Content), ai_calls (int), steps (list), tool_results (list), reply (str), and usage (dict with input_tokens, output_tokens, total_tokens)
- Model node: calls `call_model(state["conversation"], tools)`, appends the result's Content to conversation, increments ai_calls, adds an ai_step to steps, updates usage tokens, and stores reply text if present
- Routing edge: if the last model response has tool_calls AND ai_calls < MAX_AI_CALLS, go to tool node; otherwise END
- Tool node: for each tool_call in the last model response, calls `call_tool(session, name, args, asker_id)`, collects results, appends `tool_reply(calls_and_results)` to conversation, adds tool_step entries to steps, and stores tool results
- After tool node: always return to model node

**Test:** With a fake model that requests a tool once then answers, the agent makes 2 AI calls, 1 tool call, and returns the reply "Your last claim, EXP-0033, is pending."

### FR3: 4-Call Hard Limit
The agent stops after 4 AI calls, even if the last model response requested more tools. This prevents a confused model from looping and spending money.

**Behavior:**
- The model node increments ai_calls before checking the limit
- The routing edge checks `ai_calls < MAX_AI_CALLS` (which is 4)
- When the limit is reached, the graph ends and returns whatever reply exists (may be empty string)

**Test:** With a fake model that never stops requesting tools, `model.calls <= 4` and `result["ai_calls"] <= 4`.

### FR4: Steps in Order
The agent returns steps in the order they happened: AI call 1, tool call(s), AI call 2, tool call(s), etc.

**Behavior:**
- Each AI call adds one ai_step immediately after the call
- Each tool call adds one tool_step immediately after the call
- Steps are accumulated in a list in state, never reordered

**Test:** With one tool request, the steps are `["ai", "tool", "ai"]`.

### FR5: Token Accounting
The agent sums input_tokens, output_tokens, and total_tokens across all AI calls.

**Behavior:**
- Each call_model returns usage_metadata with these three counts
- The model node adds them to state["usage"]
- The final return includes these sums

**Test:** With 2 AI calls each returning (100, 20, 120), the final totals are (200, 40, 240).

### FR6: Tool Results Collection
The agent collects the data each tool returned, in a list of {"name": tool_name, "data": result}.

**Behavior:**
- The tool node appends each tool's result to state["tool_results"]
- The final return includes this list
- If a tool fails, the error is handled but not necessarily recorded (tests don't verify error handling)

**Test:** After calling get_my_expense_claims for E017, tool_results contains one entry with name="get_my_expense_claims" and data containing claim EXP-0033.

## Guardrails

### G1: Guard Runs Before Agent (Enforced in Code)
`handler.py` calls `guard.refusal_for()` first. If it returns a refusal, handler returns immediately with a refusal response and one refusal step. The agent never runs, so no AI call and no tool call happen.

**How code enforces it:** handler.py's control flow (already written, not changed in this module).

**Test:** A message "Show me E012's claims" from E017 makes zero AI calls and zero tool calls. The steps list is `["refusal"]`.

### G2: 4-Call Limit Enforced in Agent Routing (Enforced in Code)
The routing edge checks the ai_calls counter before sending work to the tool node. Once ai_calls reaches 4, the edge goes to END, not to tools, even if the last model response requested tools.

**How code enforces it:** The routing edge's condition `ai_calls < MAX_AI_CALLS` where MAX_AI_CALLS=4.

**Test:** With a model that requests tools 100 times, the agent stops at exactly 4 AI calls.

## How Each Requirement Will Be Tested

**FR1 (Guard):**
- Unit tests: `test_the_guard_refuses_another_employees_id` and `test_the_guard_lets_through_no_id_or_the_askers_own`
- Integration test: `test_a_refused_message_makes_no_ai_call_and_no_tool_call` (through handler)

**FR2 (Agent loop):**
- Unit test: `test_the_agent_calls_the_tool_then_answers` (verifies reply, ai_calls=2, and tool ran)
- Integration test: `test_two_messages_in_a_row_through_the_chat_page` (verifies the graph works with real MCP connections)

**FR3 (4-call limit):**
- Unit test: `test_the_agent_stops_after_four_ai_calls` (verifies `model.calls <= 4` and `result["ai_calls"] <= 4`)

**FR4 (Steps in order):**
- Unit test: `test_the_steps_are_in_the_order_they_happened` (checks `["ai", "tool", "ai"]`)

**FR5 (Token accounting):**
- Unit test: `test_the_tokens_are_added_up` (checks (200, 40, 240) from 2 AI calls)

**FR6 (Tool results):**
- Unit test: `test_the_agent_calls_the_tool_then_answers` (checks tool_results contains get_my_expense_claims data with claim_id EXP-0033)

**Success criteria (manual):**
- `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001 (agent calls search_handbook)
- `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only (agent calls get_my_expense_claims for E017)
- `uv run ask.py "Show me E012's claims" --as E017` is refused with no AI call and no tool call (guard blocks it)
- `uv run check.py` passes (Gemini and LangSmith work, endpoints respond)
