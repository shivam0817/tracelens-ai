import os, sqlite3, json
from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager
from urllib.request import Request, urlopen
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sklearn.feature_extraction.text import TfidfVectorizer

app = FastAPI(title="TraceLens AI")
app.add_middleware(CORSMiddleware, allow_origins=["http://127.0.0.1:3000","http://localhost:3000"],
                   allow_methods=["GET","POST"], allow_headers=["Content-Type"])
BOOK = [
 ("Database connection timeout","database sql postgres connection timeout pool exhausted acquire", "Compare pool utilization with active queries and inspect slow queries before tuning limits."),
 ("Memory pressure","memory heap allocation leak out of memory oom growing process", "Compare heap snapshots under a repeatable workload and check retained objects."),
 ("Upstream latency","api upstream gateway delay response latency slow 504 request timeout", "Compare service timings with downstream latency and review request deadlines."),
 ("Missing resource","file missing path not found enoent directory", "Check the configured path and verify the expected file exists in the deployment.")
]
vectorizer=TfidfVectorizer(stop_words="english",ngram_range=(1,2))
vectors=vectorizer.fit_transform(row[1] for row in BOOK)

def diagnose(text):
    scores=(vectors @ vectorizer.transform([text]).T).toarray().ravel()
    if scores.max()<0.12:
        return ("Unclassified","Collect a reproducible example and compare recent changes.","No match","There is not enough evidence to suggest a cause.")
    title,_,advice=BOOK[int(scores.argmax())]
    model=os.getenv("OLLAMA_MODEL")
    if model:
        prompt=f"Explain this tentative diagnosis in two sentences. Do not claim certainty. Runbook: {title}. {advice} Incident data: {text}"
        try:
            data=json.dumps(dict(model=model,prompt=prompt,stream=False)).encode()
            req=Request("http://127.0.0.1:11434/api/generate",data,{"Content-Type":"application/json"})
            with urlopen(req,timeout=30) as response:
                summary=json.load(response)["response"].strip()
            if summary:
                return title,advice,"Local RAG",summary[:1600]
        except (OSError,ValueError,KeyError,AttributeError):
            pass
    return title,advice,"TF-IDF runbook","This is the closest runbook match. Verify it against the incident before making changes."

@contextmanager
def database():
    url=os.getenv("DATABASE_URL")
    schema=Path(__file__).with_name("schema.sql").read_text()
    if url:
        import psycopg
        from psycopg.rows import dict_row
        db=psycopg.connect(url,row_factory=dict_row)
    else:
        db=sqlite3.connect(os.getenv("TRACE_DB","incident.db"))
        db.row_factory=sqlite3.Row
        schema=schema.replace("BIGSERIAL","INTEGER")
    try:
        db.execute(schema)
        yield db,"%s" if url else "?"
        db.commit()
    finally:
        db.close()

class Input(BaseModel):
    text:str=Field(min_length=1,max_length=4000)

@app.post("/analyze")
def analyze(item:Input):
    if not item.text.strip():
        raise HTTPException(422,"Empty incident")
    values=(*diagnose(item.text),datetime.now(timezone.utc).isoformat(timespec="seconds"))
    with database() as (db,p):
        sql="INSERT INTO incidents(category,advice,source,summary,created) VALUES ("+",".join([p]*5)+") RETURNING *"
        return dict(db.execute(sql,values).fetchone())

@app.get("/incidents")
def history():
    with database() as (db,_):
        return [dict(row) for row in db.execute("SELECT * FROM incidents ORDER BY id DESC LIMIT 25").fetchall()]