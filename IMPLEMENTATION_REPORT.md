# EduBot v2 implementation report

Implemented syllabus loading/parsing/caching/service, daily schedule/deadlines, NBLLM topic extraction and merge notes, typed provenance, deduplication, version archives, bidirectional graph, note index/search, exam-priority cards, quiz generation/checking/history, GPA calculation, Gmail adapter, Telegram thin adapter, grade/channel provider boundaries, expanded checkpoints and focused tests.

Two deliberate corrections to the supplied plan: dedup is after note generation because it requires title/tags; the mail package is named `email_service` because `email/` would shadow Python's standard library and break MIME imports.

College-channel monitoring and real grade scraping are external integrations with unknown API/auth contracts. They are clean provider seams rather than brittle scraping code or fake implementations. OCR remains a provider seam for the same reason.

Pipeline YAML is now executable policy, not decorative configuration. OpenAI-compatible providers no longer force object-only response mode because topic/card contracts are JSON arrays. Telegram exposes the planned local commands while explicitly refusing to fake missing scraper/channel contracts.
