# TraceLens AI

A new local debugging demo. Submit an error description, retrieve a relevant troubleshooting note, and review recent results. The four small runbooks cover database timeouts, memory pressure, upstream latency and missing files. A match is a hypothesis, not a measured probability or a confirmed root cause.

## Run in two terminals
Use Python 3.12+ with a fresh virtual environment, Node.js 24 and npm.

**API** — run `python -m pip install -r requirements.txt`, `python -m unittest`, then `python -m uvicorn main:app --host 127.0.0.1 --port 8000`.

**Dashboard** — run `npm install` then `npm run dev`. Open http://127.0.0.1:3000. Edit the root TSX and CSS files, then restart the dev command to regenerate app/. Run npm run build and npm start for a production build.

## Analysis and storage
POST /analyze accepts a JSON object with a text string. Scikit-learn ranks runbooks by TF-IDF similarity. Unknown symptoms return an unclassified result. GET /incidents lists the latest 25 results.

SQLite works by default. Set DATABASE_URL to a dedicated PostgreSQL database to use psycopg and schema.sql instead. The app creates the table on demand.

Optional retrieval-augmented generation uses a running local Ollama instance at 127.0.0.1:11434. Set OLLAMA_MODEL to an installed model name before launching the API. The model receives the incident and retrieved note. Without a model, the UI labels the result as a runbook match. Tests mock generation.

Use synthetic or redacted examples only. Results persist, and generated text could repeat input. This local demo has no user accounts, live production telemetry or automated remediation.

## Project flow

```mermaid
flowchart TD
  A[Error description in Next.js dashboard] --> B[FastAPI]
  B --> C[Rank runbooks with TF-IDF]
  C --> D{Relevant match?}
  D -->|No| E[Return unclassified result]
  D -->|Yes| F[Show runbook or generate explanation with local Ollama]
  E --> G[(SQLite or PostgreSQL incident history)]
  F --> G
  G --> H[Dashboard results]
```
