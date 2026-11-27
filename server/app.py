from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException, Query, status

from server.database import MetricsStore, default_database_path
from server.models import MetricRecord


def create_app(database_path: Path | None = None) -> FastAPI:
    store = MetricsStore(database_path or default_database_path())

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        store.close()

    app = FastAPI(
        title="Számítógép-monitorozó API",
        description="Metrikák fogadása és lekérdezése TinyDB adattárolóval.",
        version="1.0.0",
        lifespan=lifespan,
    )

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post(
        "/api/metrics",
        response_model=MetricRecord,
        status_code=status.HTTP_201_CREATED,
    )
    def receive_metric(metric: MetricRecord) -> MetricRecord:
        return store.add(metric)

    @app.get("/api/metrics", response_model=list[MetricRecord])
    def get_metrics(
        start_time: datetime | None = Query(
            default=None,
            description="A lekérdezés kezdete ISO 8601 formátumban, időzónával.",
        ),
        end_time: datetime | None = Query(
            default=None,
            description="A lekérdezés vége ISO 8601 formátumban, időzónával.",
        ),
    ) -> list[MetricRecord]:
        if start_time and (start_time.tzinfo is None or start_time.utcoffset() is None):
            raise HTTPException(
                status_code=422, detail="start_time must include a timezone"
            )
        if end_time and (end_time.tzinfo is None or end_time.utcoffset() is None):
            raise HTTPException(
                status_code=422, detail="end_time must include a timezone"
            )
        if start_time and end_time and start_time > end_time:
            raise HTTPException(
                status_code=422, detail="start_time must be earlier than end_time"
            )
        return store.query(start_time, end_time)

    return app


app = create_app()
