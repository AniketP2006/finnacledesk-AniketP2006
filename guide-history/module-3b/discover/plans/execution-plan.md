# Execution Plan - Module 3b: Guard and Agent

## Files to Add or Change

### guard.py (change)
Fill in `refusal_for(text, asker_id)`:
- Use regex `\b[Ee]\d{3,4}\b` to find all staff IDs in the text
- Compare each found ID to asker_id (case-insensitive)
- If any ID doesn't match, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- Otherwise return None

**Why this order:** The guard is simpler than the agent, so implementing it first lets us test the guard independently before building the agent.

### agent.py (change)
Fill in `answer(session, text, asker_id)`:

1. **Import statements:** 
   - Import `call_model`, `list_tools`, `call_tool` (re-exported from mcp_runtime), `tool_reply`, `ai_step`, `tool_step` from model_tools
   - Import TypedDict from typing
   - Import StateGraph, END from langgraph.graph
   - Import types from google.genai
   - Import time for timing tool calls

2. **Define AgentState TypedDict:** 
   - conversation: list (of types.Content objects)
   - ai_calls: int
   - steps: list (of step dicts)
   - tool_results: list (of {"name": str, "data": Any} dicts)
   - reply: str
   - usage: dict (with input_tokens, output_tokens, total_tokens as ints)

3. **Model node function:** `async def model_node(state: AgentState) -> AgentState`:
   - Get tools with `await list_tools(session)`
   - Call `await call_model(state["conversation"], tools)` - returns dict with content, text, tool_calls, usage_metadata, seconds
   - Append result["content"] (the complete Content object with all parts including FunctionCall) to conversation
   - Increment ai_calls by 1
   - Add `ai_step(state["ai_calls"], result)` to steps (note: ai_calls already incremented)
   - If result["text"] is not empty, store it in reply
   - Add result["usage_metadata"] tokens to usage totals (input_tokens, output_tokens, total_tokens)
   - Return updated state dict

4. **Tool node function:** `async def tool_node(state: AgentState) -> AgentState`:
   - Get the last Content in conversation (the model's response with tool_calls)
   - Extract tool_calls from result dict stored when model_node ran (access via state or re-extract from last Content)
   - For each tool_call in the list:
     - Start timing with `time.time()`
     - Try calling `await call_tool(session, call.name, call.args, asker_id)`
     - Catch any exception and store it as the result (tool failures are passed back to model using tool_reply)
     - End timing
     - Add (call, result_or_exception) to calls_and_results list
     - Add `tool_step(call.name, result_or_exception, seconds)` to steps
     - Add {"name": call.name, "data": result_or_exception} to tool_results
   - After all tools complete, append `tool_reply(calls_and_results)` to conversation (this passes errors back to model)
   - Return updated state dict

5. **Routing function:** `def should_continue(state: AgentState) -> str`:
   - Check if state["ai_calls"] < MAX_AI_CALLS
   - Get the last Content in conversation
   - Check if it has any parts with function_call (indicating tool requests)
   - If both conditions true (has tool_calls AND under limit), return "tools"
   - Otherwise return "end"

6. **Build and compile the graph:**
   - Create StateGraph(AgentState)
   - Add node "model" with model_node function
   - Add node "tools" with tool_node function
   - Set entry point to "model"
   - Add conditional edge from "model" using should_continue routing: returns "tools" or "end"
   - Map "tools" to "tools" node, "end" to END
   - Add edge from "tools" back to "model"
   - Compile the graph once

7. **Initialize state and invoke:**
   - Create initial state dict with:
     - conversation: [types.Content(role="user", parts=[types.Part(text=text)])]
     - ai_calls: 0
     - steps: []
     - tool_results: []
     - reply: ""
     - usage: {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
   - Invoke the compiled graph with `await graph.ainvoke(initial_state)`
   - Extract reply, steps, ai_calls, tool_results, and usage from final state
   - Return dict with these fields: reply, steps, ai_calls, input_tokens, output_tokens, total_tokens, tool_results

**Why this order:** Building the state and nodes first, then the routing logic, then the graph structure keeps the complexity manageable. Each piece can be reasoned about independently.

**Key corrections made:**
- Verified all helpers are async (list_tools, call_model, call_tool)
- tool_reply is synchronous and returns types.Content
- ai_step and tool_step are synchronous and return dicts
- Tool failures must be caught and passed to tool_reply as exceptions (not building separate error recovery)
- Must preserve complete Content objects including FunctionCall parts in conversation
- LangGraph imports are from langgraph.graph (StateGraph, END)
- Conditional edges map return values to node names or END

## Tests to Write

No new test files needed. The locked test file `tests/test_module3b.py` already covers all requirements:
- Guard tests: refuse other IDs, allow own ID or no ID
- Agent tests: tool calling, step ordering, token summing, 4-call limit
- Integration test: two messages through the chat page route

**Testing approach:**
1. Run `uv run pytest tests/test_module3b.py` after implementing guard.py to verify guard tests pass
2. Run the same after implementing agent.py to verify all tests pass
3. Run the manual success criteria with ask.py commands
4. Run `uv run check.py` to verify the whole system works

## What We Will Not Do

**Not in scope for this module:**
- Conversation memory across messages (the full build has this)
- Asking the user clarifying questions (the full build has this)
- YAML allow-list for specific employee pairs who can see each other's claims (the full build has this)
- Error recovery if a tool fails (nice to have, but tests don't require it)
- Streaming responses (the existing code doesn't stream)
- Caching the compiled graph (optional optimization, doesn't affect correctness)

**Why these are excluded:** The module instructions say "Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module."
