import argparse
import json
import logging
import time
from datetime import datetime
from typing import Sequence

import psutil
import requests

from client.api import fetch_metrics, send_metrics
from client.collector import collect_metrics

LOGGER = logging.getLogger("monitorozas.client")
DEFAULT_SERVER_URL = "http://127.0.0.1:8000"


def parse_timestamp(value: str) -> datetime:
    try:
        timestamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise argparse.ArgumentTypeError(
            "ISO 8601 időpontot adj meg, például: 2026-11-27T18:00:00+01:00"
        ) from error
    if timestamp.tzinfo is None or timestamp.utcoffset() is None:
        raise argparse.ArgumentTypeError("Az időpontnak időzónát is tartalmaznia kell.")
    return timestamp


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Számítógép-metrikák küldése és lekérdezése."
    )
    commands = parser.add_subparsers(dest="command", required=True)

    run_parser = commands.add_parser("run", help="Metrikák rendszeres küldése.")
    run_parser.add_argument("--server-url", default=DEFAULT_SERVER_URL)
    run_parser.add_argument(
        "--interval-seconds",
        type=float,
        default=60,
        help="Küldési időköz másodpercben (alapértelmezés: 60).",
    )
    run_parser.add_argument(
        "--once", action="store_true", help="Csak egy mérés küldése."
    )

    query_parser = commands.add_parser("query", help="Korábbi metrikák lekérdezése.")
    query_parser.add_argument("--server-url", default=DEFAULT_SERVER_URL)
    query_parser.add_argument("--start-time", required=True, type=parse_timestamp)
    query_parser.add_argument("--end-time", required=True, type=parse_timestamp)
    return parser


def run_collector(server_url: str, interval_seconds: float, once: bool) -> None:
    if interval_seconds <= 0:
        raise ValueError("Az időköznek nullánál nagyobbnak kell lennie.")

    while True:
        started_at = time.monotonic()
        try:
            result = send_metrics(server_url, collect_metrics())
            LOGGER.info(
                "Metrika elküldve: %s (%s)",
                result["hostname"],
                result["collected_at"],
            )
        except (requests.RequestException, OSError, psutil.Error):
            LOGGER.exception("A metrika gyűjtése vagy elküldése nem sikerült.")
            if once:
                raise

        if once:
            return
        remaining = interval_seconds - (time.monotonic() - started_at)
        if remaining > 0:
            time.sleep(remaining)


def main(argv: Sequence[str] | None = None) -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    args = build_parser().parse_args(argv)

    try:
        if args.command == "run":
            run_collector(args.server_url, args.interval_seconds, args.once)
        else:
            if args.start_time > args.end_time:
                raise ValueError("--start-time nem lehet később, mint --end-time.")
            records = fetch_metrics(args.server_url, args.start_time, args.end_time)
            print(json.dumps(records, ensure_ascii=False, indent=2))
    except (requests.RequestException, OSError, psutil.Error, ValueError) as error:
        LOGGER.error("%s", error)
        return 1
    except KeyboardInterrupt:
        LOGGER.info("A kliens leállt.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
