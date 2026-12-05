# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate text boundaries: from end of current heading to start of next heading (or end of text)
- [x] Extract and trim the text content for each rule
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with rule_id, title, text, full_content

**Why this order:** We need to find all headings first to know where each rule's text ends. Then we can extract content between boundaries.

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the question vector
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract results: ids, distances, and metadatas from the query response
- [x] For each result, calculate score as `max(0, min(1, 1 - distance))`
- [x] Build passage dicts with rule_id, title, text, source from metadata, plus score
- [x] Return the list of passages (already in best-first order from Chroma)

**Why this order:** We embed the question first, then query Chroma with that vector. Chroma returns results sorted by distance, so we just convert to scores and package as dicts.

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract the set of rule_ids actually found in passages
- [x] Use `RULE_ID.findall(reply)` to find all IDs mentioned in the reply
- [x] Filter to keep only IDs that exist in the found set
- [x] Remove duplicates while preserving first-mention order (use a seen set)
- [x] Return the filtered list

**Why this order:** We need the found set first to filter against. Then we scan the reply linearly to preserve mention order.

### Step 4: Run tests and verify
- [x] Run `uv run pytest tests/test_module2.py` and confirm all tests pass
- [x] Run `uv run build_index.py` and confirm it ends with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no FIN-099 citation
- [x] Run `uv run check.py` and confirm all checks pass

**Why this order:** Unit tests first (fastest feedback), then build the index (needed for integration tests), then end-to-end CLI tests, then final validation check.

## Technical Notes

**Parsing strategy:** The `RULE_ID_PATTERN` regex finds headings. We'll use `match.start()` and `match.end()` to get positions, then slice the text between consecutive matches. The last rule extends to the end of the string.

**Score clamping:** While cosine distance should theoretically be in [0, 2], we clamp `1 - distance` to [0, 1] using `max(0, min(1, value))` to handle any floating-point edge cases.

**ID filtering:** We use a set for O(1) lookup of found IDs, and a list with a seen-set to deduplicate while preserving order. This is more efficient than nested loops for the reply scan.

**Error handling:** We rely on existing error handling - `open_collection()` raises a clear error if the index doesn't exist, and `embed_question()` handles API errors through the Gemini client's retry logic.
