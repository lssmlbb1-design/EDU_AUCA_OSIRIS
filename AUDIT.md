# EduBot engineering audit and refactoring report

## Stage 1: audit

1. **Telegram owns orchestration.** `bot.py` imports storage, scraping, LLM, Obsidian and Anki directly. This violates dependency inversion and makes every new interface a bot change. Fix: CLI/Telegram become thin providers around `PipelineEngine`.
2. **Gemini is hard-wired.** `ai_client.py` knows the SDK and model globally. Tests and provider changes are difficult. Fix: `LLMProvider`, factory, Gemini/Kimi/OpenRouter/Mock adapters.
3. **No pipeline or typed context.** Lecture summary and Anki are separate ad hoc flows using paths, dictionaries and raw strings. Crashes lose progress. Fix: typed `PipelineContext`, composable stages and atomic checkpoints.
4. **Weak response contracts.** JSON extraction accepts arbitrary shapes; summary accepts plain Markdown. Failures appear late. Fix: Pydantic response schemas validated at the LLM boundary.
5. **Blocking I/O inside async handlers.** PDF reads, Gemini calls, SQLite and Gmail block Telegram's event loop. Fix: async provider API and `asyncio.to_thread` for blocking local libraries.
6. **Unbounded context and memory.** Full lectures and up to 200,000 note characters are concatenated. Large PDFs can exhaust memory or provider limits. Fix: source size limit and context budget now; iterator/chunk map-reduce is the next extension point.
7. **Search is functionally broken.** `note_search.search()` always returns `[]`, while `ask_with_notes()` bypasses relevance and sends nearly everything. Fix separately with indexed chunk retrieval, not global concatenation.
8. **Configuration is global and import-time.** Constants spread environment concerns across business modules. Fix: validated `Settings` injected at composition root, YAML retained for policy.
9. **Path/security gaps.** User paths and vault filenames lack a common containment policy; `.env` and OAuth tokens are project-local. Fix: resolved paths, vault containment, size checks, `SecretStr`, and `.gitignore`.
10. **Output mismatch.** Current Anki output is CSV although the target is `.apkg`; Obsidian notes lack standard frontmatter and graph links. Fix: dedicated writers with templates and atomic file writes.
11. **Broad exception handling.** UI catches `Exception` and leaks raw errors to users; syllabus silently converts AI failures to empty data. Fix: domain errors at boundaries and logged failures.
12. **Data models are inconsistent.** Dataclasses, SQLite rows and dictionaries cross module boundaries. Fix: strict Pydantic domain models.
13. **Hidden correctness bugs.** GPA fuzzy matching can bind the wrong assignment; fake fallback syllabi can influence real reports; timestamps are naive. Fix: explicit identity/mapping, no production fallback, UTC-aware timestamps.
14. **Testing is absent.** Provider, parser, pipeline resume and file creation are unprotected. Fix: deterministic MockLLM and focused async tests.

## Stage 2: improved structure

`models/` owns domain contracts; `parser/`, `llm/providers/`, `obsidian/`, and `anki/` are adapters; `pipeline/` owns orchestration only; `app.py` is the composition root. Existing GPA, syllabus, scraper, Gmail and Telegram features should remain in a `features/` or `providers/telegram/` boundary and migrate incrementally, not be imported by the core pipeline.

## Stage 3: changed files

Added strict models, provider-neutral LLM layer, parsers, six logical stages plus output stage, checkpoint engine, Obsidian writer, `.apkg` builder, validated settings, logging, tests, README and secure ignore rules. The supplied legacy code is not embedded because it arrived as a combined document; copy unchanged grade/Gmail modules beside this core, then adapt `bot.py` to call the engine rather than business modules.

## Stage 4: implementation

All complete new-file code is included in this archive. OCR remains an explicit adapter seam rather than a fake implementation. Chunking currently enforces input/context budgets; production map-reduce chunk summarization should be added when real corpus sizes are known.

## Stage 5: launch

```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
pytest -q
python app.py path/to/material.pdf --subject "Subject"
```
