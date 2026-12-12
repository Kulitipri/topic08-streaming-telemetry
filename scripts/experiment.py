"""Thu các mẫu scrape thật quanh từng cửa sổ, giữ JSON trước khi tính ΔC."""
import bisect
import csv
import json
import math
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
PORTS = ("ethernet-1/1", "ethernet-1/2")
METRICS = {
    "gnmi": {"RX": "srl_interface_statistics_in_octets", "TX": "srl_interface_statistics_out_octets"},
    "snmp": {"RX": "ifHCInOctets", "TX": "ifHCOutOctets"},
}
HEADERS = ("phase", "interface", "direction", "ifIndex", "gnmi_t0", "gnmi_t1",
           "snmp_t0", "snmp_t1", "gnmi_delta_B", "snmp_delta_B", "diff_pct", "status")


def api(endpoint, **params):
    with urlopen("http://127.0.0.1:9090/api/v1/" + endpoint + "?" + urlencode(params), timeout=12) as response:
        reply = json.load(response)
    if reply["status"] != "success":
        raise RuntimeError(reply)
    return reply["data"]


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def boundary_delta(series, start, end):
    points = series["values"]
    times = [float(t) for t, _ in points]
    left = bisect.bisect_right(times, start) - 1
    right = bisect.bisect_right(times, end) - 1
    if left < 0 or right <= left or start - times[left] > 10 or end - times[right] > 10:
        raise ValueError("thiếu mẫu gần biên")
    subset = points[left:right + 1]
    values = [int(v) for _, v in subset]
    if any(b < a for a, b in zip(values, values[1:])):
        raise ValueError("counter reset")
    if any(b-a > 10 for a, b in zip(times[left:right], times[left+1:right+1])):
        raise ValueError("mất scrape")
    return times[left], times[right], values[-1] - values[0]


def compare(phase, data, start, end):
    for port in PORTS:
        for direction in ("RX", "TX"):
            row = dict(phase=phase, interface=port, direction=direction)
            try:
                for source, label in (("gnmi", "interface_name"), ("snmp", "ifName")):
                    matches = [s for s in data[METRICS[source][direction]]["result"]
                               if s["metric"].get(label) == port]
                    if len(matches) != 1:
                        raise ValueError("thiếu hoặc trùng chuỗi " + source)
                    if source == "snmp":
                        row["ifIndex"] = matches[0]["metric"]["ifIndex"]
                    t0, t1, delta = boundary_delta(matches[0], start, end)
                    row.update({source+"_t0": t0, source+"_t1": t1, source+"_delta_B": delta})
                if any(abs(row["gnmi_"+k] - row["snmp_"+k]) > 5 for k in ("t0", "t1")):
                    raise ValueError("lệch biên quá một kỳ scrape")
                base = row["gnmi_delta_B"]
                row["diff_pct"] = 100 * abs(row["snmp_delta_B"] - base) / base if base else ""
                row["status"] = "ok" if base else "zero-reference"
            except (ValueError, KeyError) as err:
                row["status"] = str(err)
            yield row


def require_targets(raw, stage):
    targets = api("targets", state="active")
    save(raw / (stage + "-targets.json"), targets)
    health = {t["labels"]["job"]: t["health"] for t in targets["activeTargets"]}
    if any(health.get(j) != "up" for j in ("gnmic", "snmp")):
        raise RuntimeError("Cần cả hai target gnmic và snmp UP")


def main():
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    raw = ROOT / "experiments/raw" / stamp
    raw.mkdir(parents=True)
    out = ROOT / "experiments/results" / (stamp + ".csv")
    print("Dữ liệu gốc:", raw, flush=True)
    require_targets(raw, "start")
    problems = []
    with out.open("x", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=HEADERS)
        writer.writeheader()
        for phase in ("baseline", "forward", "reverse", "stop"):
            print(phase, flush=True)
            start = time.time()
            if phase in ("forward", "reverse"):
                command = ["docker", "exec", "clab-topic08-host-a", "iperf3", "-J", "-c",
                           "10.10.2.10", "-b", "4M", "-t", "75"]
                if phase == "reverse":
                    command.append("-R")
                with (raw / (phase + "-iperf.json")).open("x") as log:
                    subprocess.run(command, stdout=log, check=True)
            else:
                time.sleep(60)
            end = time.time()
            # Biên wall-clock giống nhau, chọn scrape thật cuối cùng trước mỗi biên.
            # Đọc dư 15 s phía trước để truy được mẫu tại thời điểm bắt đầu.
            window = str(math.ceil(end - start + 15)) + "s"
            snap = {}
            for source, metrics in METRICS.items():
                job = "gnmic" if source == "gnmi" else "snmp"
                for metric in metrics.values():
                    label = "interface_name" if source == "gnmi" else "ifName"
                    query = metric + '{job="' + job + '",' + label + '=~"ethernet-1/[12]"}[' + window + ']'
                    snap[metric] = api("query", query=query, time=end)
            alerts = api("query", query='ALERTS{alertname="LuuLuongCao",alertstate="firing"}['
                         + str(math.ceil(end-start)) + 's]', time=end)
            save(raw / (phase + ".json"), dict(start=start, end=end, counters=snap, firing=alerts))
            rows = list(compare(phase, snap, start, end))
            writer.writerows(rows)
            handle.flush()
            problems += [phase + ": " + r["status"] for r in rows if r["status"] not in ("ok", "zero-reference")]
            if phase in ("forward", "reverse"):
                inlet = PORTS[0 if phase == "forward" else 1]
                outlet = PORTS[1 if phase == "forward" else 0]
                if not any(s["metric"].get("interface_name") == inlet for s in alerts["result"]):
                    problems.append(phase + ": thiếu FIRING trên cổng vào")
                for key in ("gnmi_delta_B", "snmp_delta_B"):
                    for port, main_dir, ack_dir in ((inlet, "RX", "TX"), (outlet, "TX", "RX")):
                        sizes = {r["direction"]: r.get(key, 0) for r in rows if r["interface"] == port}
                        if sizes[main_dir] <= sizes[ack_dir]:
                            problems.append(f"{phase}: {port} {key} sai hướng")
    require_targets(raw, "end")
    rules = api("rules", type="alert")
    save(raw / "recovery.json", rules)
    matching = [r for group in rules["groups"] for r in group["rules"] if r["name"] == "LuuLuongCao"]
    if len(matching) != 1 or matching[0]["health"] != "ok" or matching[0]["state"] != "inactive":
        problems.append("chưa xác nhận phục hồi cảnh báo")
    print("Bảng kết quả:", out)
    if problems:
        raise SystemExit("\n".join(problems))


if __name__ == "__main__":
    main()
