# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py` (modify)
Fill in the body of the `call_gemini()` function. This is the only application file that changes.

**What changes:**
- Add the `@retry` decorator from tenacity above the function (after the existing `@traceable` decorator) with:
  - `stop_after_attempt(3)` - maximum 3 attempts total
  - `wait_exponential(multiplier=1, min=1, max=4)` - waits of 1 second and 2 seconds between attempts
- Implement the function body to:
  - Start a timer before the first attempt to measure total elapsed time including retry waits
  - Create a Gemini client with the API key from environment variables
  - Call `generate_content()` with the model, message text, and system instruction config
  - Extract the reply text (or empty string if none)
  - Read token counts from `usage_metadata` (prompt_token_count, candidates_token_count, total_token_count)
  - Calculate elapsed time after the successful call
  - Return the dictionary with reply, usage_metadata, and duration
- Wrap the entire operation to catch tenacity's `RetryError` and convert it into `GeminiAPIError` with a short message

**What stays unchanged:**
- All imports at the top
- The `MODEL_NAME` constant
- The `GeminiAPIError` class definition
- The `@traceable` decorator line
- The function signature

## Tests to Run

### 1. Unit tests - `uv run pytest tests/test_module1.py`
Runs 6 tests with a fake Gemini client (the 7th live test is skipped by default):
- `test_it_returns_the_answer` - checks reply text is returned
- `test_it_returns_the_real_token_counts` - validates token counts match the fake API's values
- `test_it_sends_the_question_and_the_instruction` - verifies correct parameters sent to Gemini
- `test_it_reports_how_long_the_call_took` - checks duration is a number >= 0
- `test_a_failure_is_retried` - confirms one failure triggers a retry that succeeds
- `test_it_gives_up_after_three_attempts` - validates exactly 3 attempts before raising error

### 2. CLI test - `uv run ask.py "What is FinnacleDesk?" --as E012`
Makes a real Gemini API call and prints the full response JSON showing reply, steps, and usage with real token counts.

### 3. Integration checks - `uv run check.py`
Runs 7 checks including the Gemini API test to verify the entire system works end-to-end.

### 4. Chat page route test
Test `POST /api/chat` directly to ensure the handler returns reply, steps, and usage when calling through the FastAPI endpoint.

## What We Will Not Do

- **No changes to other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, and `tests/test_module1.py` remain unchanged
- **No new dependencies:** All required libraries are already in `pyproject.toml`
- **No .env modifications:** The API keys are already set up and working
- **No live test running:** The `@pytest.mark.live` test is skipped unless `RUN_LIVE=1` is set
- **No additional features:** Just the core `call_gemini()` function as specified

## Work Estimate

This is one small unit of work: implementing a single function body of approximately 20-30 lines that creates a client, makes an API call, extracts the response data, and handles retries.
