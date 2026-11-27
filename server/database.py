import os
from datetime import datetime, timezone
from pathlib import Path
from threading import RLock

from tinydb import TinyDB

from server.models import MetricRecord


class MetricsStore:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._database = TinyDB(path)
        self._metrics = self._database.table("metrics")
        self._lock = RLock()

    def add(self, metric: MetricRecord) -> MetricRecord:
        stored = metric.model_dump(mode="json")
        with self._lock:
            self._metrics.insert(stored)
        return metric

    def query(
        self,
        start_time: datetime | None = None,
        end_time: datetime | None = None,
    ) -> list[MetricRecord]:
        start_utc = start_time.astimezone(timezone.utc) if start_time else None
        end_utc = end_time.astimezone(timezone.utc) if end_time else None
        with self._lock:
            records = [dict(record) for record in self._metrics.all()]

        metrics = [MetricRecord.model_validate(record) for record in records]
        if start_utc is not None:
            metrics = [
                metric
                for metric in metrics
                if metric.collected_at.astimezone(timezone.utc) >= start_utc
            ]
        if end_utc is not None:
            metrics = [
                metric
                for metric in metrics
                if metric.collected_at.astimezone(timezone.utc) <= end_utc
            ]
        return sorted(metrics, key=lambda metric: metric.collected_at)

    def close(self) -> None:
        self._database.close()


def default_database_path() -> Path:
    configured_path = os.environ.get("METRICS_DB_PATH")
    if configured_path:
        return Path(configured_path)
    project_root = Path(__file__).resolve().parents[1]
    return project_root / "data" / "metrics.json"
