"""DataSage AI — End-to-end backend test suite.

Covers: auth (signup/login/me/401), datasets (upload, list, get, delete,
type rejection), full analysis pipeline (kpis/insights/charts/anomalies/forecast),
PDF report export, chat send + history, and SSE chat stream.
"""
import io
import os
import time
import uuid
import json
import csv
import random
from datetime import datetime, timedelta

import pytest
import requests

BASE_URL = os.environ.get("REACT_APP_BACKEND_URL", "https://analytics-autopilot-7.preview.emergentagent.com").rstrip("/")
API = f"{BASE_URL}/api"

# ---------- helpers ----------

def _new_email():
    return f"TEST_{uuid.uuid4().hex[:10]}@example.com"


def _build_csv_bytes(n_rows: int = 150) -> bytes:
    """Build a CSV with: date (daily), category, sales (numeric), units (numeric)."""
    random.seed(7)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["date", "category", "sales", "units"])
    start = datetime(2024, 1, 1)
    cats = ["A", "B", "C"]
    for i in range(n_rows):
        d = start + timedelta(days=i)
        cat = cats[i % 3]
        base = 100 + i * 0.8 + random.gauss(0, 10)
        # introduce a couple of outliers
        if i in (37, 112):
            base += 400
        sales = round(max(0.0, base), 2)
        units = max(1, int(sales / 8 + random.gauss(0, 2)))
        w.writerow([d.strftime("%Y-%m-%d"), cat, sales, units])
    return buf.getvalue().encode()


# ---------- fixtures ----------

@pytest.fixture(scope="session")
def api():
    s = requests.Session()
    s.headers.update({"Accept": "application/json"})
    return s


@pytest.fixture(scope="session")
def auth(api):
    """Sign up a fresh user for this run; return (token, user, email)."""
    email = _new_email()
    pw = "test123"
    r = api.post(f"{API}/auth/signup", json={"email": email, "password": pw, "name": "Tester"})
    assert r.status_code == 200, f"signup failed: {r.status_code} {r.text}"
    data = r.json()
    assert "token" in data and "user" in data
    assert data["user"]["email"] == email.lower()
    return {"token": data["token"], "user": data["user"], "email": email, "password": pw}


@pytest.fixture(scope="session")
def auth_headers(auth):
    return {"Authorization": f"Bearer {auth['token']}"}


@pytest.fixture(scope="session")
def uploaded_dataset(api, auth_headers):
    """Upload a CSV once for the session; yield dataset id."""
    files = {"file": ("ds_test.csv", _build_csv_bytes(150), "text/csv")}
    r = api.post(f"{API}/datasets/upload", files=files, headers=auth_headers)
    assert r.status_code == 200, f"upload failed: {r.status_code} {r.text}"
    j = r.json()
    assert j["rows"] == 150
    assert j["columns"] == 4
    assert j["file_type"] == "csv"
    ds_id = j["id"]
    yield ds_id
    # cleanup
    try:
        api.delete(f"{API}/datasets/{ds_id}", headers=auth_headers)
    except Exception:
        pass


# ---------- Health ----------

class TestHealth:
    def test_health(self, api):
        r = api.get(f"{API}/health")
        assert r.status_code == 200
        assert r.json().get("ok") is True

    def test_root(self, api):
        r = api.get(f"{API}/")
        assert r.status_code == 200
        body = r.json()
        assert body.get("service") == "DataSage AI"


# ---------- Auth ----------

class TestAuth:
    def test_signup_returns_token_and_user(self, auth):
        assert isinstance(auth["token"], str) and len(auth["token"]) > 20
        assert auth["user"]["email"] == auth["email"].lower()

    def test_signup_duplicate(self, api, auth):
        r = api.post(f"{API}/auth/signup", json={"email": auth["email"], "password": "another123"})
        assert r.status_code == 400

    def test_login_success(self, api, auth):
        r = api.post(f"{API}/auth/login", json={"email": auth["email"], "password": auth["password"]})
        assert r.status_code == 200
        assert "token" in r.json()
        assert r.json()["user"]["email"] == auth["email"].lower()

    def test_login_bad_password(self, api, auth):
        r = api.post(f"{API}/auth/login", json={"email": auth["email"], "password": "wrongpw"})
        assert r.status_code == 401

    def test_me_protected(self, api, auth_headers, auth):
        r = api.get(f"{API}/auth/me", headers=auth_headers)
        assert r.status_code == 200
        assert r.json()["email"] == auth["email"].lower()

    def test_me_no_token(self, api):
        r = api.get(f"{API}/auth/me")
        assert r.status_code == 401

    def test_me_bad_token(self, api):
        r = api.get(f"{API}/auth/me", headers={"Authorization": "Bearer not-a-valid-token"})
        assert r.status_code == 401


# ---------- Datasets ----------

class TestDatasets:
    def test_upload_csv(self, uploaded_dataset):
        assert uploaded_dataset  # signals upload succeeded

    def test_reject_unsupported_type(self, api, auth_headers):
        files = {"file": ("bad.txt", b"hello world", "text/plain")}
        r = api.post(f"{API}/datasets/upload", files=files, headers=auth_headers)
        assert r.status_code == 400

    def test_upload_requires_auth(self, api):
        files = {"file": ("a.csv", _build_csv_bytes(10), "text/csv")}
        r = api.post(f"{API}/datasets/upload", files=files)
        assert r.status_code == 401

    def test_list_datasets(self, api, auth_headers, uploaded_dataset):
        r = api.get(f"{API}/datasets", headers=auth_headers)
        assert r.status_code == 200
        ids = [d["id"] for d in r.json()]
        assert uploaded_dataset in ids

    def test_get_dataset(self, api, auth_headers, uploaded_dataset):
        r = api.get(f"{API}/datasets/{uploaded_dataset}", headers=auth_headers)
        assert r.status_code == 200
        d = r.json()
        assert d["id"] == uploaded_dataset
        assert "column_names" in d and "column_types" in d
        assert set(d["column_names"]) >= {"date", "category", "sales", "units"}

    def test_get_dataset_404(self, api, auth_headers):
        r = api.get(f"{API}/datasets/{uuid.uuid4()}", headers=auth_headers)
        assert r.status_code == 404


# ---------- Analysis pipeline ----------

class TestAnalysis:
    def test_full_analysis(self, api, auth_headers, uploaded_dataset):
        # AI pipeline may take 10-30s
        r = api.get(f"{API}/datasets/{uploaded_dataset}/analysis", headers=auth_headers, timeout=120)
        assert r.status_code == 200, f"analysis failed: {r.status_code} {r.text[:500]}"
        data = r.json()
        # required top-level keys
        for k in ["dataset", "overview", "cleaning", "insights", "charts",
                  "anomalies", "forecast", "executive_summary", "kpis"]:
            assert k in data, f"missing key {k}"
        # KPIs >= 1
        assert isinstance(data["kpis"], list) and len(data["kpis"]) >= 1
        # insights >=1
        assert isinstance(data["insights"], list) and len(data["insights"]) >= 1
        # charts >=2
        assert isinstance(data["charts"], list) and len(data["charts"]) >= 2
        # exec summary non-empty string
        assert isinstance(data["executive_summary"], str) and len(data["executive_summary"]) > 10
        # forecast should activate (has a date col + numeric col)
        fc = data["forecast"]
        assert fc is not None
        # anomalies structure
        assert "anomalies" in data and data["anomalies"] is not None


# ---------- PDF ----------

class TestPDF:
    def test_pdf_export(self, api, auth_headers, uploaded_dataset):
        r = api.get(f"{API}/datasets/{uploaded_dataset}/report.pdf",
                    headers=auth_headers, timeout=120)
        assert r.status_code == 200
        assert r.headers.get("content-type", "").startswith("application/pdf")
        assert r.content[:4] == b"%PDF", f"first bytes: {r.content[:8]!r}"
        assert len(r.content) > 1000


# ---------- Chat ----------

class TestChat:
    def test_chat_send_and_history(self, api, auth_headers, uploaded_dataset):
        msg = "What are the top trends in sales over time? Reply briefly."
        r = api.post(
            f"{API}/datasets/{uploaded_dataset}/chat",
            headers=auth_headers, json={"message": msg}, timeout=120,
        )
        assert r.status_code == 200, r.text[:400]
        rj = r.json()
        assert rj["role"] == "assistant"
        assert isinstance(rj["content"], str) and len(rj["content"]) > 0

        h = api.get(f"{API}/datasets/{uploaded_dataset}/chat-history",
                    headers=auth_headers).json()
        roles = [m["role"] for m in h]
        assert "user" in roles and "assistant" in roles
        assert any(m["content"] == msg for m in h)

    def test_chat_stream_sse(self, api, auth, uploaded_dataset):
        url = f"{API}/datasets/{uploaded_dataset}/chat/stream"
        params = {"token": auth["token"], "message": "Summarize the dataset in one sentence."}
        with requests.get(url, params=params, stream=True, timeout=120) as r:
            assert r.status_code == 200
            ct = r.headers.get("content-type", "")
            assert "text/event-stream" in ct
            saw_chunk = False
            saw_done = False
            for raw in r.iter_lines(decode_unicode=True):
                if not raw:
                    continue
                if raw.startswith("data: "):
                    payload = raw[len("data: "):]
                    try:
                        obj = json.loads(payload)
                    except Exception:
                        continue
                    if "chunk" in obj:
                        saw_chunk = True
                    if obj.get("done"):
                        saw_done = True
                        break
            assert saw_chunk, "no data chunks received"
            assert saw_done, "stream did not end with done:true"


# ---------- Delete ----------

class TestDelete:
    def test_delete_dataset(self, api, auth_headers):
        # upload a throwaway, then delete it
        files = {"file": ("rm_me.csv", _build_csv_bytes(20), "text/csv")}
        up = api.post(f"{API}/datasets/upload", files=files, headers=auth_headers)
        assert up.status_code == 200
        ds_id = up.json()["id"]
        d = api.delete(f"{API}/datasets/{ds_id}", headers=auth_headers)
        assert d.status_code == 200
        assert d.json().get("ok") is True
        # confirm 404 after
        g = api.get(f"{API}/datasets/{ds_id}", headers=auth_headers)
        assert g.status_code == 404
