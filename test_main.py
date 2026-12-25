import os, unittest, tempfile
from unittest.mock import patch
from fastapi.testclient import TestClient
from main import app, diagnose

class TestTrace(unittest.TestCase):
    def test_history(self):
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ,dict(TRACE_DB=d+"/test.db",DATABASE_URL="",OLLAMA_MODEL="")):
            client=TestClient(app)
            row=client.post("/analyze",json={"text":"database connection timeout"}).json()
            self.assertEqual(row["category"],"Database connection timeout")
            self.assertEqual(client.get("/incidents").json(),[row])
            self.assertEqual(client.post("/analyze",json={"text":" "}).status_code,422)
            self.assertEqual(diagnose("heap out of memory")[0],"Memory pressure")
            self.assertEqual(diagnose("unrelated symptom")[2],"No match")

    @patch.dict(os.environ,dict(OLLAMA_MODEL="test"))
    @patch("main.urlopen")
    def test_optional_generation(self,call):
        call.return_value.__enter__.return_value.read.return_value=b'{"response":"Review the heap."}'
        self.assertEqual(diagnose("heap memory leak")[2],"Local RAG")
        call.side_effect=OSError()
        self.assertEqual(diagnose("heap memory leak")[2],"TF-IDF runbook")