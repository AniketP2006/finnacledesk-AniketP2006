# Requirements Verification Questions - Module 3b

## Question 1: Staff ID format matching
Should the guard match staff IDs in any format (E012, e012, E-012, e-012), or only the standard format with optional case sensitivity (E012, e012)?

**Options:**
A. Match only E012 or e012 (letter E + 3 digits, case-insensitive) ✓ **Recommended** - simplest and matches the test cases
B. Also match E-012 or e-012 (with dash)
C. Match any pattern starting with E followed by numbers
D. Other (please describe)

**Reason:** The tests show "E012's claims" and "e012's claims", suggesting the standard format without dashes. This keeps the regex simple.

[Answer]: Match the letter E, in capitals or lowercase, followed by exactly 3 or 4 digits, as a whole word. E012 and e012 are both matches. Do not match E-012, IDs with other digit lengths, or IDs embedded in larger words. 

---

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (e.g., "Compare E012's claims with E015's claims"), should the guard refuse it, or only refuse if none of the IDs match the asker's?

**Options:**
A. Refuse if ANY staff ID mentioned is not the asker's ✓ **Recommended** - strictest privacy guard
B. Refuse only if ALL staff IDs mentioned are not the asker's
C. Allow if at least one ID is the asker's
D. Other (please describe)

**Reason:** The guardrail states "a question about another employee's claims is refused", so any mention of another employee should be blocked.

[Answer]: Refuse if ANY staff ID mentioned is not the asker's own. The refusal must use:
- Title: "Only your own claims"
- Reason: "You can only see your own expense claims. Other employees' claims are private."
Do not repeat the other employee's ID. 

---

## Question 3: Partial staff ID matches
Should the guard check for staff IDs within larger words (e.g., "E012ABC" or "THE012")?

**Options:**
A. Match only standalone staff IDs with word boundaries ✓ **Recommended** - avoids false positives
B. Match staff ID pattern anywhere in the text
C. Match only when followed by possessive or specific keywords (like "'s claims")
D. Other (please describe)

**Reason:** Word boundaries prevent false matches while catching the real cases like "E012's" or "E012 claims".

[Answer]: Match only standalone staff IDs using word boundaries. Do not match IDs embedded inside larger words, such as E012ABC or THE012. 

---

## Question 4: Agent loop limit enforcement
Should the agent stop at exactly 4 AI calls (meaning after the 4th call completes) or stop before making a 5th call?

**Options:**
A. Stop after completing the 4th AI call, no 5th call is made ✓ **Recommended** - matches the test expectation
B. Allow up to 4 tool requests, but may need 5 AI calls if the last tool needs a final answer
C. Count only AI calls that request tools toward the limit
D. Other (please describe)

**Reason:** The test checks `model.calls <= 4` and `result["ai_calls"] <= 4`, meaning 4 is the maximum number of AI calls total.

[Answer]: Stop after the 4th AI call has completed. Never make a 5th AI call. The limit applies to every AI call, whether or not it requests a tool. 

---

## Question 5: LangGraph state structure
What fields should the agent's state TypedDict contain?

**Options:**
A. conversation (list of Content), ai_calls (int), steps (list), tool_results (list), usage (dict with tokens) ✓ **Recommended** - matches the return requirements
B. Only conversation and tool_calls
C. Add a "done" flag to signal completion
D. Other (please describe)

[Answer]: Keep the conversation, AI-call counter, steps, tool results, usage/token counts, and reply in the state. Update state only inside graph nodes so the final reply and steps are preserved in order. 

---

## Question 6: Edge routing logic
How should the routing edge decide where to go after the model step?

**Options:**
A. If tool_calls exist AND ai_calls < MAX_AI_CALLS, go to tool step; otherwise END ✓ **Recommended** - enforces the limit and handles both conditions
B. Always go to tool step if tool_calls exist (let the tool step enforce the limit)
C. Go to tool step if tool_calls exist, go to END node otherwise
D. Other (please describe)

**Reason:** The edge must check both conditions: whether tools were requested and whether we've hit the limit.

[Answer]: The model node increments the AI-call count. The routing edge immediately after the model node checks whether the model requested tools and whether fewer than 4 AI calls have been made. If both are true, go to the tool node; otherwise, go to END. After the tool node, always return to the model node. The edge only chooses the next node and does not change state. 

---

## Assumptions

1. **LangGraph version 1.2.16** is correct per pyproject.toml, and I'll check PyPI if there are API issues.

2. **The conversation format** follows Gemini's Content/Part structure as shown in model_tools.py.

3. **Tool results** should be collected across all tool calls for the return value's tool_results list.

4. **Token counting** sums input_tokens, output_tokens, and total_tokens across all AI calls.

5. **The agent returns immediately** when MAX_AI_CALLS is reached, even if the model's last response requested more tools (the reply may be empty in this case).

6. **The guard's refusal message** should be clear and user-friendly, explaining why their request was denied.