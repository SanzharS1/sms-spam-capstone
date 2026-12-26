# SMS Spam Check — Capstone Project 2026 (SE-2425)

Checks one pasted SMS, shows whether it looks like spam and which words led to the result.
Message text is never stored. For languages the model was not evaluated on, it gives no verdict.

This repository holds the Assignment 2 proof of concept and the first working slice.
Release tag for Assignment 2: `pa2`.

## Run it (Windows, macOS, Linux)

You need Python 3.12 or 3.13 and Node.js 22. Run every command from the repository folder.

```
python -m venv .venv
.venv\Scripts\activate            # Windows
source .venv/bin/activate         # macOS / Linux

pip install -r requirements.txt
python -m ml.poc                  # downloads the data, trains, writes models/ and poc/results/ (1-5 min)
python -m pytest                  # automated tests

cd frontend
npm ci
npm run build
cd ..

python -m uvicorn backend.app.server:app
```

Open http://127.0.0.1:8000 (interface) or http://127.0.0.1:8000/docs (API).

On Windows PowerShell, if `activate` is blocked, use `.venv\Scripts\python -m ...` instead of `python -m ...`.

Expected PoC result on the validation part: F1 0.950, false-positive rate 0.74 %, all criteria `true`.
The test part of the data stays unscored until backlog item PB-13.

Optional:

```
# PostgreSQL instead of the default SQLite file
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/sms

# response time against the running server
python -m poc.measure_http

# browser test (AT-10) against the running server
pip install playwright && playwright install chromium
SMS_URL=http://127.0.0.1:8000 python -m pytest tests/e2e
```

## Folders

| Folder | Content |
| --- | --- |
| `ml/` | data preparation, preprocessing, model, PoC experiment |
| `poc/` | PoC inputs and saved results |
| `backend/` | FastAPI service: contract, routes, history |
| `frontend/` | React + TypeScript interface (EN/RU/KZ) |
| `tests/` | automated tests; comments name the acceptance test (AT-..) |
| `docs/` | requirements, backlog, risk register, evaluation protocol, decisions (ADR), diagrams, AI log |

## Data

[SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection), T. Almeida and
J. Gómez Hidalgo, 2011, DOI 10.24432/C5CC84, licence CC BY 4.0. The file is downloaded, checked
by SHA-256 and not stored in Git.

## Not finished yet

Docker Compose, rate limiting, history deletion, 24-hour retention, final test-set evaluation and
any evaluation for Russian or Kazakh. See `docs/backlog.csv`.
