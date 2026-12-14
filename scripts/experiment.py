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
           "snmp_t0", "snmp_t1", "gnmi_delta_B", "snmp_delta_B", "diff_pct", "status",
           "abs_diff_B", "load_end", "gnmi_first_s", "snmp_first_s",
           "gnmi_last_s", "snmp_last_s")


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


def compare(phase, data, start, end, load_end=None):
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
                    if load_end is not None:
                        # Bỏ qua dao động nhỏ trong mức dung sai nền 1 kbit/s.
                        points = matches[0]["values"]
                        changes = [t for (prev, a), (t, b) in zip(points, points[1:])
                                   if t0 < t <= t1 and int(b)-int(a) > 125 * (t-prev)]
                        row["load_end"] = load_end
                        if changes:
                            row[source+"_first_s"] = round(changes[0] - start, 3)
                            row[source+"_last_s"] = round(changes[-1] - load_end, 3)
                if any(abs(row["gnmi_"+k] - row["snmp_"+k]) > 5 for k in ("t0", "t1")):
                    raise ValueError("lệch biên quá một kỳ scrape")
                base = row["gnmi_delta_B"]
                row["abs_diff_B"] = abs(row["snmp_delta_B"] - base)
                row["diff_pct"] = 100 * row["abs_diff_B"] / base if base else ""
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


def wait_for_scrapes(end):
    # up có timestamp của lần scrape đã ghi vào TSDB. Cần một lần sau biên
    # ở từng target để các mẫu của lần scrape trước biên đã truy vấn được.
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        series = api("query", query='up{job=~"gnmic|snmp"}[30s]')["result"]
        latest = [s["values"][-1] for s in series]
        if ({s["metric"]["job"] for s in series} == {"gnmic", "snmp"}
                and all(timestamp > end and value == "1" for timestamp, value in latest)):
            return
        time.sleep(1)
    raise RuntimeError("Chưa có scrape thành công của cả hai nguồn sau biên cuối")


def settled_end(start, load_end, baseline):
    # 30 s phủ chu kỳ cập nhật 20 s đã quan sát và hai lượt scrape.
    # Đánh giá từng nguồn độc lập, không dùng sai lệch để chọn biên.
    deadline = time.monotonic() + 90
    time.sleep(30)
    while time.monotonic() < deadline:
        end = time.time()
        wait_for_scrapes(end)
        data = snapshot(start, end)
        if not recovery_problems(baseline, data):
            return end
        print(f"Chờ bộ đếm ổn định sau {end-load_end:.1f} s", flush=True)
        time.sleep(1)
    raise RuntimeError("Bộ đếm chưa về mức nền trong thời gian chờ")


def measure_phases(raw):
    windows = {}
    for phase in ("baseline", "forward", "reverse", "stop"):
        print(phase, flush=True)
        start = time.time()
        load_end = None
        if phase in ("forward", "reverse"):
            command = ["docker", "exec", "clab-topic08-host-a", "iperf3", "-J", "-c",
                       "10.10.2.10", "-b", "4M", "-t", "75"]
            if phase == "reverse":
                command.append("-R")
            with (raw / (phase + "-iperf.json")).open("x") as log:
                subprocess.run(command, stdout=log, check=True)
            load_end = time.time()
            end = settled_end(start, load_end, baseline)
            print(f"{phase} ổn định sau {end-load_end:.1f} s", flush=True)
        else:
            time.sleep(60)
            end = time.time()
            if phase == "baseline":
                wait_for_scrapes(end)
                baseline = snapshot(start, end)
        windows[phase] = (start, end, load_end)
        # Giữ biên các pha đã chạy nếu iperf hoặc một scrape sau đó lỗi.
        save(raw / (phase + ".json"), dict(start=start, end=end, load_end=load_end, status="awaiting-scrapes"))
    return windows


def snapshot(start, end):
    window = str(math.ceil(end - start + 15)) + "s"
    counters = {}
    for source, metrics in METRICS.items():
        job, label = ("gnmic", "interface_name") if source == "gnmi" else ("snmp", "ifName")
        for metric in metrics.values():
            query = metric + '{job="' + job + '",' + label + '=~"ethernet-1/[12]"}[' + window + ']'
            counters[metric] = api("query", query=query, time=end)
    alerts = api("query", query='ALERTS{alertname="LuuLuongCao",alertstate="firing"}['
                 + str(math.ceil(end-start)) + 's]', time=end)
    return dict(start=start, end=end, counters=counters, firing=alerts)


def tail_rates(phase, data):
    end = data["end"]
    rates = {}
    for row in compare(phase, data["counters"], end - 30, end):
        if row["status"] not in ("ok", "zero-reference"):
            raise ValueError(f"{phase} {row['interface']} {row['direction']}: {row['status']}")
        for source in METRICS:
            seconds = row[source + "_t1"] - row[source + "_t0"]
            rates[(row["interface"], row["direction"], source)] = row[source + "_delta_B"] * 8 / seconds
    return rates


def recovery_problems(baseline, stop):
    before = tail_rates("baseline", baseline)
    after = tail_rates("stop", stop)
    # Cho phép traffic điều khiển nền dao động thêm 1 kbit/s trên mỗi chuỗi.
    problems = []
    for key, bps in after.items():
        if bps > before[key] + 1000:
            port, direction, source = key
            problems.append(f"{port} {direction} {source}: cuối pha dừng {bps:.0f} bit/s, nền {before[key]:.0f} bit/s")
    return problems


def main():
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    raw = ROOT / "experiments/raw" / stamp
    raw.mkdir(parents=True)
    out = ROOT / "experiments/results" / (stamp + ".csv")
    print("Dữ liệu gốc:", raw, flush=True)
    require_targets(raw, "start")
    problems = []
    windows = measure_phases(raw)
    wait_for_scrapes(windows["stop"][1])
    with out.open("x", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=HEADERS)
        writer.writeheader()
        for phase, (start, end, load_end) in windows.items():
            data = snapshot(start, end)
            data["load_end"] = load_end
            save(raw / (phase + ".json"), data)
            if phase == "baseline":
                baseline = data
            if phase == "stop":
                try:
                    problems.extend(recovery_problems(baseline, data))
                except ValueError as error:
                    problems.append(f"Chưa so được tốc độ phục hồi: {error}")
            snap, alerts = data["counters"], data["firing"]
            rows = list(compare(phase, snap, start, end, load_end))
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
