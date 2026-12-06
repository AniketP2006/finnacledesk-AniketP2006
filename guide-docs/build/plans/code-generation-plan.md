# Code Generation Plan - Module 3b: Guard and Agent

## Implementation Steps

### Part 1: Guard Implementation (guard.py)

- [x] **Step 1.1:** Add import for `re` module at the top of guard.py
- [x] **Step 1.2:** Implement staff ID pattern matching in `refusal_for()`
  - Define regex pattern `\b[Ee]\d{3,4}\b` to match staff IDs
  - Use `re.findall()` to extract all staff IDs from text
- [x] **Step 1.3:** Implement case-insensitive comparison logic
  - Convert both found IDs and asker_id to uppercase for comparison
  - Check if any found ID doesn't match asker_id
- [x] **Step 1.4:** Return appropriate response
  - If mismatch found: return dict with title and reason as specified
  - Otherwise: return None
- [x] **Step 1.5:** Test guard implementation
  - Waiting for student to run tests and provide output

### Part 2: Agent Implementation (agent.py)

- [x] **Step 2.1:** Add all required imports
  - From model_tools: call_model, list_tools, call_tool, tool_reply, ai_step, tool_step
  - From typing: TypedDict
  - From langgraph.graph: StateGraph, END
  - From google.genai: types
  - Standard library: time

- [x] **Step 2.2:** Define AgentState TypedDict
  - conversation: list
  - ai_calls: int
  - steps: list
  - tool_results: list
  - reply: str
  - usage: dict

- [x] **Step 2.3:** Implement the answer() function signature
  - Accept session, text, asker_id parameters
  - Make it async

- [x] **Step 2.4:** Define model_node inside answer()
  - Signature: `async def model_node(state: AgentState) -> AgentState`
  - Get tools list with `await list_tools(session)`
  - Call model with `await call_model(state["conversation"], tools)`
  - Create new state dict updating: conversation (append result["content"]), ai_calls (+1), steps (append ai_step), reply (if text present), usage (sum tokens)
  - Return updated state dict

- [x] **Step 2.5:** Define tool_node inside answer()
  - Signature: `async def tool_node(state: AgentState) -> AgentState`
  - Extract tool_calls from last Content in conversation
  - Loop through each tool_call:
    - Start timer
    - Try calling tool, catch exceptions
    - End timer
    - Collect (call, result_or_exception) pairs
    - Add tool_step to steps
    - Add tool result to tool_results
  - Append tool_reply(calls_and_results) to conversation
  - Return updated state dict

- [x] **Step 2.6:** Define should_continue routing function inside answer()
  - Signature: `def should_continue(state: AgentState) -> str`
  - Check ai_calls < MAX_AI_CALLS
  - Check last Content in conversation for function_call parts
  - Return "tools" if both conditions met, else "end"

- [x] **Step 2.7:** Build the StateGraph
  - Create graph = StateGraph(AgentState)
  - Add "model" node with model_node
  - Add "tools" node with tool_node
  - Set entry point to "model"
  - Add conditional edge from "model" with should_continue and mapping
  - Add edge from "tools" to "model"

- [x] **Step 2.8:** Compile and invoke the graph
  - Compile: compiled_graph = graph.compile()
  - Create initial state with user message
  - Invoke: final_state = await compiled_graph.ainvoke(initial_state)
  - Extract and return required fields

- [x] **Step 2.9:** Test agent implementation
  - All agent tests passed

- [x] **Step 2.10:** Test full integration
  - All 12 tests passed in 25.72s

### Part 3: Manual Testing and Validation

- [x] **Step 3.1:** Test handbook search with guard
  - Run `uv run ask.py "What is my meal limit?" --as E012`
  - Verify output cites FIN-001
  - **PASS:** Output cites FIN-001 with meal limits by grade

- [x] **Step 3.2:** Test expense claims retrieval
  - Run `uv run ask.py "What is the status of my last claim?" --as E017`
  - Verify output mentions EXP-0033 only
  - **PASS:** Output mentions "Your last claim (EXP-0033)" with status pending

- [x] **Step 3.3:** Test guard refusal
  - Run `uv run ask.py "Show me E012's claims" --as E017`
  - Verify request is refused
  - Verify steps show no AI call and no tool call
  - **PASS:** Refused with "Only your own claims", steps show only ["refusal"], log confirms "Refused before any AI call"

- [x] **Step 3.4:** Run full system check
  - Run `uv run check.py`
  - Verify all checks pass
  - **PASS:** 8/8 checks passed

## Notes

- **Closures for scoping:** Define model_node, tool_node, and should_continue inside answer() so they can access session and asker_id without passing them through state
- **State updates:** Always return a new dict with updated values; don't modify state in place
- **Tool call extraction:** From last Content, iterate parts and collect those with function_call attribute
- **Error handling:** Use try/except around call_tool, store Exception objects in results list
- **Token summing:** Add each call's usage_metadata values to running totals in state["usage"]
