"""변환 서버 API 스모크 테스트 (mago-3d-tiler·Java 없이 실행)."""
import json
import uuid

from app import config


def _write_status(job_id: str, payload: dict) -> None:
    job_dir = config.OUTPUT_DIR / job_id
    job_dir.mkdir(parents=True, exist_ok=True)
    (job_dir / "status.json").write_text(json.dumps(payload), encoding="utf-8")


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json() == {"status": "ok"}


def test_root_lists_endpoints_and_cors(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert "convert" in resp.get_json()["endpoints"]
    assert resp.headers["Access-Control-Allow-Origin"] == "*"


def test_unknown_job_status_returns_404(client):
    resp = client.get(f"/api/jobs/{uuid.uuid4().hex}/status")
    assert resp.status_code == 404


def test_job_status_reads_status_file(client):
    job_id = uuid.uuid4().hex
    _write_status(job_id, {"job_id": job_id, "status": "running", "progress": 40})
    resp = client.get(f"/api/jobs/{job_id}/status")
    assert resp.status_code == 200
    assert resp.get_json()["progress"] == 40


def test_sse_stream_ends_when_job_completed(client):
    job_id = uuid.uuid4().hex
    _write_status(job_id, {"job_id": job_id, "status": "completed", "progress": 100})
    resp = client.get(f"/api/jobs/{job_id}/events")
    assert resp.mimetype == "text/event-stream"
    body = resp.get_data(as_text=True)
    assert body.startswith("event: status")
    assert '"completed"' in body


def test_sse_stream_reports_unknown_job(client):
    resp = client.get(f"/api/jobs/{uuid.uuid4().hex}/events")
    assert "event: error" in resp.get_data(as_text=True)


def test_convert_without_files_is_rejected(client):
    resp = client.post("/api/convert", data={})
    assert resp.status_code >= 400
