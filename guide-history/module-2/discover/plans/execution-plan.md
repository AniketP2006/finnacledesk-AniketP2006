# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py`
**Change:** Fill `split_into_rules(text)` function (lines 59-69)

**What it does:** Parse the cleaned handbook markdown into a list of rule dictionaries. Each rule has rule_id, title, text, and full_content.

**Why:** The handbook is a single markdown file with 12 rules. We need to split it into separate passages so each can be embedded and searched independently. The existing code already downloads, cleans, embeds, and stores - we just need to provide the split passages.

### 2. `handbook_search.py`
**Changes:** Fill two functions:
- `search(question)` (lines 48-56)
- `found_rule_ids(reply, passages)` (lines 59-65)

**What they do:** 
- `search()`: Take a question string, convert it to a vector, query Chroma, and return the TOP_K closest passages with scores
- `found_rule_ids()`: Extract rule IDs from Gemini's reply text, filter to only those that appear in the search results

**Why:** These are the core RAG operations. `search()` finds relevant handbook content to give Gemini as context. `found_rule_ids()` prevents fake citations by filtering the reply's IDs against what was actually found.

## Files NOT Changing

- `handler.py` - already has the RAG flow; calls our functions
- `gemini_client.py` - Module 1 is complete
- `main.py`, `ask.py`, `ui/` - server and interface work as-is
- `tests/test_module2.py` - locked test file
- `pyproject.toml` - chromadb pinned at 1.5.9 as required
- Given helpers in both files: download, clean_markdown, embed_passages, build_index, open_collection, embed_question

## Tests to Write

No new test files needed. The locked tests in `tests/test_module2.py` cover all requirements:
- Splitting into 12 rules with correct boundaries
- Search returning best-first with scores 0-1
- Filtering to only found IDs
- End-to-end handler integration

## What We Will NOT Do

- Change the embedding model or Chroma configuration
- Modify the given RULE_ID_PATTERN or TOP_K constant
- Add caching or optimization beyond the requirements
- Change how handler.py structures the prompts or displays results
- Add logging or tracing (the given @traceable decorators handle it)

## Work Units

This is one unit of work:
1. Implement `split_into_rules()` - parse handbook into 12 passages
2. Implement `search()` - query Chroma and return scored passages
3. Implement `found_rule_ids()` - filter reply IDs to actual search results
4. Run all tests and verify success criteria

The three functions are small (10-20 lines each) and have no dependencies between them, so they can be written in one pass.
