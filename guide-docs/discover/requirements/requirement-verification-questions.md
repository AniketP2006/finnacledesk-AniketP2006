# Requirement Verification Questions - Module 1

## Question 1: Which exceptions should trigger a retry?

The function needs to retry when Gemini is busy or temporarily unavailable, but some errors (like invalid API key) shouldn't be retried.

**Options:**
- A) Retry on all exceptions from the Gemini API
- B) Retry only on specific error codes (503, 429, connection timeouts)
- C) Retry on any exception, let tenacity handle it uniformly
- D) Other (please describe)

**Recommended:** C - Retry on any exception, let tenacity handle it uniformly

**Why:** The tests use a fake client that raises generic `RuntimeError`, suggesting we should retry broadly. Real network issues and rate limits will all benefit from retry. After 3 attempts, we raise `GeminiAPIError` regardless of the underlying cause.

[Answer]: C) Retry on any exception from the Gemini call, letting Tenacity handle retries uniformly. Make at most 3 attempts in total, with waits of 1 second and then 2 seconds between attempts. After the third failed attempt, raise GeminiAPIError with a short message. Read token counts directly from Gemini's response usage_metadata; never estimate them. Do not log or expose the API key or settings.
---

## Question 2: What should the duration field measure?

The function returns a `duration` in seconds. Should this include retry wait times, or only the actual API call time?

**Options:**
- A) Total elapsed time including all retries and wait periods
- B) Only the successful API call duration, excluding retries
- C) Sum of all API call attempts (excluding waits between them)
- D) Other (please describe)

**Recommended:** A - Total elapsed time including all retries and wait periods

**Why:** From a service desk perspective, users care about total response time. This also matches how the tests check for `duration >= 0` without mocking time, and `handler.py` shows "seconds" to represent the full AI step time.

[Answer]: A) Measure total elapsed time, including all API attempts and retry waits. Start timing before the first attempt so the duration covers the complete operation.
---

## Question 3: What if Gemini returns no text in the response?

Sometimes an API might return a valid response but with empty or missing text content.

**Options:**
- A) Return an empty string "" as the reply
- B) Raise an exception and let it retry
- C) Return a default message like "No response received"
- D) Other (please describe)

**Recommended:** A - Return an empty string "" as the reply

**Why:** The docstring specifies `reply: the answer's text ("" if there is none)`, and the tests don't cover this edge case, so we should follow the docstring's explicit guidance.

[Answer]: A) Return an empty string ("") if Gemini returns no text.
---

## Question 4: Should the retry wait times be exactly 1, 2, 4 seconds or flexible?

Tenacity's `wait_exponential` can be configured with different parameters.

**Options:**
- A) Use `wait_exponential(multiplier=1, min=1, max=4)` for waits of 1s, 2s, 4s
- B) Use `wait_exponential(multiplier=1, min=1, max=10)` for more flexibility
- C) Use fixed wait times with `wait_fixed(2)`
- D) Other (please describe)

**Recommended:** A - Use `wait_exponential(multiplier=1, min=1, max=4)` for waits of 1s, 2s, 4s

**Why:** The module prompt explicitly suggests "multiplier=1, min=1, max=4", which gives exponential backoff (2^0=1s, 2^1=2s, 2^2=4s) that's reasonable for temporary API overload.

[Answer]: A) Use wait_exponential(multiplier=1, min=1, max=4) with stop_after_attempt(3). This gives waits of 1 second and 2 seconds between the three total attempts. Map usage_metadata.prompt_token_count to input_tokens, candidates_token_count to output_tokens, and total_token_count to total_tokens. Never estimate token counts. Keep the existing @traceable decorator unchanged, and do not log or expose the API key or settings.
---

## Assumptions

Based on the module prompt, test file, and existing code, I'm making these assumptions:

1. **Token counting is reliable:** The Gemini API's `usage_metadata` always contains accurate `prompt_token_count`, `candidates_token_count`, and `total_token_count` fields that we can read directly.

2. **Single message mode:** Module 1 handles only one message at a time (no conversation history), so `contents=message_text` is sufficient.

3. **Text-only responses:** We're only extracting `response.text` for the reply, not handling structured outputs or multi-part responses.

4. **The @traceable decorator doesn't interfere:** The existing `@traceable` decorator will work correctly with our retry logic and will capture the token counts from the returned dictionary's `usage_metadata` field.

5. **Timing precision:** Python's `time.time()` is sufficient for measuring duration in seconds with reasonable precision.

Please review the questions and provide your answers, or confirm if you'd like me to proceed with the recommended options.

6. **Final retry error:** Convert Tenacity's final `RetryError` into `GeminiAPIError` with a short message after the third failed attempt.
