# CLAUDE.md — how to resume
- Read PLAN.md and PROGRESS.md; verify by running, not by trusting notes.
- Rebuild everything: `python -m stockdash all` (generate -> validate -> report). Tests: `python -m unittest discover -s tests -v`.
- Data is simulated and must stay labelled so. Never add predictions, buy/sell language or return guarantees. Do not push/publish without the owner's approval.
- Dashboard: `reports/dashboard.html` (self-contained; open in a browser). Its JS maths is checked against pandas by a test.
