from datetime import datetime
from typing import Any

import requests


def send_metrics(server_url: str, metrics: dict[str, Any]) -> dict[str, Any]:
    response = requests.post(
        f"{server_url.rstrip('/')}/api/metrics",
        json=metrics,
        timeout=10,
    )
    response.raise_for_status()
    return response.json()


def fetch_metrics(
    server_url: str, start_time: datetime, end_time: datetime
) -> list[dict[str, Any]]:
    response = requests.get(
        f"{server_url.rstrip('/')}/api/metrics",
        params={
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
        },
        timeout=10,
    )
    response.raise_for_status()
    return response.json()
