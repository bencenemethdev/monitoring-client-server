import os
import socket
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import psutil


def collect_metrics() -> dict[str, Any]:
    cpu_percent = psutil.cpu_percent(interval=1)
    memory_percent = psutil.virtual_memory().percent
    disk = psutil.disk_usage(Path.home().anchor or os.path.abspath(os.sep))

    return {
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "hostname": socket.gethostname(),
        "cpu_percent": cpu_percent,
        "memory_percent": memory_percent,
        "disk_percent": disk.percent,
        "disk_used_bytes": disk.used,
        "disk_total_bytes": disk.total,
    }
