from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient

from server.app import create_app


def metric_payload(collected_at: datetime) -> dict[str, object]:
    return {
        "collected_at": collected_at.isoformat(),
        "hostname": "test-pc",
        "cpu_percent": 12.5,
        "memory_percent": 48.0,
        "disk_percent": 67.2,
        "disk_used_bytes": 672,
        "disk_total_bytes": 1000,
    }


def test_post_and_filter_metrics_by_time(tmp_path) -> None:
    app = create_app(tmp_path / "metrics.json")
    now = datetime.now(timezone.utc)
    with TestClient(app) as client:
        first = client.post("/api/metrics", json=metric_payload(now - timedelta(hours=2)))
        second = client.post("/api/metrics", json=metric_payload(now))

        assert first.status_code == 201
        assert second.status_code == 201
        response = client.get(
            "/api/metrics",
            params={
                "start_time": (now - timedelta(minutes=1)).isoformat(),
                "end_time": (now + timedelta(minutes=1)).isoformat(),
            },
        )

    assert response.status_code == 200
    records = response.json()
    assert len(records) == 1
    assert records[0]["hostname"] == "test-pc"
    assert records[0]["cpu_percent"] == 12.5


def test_rejects_reversed_time_range(tmp_path) -> None:
    app = create_app(tmp_path / "metrics.json")
    with TestClient(app) as client:
        response = client.get(
            "/api/metrics",
            params={
                "start_time": "2026-11-27T12:00:00+00:00",
                "end_time": "2026-11-27T11:00:00+00:00",
            },
        )

    assert response.status_code == 422


def test_rejects_metric_without_timezone(tmp_path) -> None:
    app = create_app(tmp_path / "metrics.json")
    payload = metric_payload(datetime(2026, 11, 27, 12, 0, 0))
    with TestClient(app) as client:
        response = client.post("/api/metrics", json=payload)

    assert response.status_code == 422
