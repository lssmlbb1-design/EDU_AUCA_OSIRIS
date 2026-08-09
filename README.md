# EduBot v2 local MVP

Provider-neutral, pipeline-first learning system for Python 3.13. It processes PDF/MD/TXT/DOCX, preserves PDF page provenance, extracts topics with NBLLM, enriches with syllabus context, versions Obsidian notes, builds `.apkg`, updates a bidirectional graph/index, schedules deadlines, calculates GPA and runs quizzes.

## Install
```bash
python3.13 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
pytest -q
```

## CLI
```bash
python app.py process lecture.pdf --subject "Linear Algebra"
# reuse the printed task id to resume the exact job
python app.py process lecture.pdf --subject "Linear Algebra" --task-id UUID
python app.py today
python app.py search "matrix"
python app.py graph
python app.py quiz "Matrix"
python app.py quiz "Matrix" --answers 0,2,1,3,0
python app.py gpa "Linear Algebra" --target A
python app.py email
python telegram_bot.py
```

Put syllabus files in `syllabus_sources/` using PDF, DOCX, Markdown or TXT. The default MockLLM needs no key. For production set LLM and NBLLM providers independently. Gmail uses OAuth desktop credentials. Telegram is a thin adapter; college-channel ingestion is represented by a provider boundary and intentionally requires a real channel/API contract before implementation.

## Architectural choices
Dedup runs after note generation because title and tags do not exist earlier. The Python package is `email_service`, not `email`, to avoid shadowing the standard library. JSON repositories use atomic replacement and in-process locks. Checkpoints persist typed intermediate outputs, not only stage names.

### Validation
The delivered source was compiled recursively with Python and the ZIP integrity was checked. Run `pytest -q` inside the documented Python 3.13 environment after installing requirements.
