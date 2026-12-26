# University Student Facilitation Center Bot — Offline Package
Agentic AI Systems Engineering | Lab 12 | Python 3.10+ | No internet/API required

## Run
Windows: double-click `run_windows.bat`, or `py -3 app\main.py`
Tests: `py -3 -m unittest discover -s tests -v`
Linux/macOS: `python3 app/main.py` and `python3 -m unittest discover -s tests -v`

No pip installation is required. The baseline uses Python's standard library only.

## Included
- Runnable CLI student facilitation bot.
- Six simulated knowledge documents.
- Baseline lexical RAG with source metadata/citations.
- Agentic RAG with query expansion, evidence check, bounded retry and abstention.
- SQLite working/session memory and consent-controlled user preferences.
- Safe simulated tools: policy retrieval, office routing and mock ticket creation.
- Unit tests, evaluation cases, student engineering log, instructor guide and change cards.

## Important
The knowledge base is synthetic teaching data, not official university policy. The application does not access student records, live portals, email, payment systems or real ticketing. It cannot approve requests or change records.

## Commands in the bot
`:help`, `:remember`, `:memory`, `:forget`, `:baseline`, `:agentic`, `:quit`

Suggested questions:
- How do I add or drop a course?
- I have a deficiency and cannot register.
- How do I request my transcript?
- I failed a course. What should I do?
- What is the scholarship renewal CGPA policy? (should abstain)

This is a transparent teaching baseline, not a production system. Students must inspect, extend, test and defend it.
