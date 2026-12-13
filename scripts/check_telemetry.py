"""Kiểm bằng chứng STREAM và các chuỗi dùng trong dashboard Topic 08."""
import base64
import json
import math
import re
import sys
import time
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from lab_security import compose_config

PORTS = {"ethernet-1/1", "ethernet-1/2"}
METRICS = {"srl_interface_oper_state"} | {
    f"srl_interface_statistics_{direction}_{unit}"
    for direction in ("in", "out") for unit in ("octets", "packets")
}
GRAFANA_API = "http://localhost:3000/api/datasources/proxy/uid/prometheus/api/v1/query"
PROMETHEUS = "http://localhost:9090"


def has_counter(update):
    parent = "interface[name=ethernet-1/1]/statistics"
    path = update["Path"].lstrip("/").split(":", 1)[-1]
    for name, value in update["values"].items():
        leaf = name.rsplit("/", 1)[-1].split(":")[-1]
        if path == parent and leaf == "statistics" and isinstance(value, dict):
            value = value.get("in-octets")
        elif path != parent + "/in-octets" or leaf != "in-octets":
            continue
        number = str(value)
        if not (number.isascii() and number.isdigit() and int(number) < 2**64):
            raise ValueError("Giá trị in-octets không hợp lệ")
        return True
    return False


def verify_stream(raw):
    decoder = json.JSONDecoder()
    raw = raw.lstrip()
    timestamps = []
    while raw:
        # gNMIc có thể in thông báo vòng đời xen giữa các bản tin JSON.
        if not raw.startswith("{"):
            raw = raw.partition("\n")[2].lstrip()
            continue
        message, consumed = decoder.raw_decode(raw)
        raw = raw[consumed:].lstrip()
        if message.get("sync-response") is True:
            continue
        if any(has_counter(update) for update in message["updates"]):
            timestamp = message["timestamp"]
            if type(timestamp) is not int or timestamp <= 0:
                raise ValueError("Timestamp STREAM không hợp lệ")
            timestamps.append(timestamp)
    if len(timestamps) < 2 or any(b <= a for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("Cần ít nhất hai mẫu in-octets của ethernet-1/1 với timestamp tăng dần")


def fetch(url):
    with urlopen(url, timeout=3) as response:
        return response.read()


@lru_cache(maxsize=1)
def grafana_credentials():
    password = compose_config()["grafana"]["environment"]["GF_SECURITY_ADMIN_PASSWORD"]
    return "Basic " + base64.b64encode(f"admin:{password}".encode()).decode()


def dashboard_query():
    selector = '{job="gnmic",__name__=~"' + "|".join(sorted(METRICS)) + '"}'
    request = Request(GRAFANA_API + "?" + urlencode({"query": selector}),
                      headers={"Authorization": grafana_credentials()})
    return json.loads(fetch(request))


def verify_series(rows, source):
    expected = {(port, metric) for port in PORTS for metric in METRICS}
    pairs = []
    for port, metric, value in rows:
        if not math.isfinite(float(value)):
            raise ValueError(f"{source} trả giá trị không hợp lệ cho {port} {metric}")
        pairs.append((port, metric))
    if set(pairs) != expected or len(pairs) != len(expected):
        raise ValueError(f"{source} thiếu hoặc trùng chuỗi trạng thái/byte/gói ở hai cổng")


def verify_export(text):
    rows = []
    for line in text.splitlines():
        identifier, value, *_ = line.split()
        metric, _, labels = identifier.partition("{")
        port = re.search(r'(?:^|,)interface_name="([^"]+)"(?:,|})', labels)
        if port:
            rows.append((port[1], metric, value))
    verify_series(rows, "/metrics")


def verify_dashboard(reply):
    verify_series(((s["metric"]["interface_name"], s["metric"]["__name__"], s["value"][1])
                   for s in reply["data"]["result"]), "Grafana")


def verify_targets(reply, since=0):
    jobs = set()
    for target in reply["data"]["activeTargets"]:
        job = target["labels"]["job"]
        if job in ("gnmic", "snmp"):
            stamp = re.sub(r"(\.\d{6})\d+", r"\1", target["lastScrape"])
            scraped = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            if target["health"] != "up" or scraped.timestamp() <= since:
                raise ValueError(f"{job} chưa có scrape UP mới")
            jobs.add(job)
    if jobs != {"gnmic", "snmp"}:
        raise ValueError("Thiếu target gnmic hoặc snmp")


def wait_ready(since):
    deadline = time.monotonic() + 60
    while True:
        try:
            metrics = fetch(PROMETHEUS + "/metrics").decode().splitlines()
            reload = dict(line.split() for line in metrics if line.startswith("prometheus_config_last_reload_"))
            if (reload["prometheus_config_last_reload_successful"] != "1"
                    or float(reload["prometheus_config_last_reload_success_timestamp_seconds"]) < since):
                raise ValueError("Prometheus chưa xác nhận nạp cấu hình")
            verify_targets(json.loads(fetch(PROMETHEUS + "/api/v1/targets")), since)
            verify_dashboard(dashboard_query())
            return
        except (URLError, ConnectionError, TimeoutError, KeyError, ValueError) as error:
            if time.monotonic() >= deadline:
                raise SystemExit(f"Giám sát chưa sẵn sàng: {error}")
            time.sleep(2)


if __name__ == "__main__":
    if sys.argv[1] == "ready":
        wait_ready(float(sys.argv[2]))
    else:
        directory = Path(sys.argv[1])
        verify_export((directory / "metrics.txt").read_text())
        verify_stream((directory / "stream.txt").read_text())
        verify_targets(json.loads((directory / "targets.json").read_text()))
        reply = dashboard_query()
        (directory / "grafana-query.json").write_text(json.dumps(reply) + "\n")
        verify_dashboard(reply)
