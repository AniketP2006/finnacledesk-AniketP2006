# Code Generation Plan - Module 1

## Steps to Implement `call_gemini()`

### Step 1: Create a helper function with retry logic
- [x] Define an inner function `_make_call()` that will be decorated with `@retry`
- [x] Add the `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- [x] Inside `_make_call()`, create the Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

### Step 2: Implement the main function body
- [x] Start timing: `start_time = time.time()`
- [x] Wrap the retry logic in a try-except block to catch `tenacity.RetryError`
- [x] In the try block, call `response = _make_call()`
- [x] Extract the reply text: `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Read token counts from `response.usage_metadata`: `prompt_token_count`, `candidates_token_count`, `total_token_count`
- [x] Build the `usage_metadata` dict with keys `input_tokens`, `output_tokens`, `total_tokens`
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return the complete dictionary with `reply`, `usage_metadata`, and `duration`

### Step 3: Handle retry exhaustion
- [x] In the except block for `tenacity.RetryError`, raise `GeminiAPIError` with a message like "Gemini API unavailable after 3 attempts"
- [x] Ensure the exception provides enough context without exposing the API key or detailed error messages

### Step 4: Verify the implementation
- [x] Remove the `raise NotImplementedError()` line
- [x] Double-check that the `@traceable` decorator line above the function remains unchanged
- [x] Verify no changes to imports, `MODEL_NAME`, or `GeminiAPIError` class
- [x] Confirm the function signature matches the docstring

## Implementation Notes

**Why an inner function:** The `@retry` decorator needs to wrap only the API call itself, while timing must start before retries begin. Using an inner function keeps the timing logic outside the retry scope.

**Token count mapping:** Gemini's `usage_metadata` uses `prompt_token_count` (input), `candidates_token_count` (output), and `total_token_count`. We map these to `input_tokens`, `output_tokens`, and `total_tokens` for consistency with LangSmith's expected format.

**Error handling:** Tenacity raises `RetryError` when all retry attempts fail. We catch this and convert it to `GeminiAPIError` so `handler.py` can provide a friendly message to users.

**Duration measurement:** Starting the timer before calling `_make_call()` ensures we capture the total time including all retry attempts and exponential backoff waits.
