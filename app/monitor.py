import json
import logging
import os
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import requests
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, generate_latest

CONFIG_PATH = os.getenv("CONFIG_PATH", "config/targets.json")
LOG_FILE = os.getenv("LOG_FILE", "logs/monitor.log")
PORT = int(os.getenv("PORT", "8000"))

TARGET_UP = Gauge(
    "netpulse_target_up",
    "Target availability status (1 = up, 0 = down)",
    ["target", "check_type"],
)
TARGET_LATENCY = Gauge(
    "netpulse_target_latency_seconds",
    "Response time of the last check in seconds",
    ["target", "check_type"],
)
CHECK_FAILURES = Counter(
    "netpulse_check_failures_total",
    "Total number of failed target checks",
    ["target", "check_type"],
)


def setup_logging(log_file=LOG_FILE):
    log_dir = os.path.dirname(log_file)
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s level=%(levelname)s %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler(log_file),
        ],
    )
    return logging.getLogger("netpulse")


def load_config(path=CONFIG_PATH):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def check_http(url, timeout=5):
    start = time.perf_counter()
    try:
        response = requests.get(url, timeout=timeout)
        latency = round(time.perf_counter() - start, 4)
        ok = 200 <= response.status_code < 400
        return ok, latency, f"status={response.status_code}"
    except requests.RequestException as exc:
        latency = round(time.perf_counter() - start, 4)
        return False, latency, f"error={type(exc).__name__}"


def check_dns(host):
    start = time.perf_counter()
    try:
        ip = socket.gethostbyname(host)
        latency = round(time.perf_counter() - start, 4)
        return True, latency, f"resolved_ip={ip}"
    except socket.gaierror as exc:
        latency = round(time.perf_counter() - start, 4)
        return False, latency, f"error={exc}"


def check_tcp(host, port, timeout=3):
    start = time.perf_counter()
    try:
        with socket.create_connection((host, int(port)), timeout=timeout):
            latency = round(time.perf_counter() - start, 4)
            return True, latency, f"port={port} open"
    except OSError as exc:
        latency = round(time.perf_counter() - start, 4)
        return False, latency, f"error={type(exc).__name__}"


def run_check(target):
    check_type = target["type"]
    if check_type == "http":
        return check_http(target["url"], target.get("timeout", 5))
    if check_type == "dns":
        return check_dns(target["host"])
    if check_type == "tcp":
        return check_tcp(target["host"], target["port"], target.get("timeout", 3))
    raise ValueError(f"Unsupported check type: {check_type}")


def poll_targets(config, logger):
    interval = config.get("scrape_interval_seconds", 15)
    targets = config.get("targets", [])

    while True:
        for target in targets:
            name = target["name"]
            check_type = target["type"]
            ok, latency, detail = run_check(target)

            TARGET_UP.labels(target=name, check_type=check_type).set(1 if ok else 0)
            TARGET_LATENCY.labels(target=name, check_type=check_type).set(latency)

            if ok:
                logger.info(
                    "target=%s type=%s status=UP latency=%.4fs %s",
                    name,
                    check_type,
                    latency,
                    detail,
                )
            else:
                CHECK_FAILURES.labels(target=name, check_type=check_type).inc()
                logger.error(
                    "target=%s type=%s status=DOWN latency=%.4fs %s",
                    name,
                    check_type,
                    latency,
                    detail,
                )

        time.sleep(interval)


class MonitorHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            payload = json.dumps({"status": "ok"}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return

        if self.path == "/metrics":
            payload = generate_latest()
            self.send_response(200)
            self.send_header("Content-Type", CONTENT_TYPE_LATEST)
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return

        self.send_response(404)
        self.end_headers()

    def log_message(self, format, *args):
        return


def main():
    logger = setup_logging()
    config = load_config()

    worker = threading.Thread(target=poll_targets, args=(config, logger), daemon=True)
    worker.start()

    server = HTTPServer(("0.0.0.0", PORT), MonitorHandler)
    logger.info("event=server_started port=%d targets=%d", PORT, len(config.get("targets", [])))
    server.serve_forever()


if __name__ == "__main__":
    main()
