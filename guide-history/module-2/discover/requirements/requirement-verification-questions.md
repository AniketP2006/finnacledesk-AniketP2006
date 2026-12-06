# Requirement Verification Questions - Module 2

Please answer each question below. Mark your chosen option and fill in the `[Answer]:` line.

---

## Question 1: Rule text boundaries
When extracting a rule's text, what should be included?

**Options:**
A. Everything from after the heading to the next heading (or end of file), including blank lines  
B. Everything from after the heading to the next heading, with leading/trailing whitespace trimmed  
C. Only the first paragraph after the heading  
D. Other (please describe)

**Recommended:** B - trim whitespace so the text is clean, but keep all content between headings

**Why:** The tests check that FIN-001's text contains "2,500" but not "FIN-003", meaning we need the full section but must stop at the next rule.

[Answer]: **B.** From the end of the rule heading to the next valid rule heading, or to the end of the handbook. Trim leading and trailing whitespace, while preserving all content between those boundaries.
---

## Question 2: Handling malformed or missing rule IDs
If the handbook has a heading that doesn't match the pattern (like "### Notes"), should we:

**Options:**
A. Skip it entirely and only process rules that match the pattern  
B. Include it with a generated ID  
C. Raise an error  
D. Other (please describe)

**Recommended:** A - skip non-matching headings, since `RULE_ID_PATTERN` defines what a rule is

**Why:** The pattern `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` is strict, and the success criteria expect exactly 12 rules.

[Answer]: **A.** Skip headings that do not match the given `RULE_ID_PATTERN`. Do not generate IDs for non-rule headings.
---

## Question 3: Score calculation precision
When converting Chroma's cosine distance to a score, should we:

**Options:**
A. Return exactly `1 - distance` with no rounding  
B. Round to 2 decimal places  
C. Clamp negative values to 0 and values > 1 to 1  
D. Other (please describe)

**Recommended:** C - clamp to [0, 1] range since the test expects "between 0 and 1" and floating-point math can produce tiny overflows

**Why:** The module rules say "kept between 0 and 1" and the test checks `0.0 <= s <= 1.0`.

[Answer]: **C.** Calculate the score as `1 - cosine_distance` and clamp it to the range `[0, 1]`. Do not round it unless required separately.
---

## Question 4: Rule ID extraction order
When extracting rule IDs from the reply, if a rule ID appears multiple times (e.g., "FIN-001... FIN-003... FIN-001 again"), should we:

**Options:**
A. Return each ID only once, in the order of its first mention  
B. Return all mentions including duplicates  
C. Return in sorted order  
D. Other (please describe)

**Recommended:** A - only the first mention matters, no duplicates

**Why:** The docstring says "in the order the reply first names them" and citations shouldn't repeat.

[Answer]: **A.** Return each ID once, in the order it first appears in the reply, and only if that exact, case-sensitive ID appears in the retrieved passages. Use plain Python; do not make an AI call.
---

## Question 5: Passage structure from Chroma
When building the passages list in `search()`, should we include:

**Options:**
A. Only rule_id, title, text, source from metadata, plus the calculated score  
B. Everything from Chroma's metadata plus the score  
C. The full document text as well  
D. Other (please describe)

**Recommended:** A - only what the docstring specifies and what handler.py expects

**Why:** The docstring says "each passage is a dict with rule_id, title, text and source (from the passage's metadata), and score" - exactly these five fields.

[Answer]: **A.** Include exactly these five fields in each passage: `rule_id`, `title`, `text`, `source` (from Chroma metadata), and the calculated `score`.
---

## Question 6: Empty or no results handling
If a search returns no results (Chroma returns empty), should we:

**Options:**
A. Return an empty list  
B. Return a list with a default "no match" passage  
C. Raise an error  
D. Other (please describe)

**Recommended:** A - return an empty list, let the handler decide what to do

**Why:** `handler.py` already checks `if passages:` and handles both cases. Returning empty is clean.

[Answer]: **A.** Return an empty list when Chroma returns no results. If the index has not been built, do not return an empty list or suppress the error; let the existing `open_collection()` raise its clear instruction to run `uv run build_index.py`.
---

## Assumptions

Based on the Module 2 guide and the supplied prompt, these assumptions apply:

1. **Handbook structure:** Each valid rule starts with a heading matching the given `RULE_ID_PATTERN`. Its text runs from the end of that heading to the next valid rule heading, or to the end of the handbook, with leading and trailing whitespace trimmed. Headings without a valid rule ID are skipped.
2. **Chroma configuration:** The existing collection uses cosine distance, as configured in `build_index.py`.
3. **TOP_K:** Use the existing `TOP_K` constant; do not change it.
4. **Rule ID matching:** Match IDs case-sensitively and exactly, using the given rule ID pattern in `handbook_search.py`.
5. **Search ordering:** Return passages best first, in the order Chroma returns them.
6. **Missing index handling:** If the index has not been built, the existing `open_collection()` raises a clear error asking the user to run `uv run build_index.py`; `search()` must not catch or hide this error.
7. **Gemini API key:** The key remains in `.env`. Tests use a fake embedder and do not require a live key.

If any of these assumptions are incorrect, please let me know.
