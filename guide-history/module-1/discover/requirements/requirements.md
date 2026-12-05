# Requirements - Module 1: The Gemini Call

## Goal

Implement the `call_gemini()` function so FinnacleDesk can reliably ask questions to Google's Gemini API and report accurate token usage for cost tracking.

## Functional Requirements

### FR1: Make the API call correctly
The function must create a Gemini client using the API key from environment variables, then call `generate_content()` with:
- `model=MODEL_NAME` (the predefined model constant)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the system prompt)

**Test:** `test_it_sends_the_question_and_the_instruction` verifies the model name, message text, and system instruction are passed correctly.

### FR2: Return accurate response data
The function must return a dictionary containing:
- `reply`: the text from Gemini's response, or `""` if no text is present
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, and `total_tokens` read directly from the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`)
- `duration`: total seconds elapsed including all retry attempts and wait periods

**Test:** `test_it_returns_the_answer` checks the reply text, `test_it_returns_the_real_token_counts` verifies the token counts are real values from the API (not estimates), and `test_it_reports_how_long_the_call_took` confirms duration is a number >= 0.

### FR3: Retry on failure with exponential backoff
When the API call fails (any exception), retry up to 3 attempts total with exponential backoff:
- Use tenacity's `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- This gives waits of approximately 1 second, then 2 seconds between the three attempts

**Test:** `test_a_failure_is_retried` verifies a single failure is retried and succeeds on the second attempt.

### FR4: Raise GeminiAPIError after exhausting retries
If all 3 attempts fail, raise `GeminiAPIError` (the custom exception already defined) with a short descriptive message.

**Test:** `test_it_gives_up_after_three_attempts` confirms exactly 3 attempts are made before raising the exception.

## Guardrails

### G1: API key security
The API key must remain in `.env` only. The code must never log, print, or write the key to any file.

**Enforcement:** The key is read once via `os.getenv("GEMINI_API_KEY")`. No logging or printing of the key variable. The final check at Finish stage scans staged files for leaked keys and must report no matching files (not print any secret values).

### G2: Token count integrity
Token counts must come directly from Gemini's `usage_metadata` response. Never estimate or calculate them.

**Enforcement:** Read the three fields directly from `response.usage_metadata` and return them unchanged. The test `test_it_returns_the_real_token_counts` validates this by checking for exact values from the fake API.

### G3: Preserve existing structure
The `@traceable` decorator, imports, `MODEL_NAME`, and `GeminiAPIError` class must remain unchanged so LangSmith tracing continues to work.

**Enforcement:** Only the function body changes. The decorator line, imports, and other definitions stay as given.

## How Requirements Will Be Tested

1. **Unit tests:** Run `uv run pytest tests/test_module1.py` - all 6 tests must pass (the 7th is marked `live` and skipped)
2. **CLI test:** Run `uv run ask.py "What is FinnacleDesk?" --as E012` - must print a reply with real token counts > 0
3. **Integration check:** Run `uv run check.py` - all 7 checks must pass, including the Gemini API test
4. **Key leak check:** Run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files - must report no matching files (empty output, not print secret values)

## Summary

This module delivers one reliable function that talks to Gemini with proper error handling, accurate token tracking, and security. The retry logic handles temporary API issues, the token counts enable cost monitoring, and the duration tracking shows users how long they waited.
