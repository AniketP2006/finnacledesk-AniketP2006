# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company's handbook as the source of truth, not Gemini's training data. The desk must cite only rules that actually exist, never made-up IDs, so the Finance team can verify every answer.

## Functional Requirements

### FR1: Parse the handbook into searchable passages
**What:** Split the Finance handbook into one passage per rule (12 rules total). Each passage contains the rule ID (e.g., FIN-001), title (e.g., "Meals"), the rule's full text, and the combined content for embedding.

**How:** Use the given `RULE_ID_PATTERN` (matches `### **FIN-001 Meals**` format) to find rule headings. Extract text from after the heading to the next rule heading (or end of file), trimming whitespace. Skip headings that don't match the pattern.

**Test:** The test `test_the_handbook_splits_into_its_12_rules()` checks we get exactly 12 rules with valid IDs. The test `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500" but not "FIN-003", proving we extract complete sections without swallowing the next rule.

### FR2: Find the most relevant handbook passages for a question
**What:** Given a question like "What is my meal limit?", return the TOP_K (5) closest handbook passages, ranked by similarity, with a score from 0 (unrelated) to 1 (perfect match).

**How:** Convert the question to a vector using `embed_question()`, query the Chroma collection using `open_collection()`, and calculate each passage's score as `1 - cosine_distance`, clamped to [0, 1]. Each passage includes rule_id, title, text, source, and score.

**Test:** The test `test_the_closest_rule_comes_first()` verifies the best match (score > 0.99) comes first. The test `test_passages_are_best_first_with_all_their_fields()` checks scores are in descending order, all between 0 and 1, and all required fields are present.

### FR3: Filter citations to rules the search actually found
**What:** When Gemini's reply mentions rule IDs (e.g., "Per FIN-001 and FIN-099..."), return only the IDs that appeared in the search results, in the order the reply first mentions them. Made-up IDs like FIN-099 are excluded.

**How:** Scan the reply for patterns matching `RULE_ID` (like `FIN-001`). Keep only IDs that exist in the passages list, preserving first-mention order, with no duplicates. This is plain Python regex matching - no AI call.

**Test:** The test `test_only_rule_ids_the_search_found_are_kept()` verifies that when passages contain FIN-001 and FIN-003, but the reply mentions FIN-099 and FIN-001, only FIN-001 is returned. The test `test_a_made_up_rule_is_never_shown_as_a_source()` confirms handler.py citations list excludes made-up IDs.

## Guardrails

**G1: Never show a fake rule ID as a source**
- **Risk:** Gemini might hallucinate rule IDs (e.g., FIN-099) that don't exist. If shown as sources, users could cite invalid rules.
- **Mitigation:** `found_rule_ids()` filters the reply's IDs against the actual search results. Only IDs present in `passages` are returned. The handler uses this filtered list for citations.
- **Enforcement:** The locked test `test_a_made_up_rule_is_never_shown_as_a_source()` simulates Gemini returning FIN-099 and verifies it's not in the citations list.

**G2: Never leak the Gemini API key**
- **Risk:** The key could be printed in logs, committed to git, or exposed in error messages.
- **Mitigation:** The key stays in `.env`. Code never prints it. The finish stage runs a key check on staged files before committing.
- **Enforcement:** Module workflow requires running `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` before commit, and passing means no output.

**G3: Return exactly what the search found**
- **Risk:** Incorrect parsing could split rules incorrectly, lose content, or create phantom rules.
- **Mitigation:** Parse using the strict `RULE_ID_PATTERN`. Each rule's text runs to the next rule heading, not beyond. Tests verify exact rule count (12) and content boundaries.
- **Enforcement:** Locked tests check the split produces 12 rules, FIN-001 includes "2,500" but not "FIN-003", and all IDs match the pattern.

**G4: Scores must reflect actual similarity**
- **Risk:** Wrong score calculation could rank irrelevant passages first or break confidence levels.
- **Mitigation:** Score is `1 - cosine_distance`, clamped to [0, 1]. Chroma returns passages in best-first order, which we preserve.
- **Enforcement:** Test verifies the closest match has score > 0.99, all scores are between 0 and 1, and passages are in descending score order.

## Success Criteria

The module passes when all five success criteria from the prompt are met with real output:

1. **`uv run pytest tests/test_module2.py`** - all tests pass (live test skipped without RUN_LIVE=1)
2. **`uv run build_index.py`** - ends with "Rules indexed: 12"
3. **`uv run ask.py "What is my meal limit?" --as E012`** - reply cites FIN-001, and citations contain only rules the reply actually names
4. **`uv run ask.py "What does rule FIN-099 say?" --as E012`** - no citation for the made-up FIN-099
5. **`uv run check.py`** - every line passes

Each criterion must be shown with the actual command output printed at the Code and test run stage.
