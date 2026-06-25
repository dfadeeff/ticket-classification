# Ticket Classification Prototype

Rule-based ticket classifier with a FastAPI backend and a React priority board.

## Run it (two terminals)

**Backend** (http://localhost:8000)
```bash
cd backend
python3 -m venv .venv && ./.venv/bin/pip install -r requirements.txt
./.venv/bin/uvicorn main:app --reload --port 8000
```

**Frontend** (http://localhost:5173)
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173 — the board shows the sample tickets grouped P0→P3,
and the "Try a ticket" box classifies anything you paste.

## Tests
```bash
cd backend  && ./.venv/bin/python3 test_classifier.py   # classifier: 8 tickets
cd frontend && npm test                                  # grouping helpers: vitest
```

## Where the logic lives
`backend/classifier.py` — the single `classify()` seam. Swap its body for a
Claude API call to make it AI-driven; the API and UI stay unchanged.