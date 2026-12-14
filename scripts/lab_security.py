"""Chuẩn bị thông tin đăng nhập cục bộ và cấu hình hai đầu của phiên giám sát."""
import fcntl
import hashlib
import json
import os
import re
import secrets
import socket
import ssl
import subprocess
import sys
import tempfile
from pathlib import Path


def init_env():
    path = Path(".env")
    # Khóa trên thư mục vì os.replace thay inode của .env.
    lock = os.open(".", os.O_RDONLY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX)
        old = path.read_text() if path.exists() else Path(".env.example").read_text()
        data = old

        def fill(key, value, *, replace_default=False):
            nonlocal data
            pattern = rf"(?m)^{key}=(.*)$"
            match = re.search(pattern, data)
            if match and match[1] and not replace_default:
                return
            line = f"{key}={value}"
            data = re.sub(pattern, line, data) if match else data.rstrip("\n") + "\n" + line + "\n"

        # Chỉ quản lý admin khi chuyển từ cấu hình mẫu của repo.
        # Nhận diện giá trị mẫu công khai của image cũ mà không ghi lại mật khẩu.
        legacy_digest = "098d659361a5c98b61e12973ea3bb966a8b0920f2fcf9d7a5e2459cd83505ef9"
        password = re.search(r"(?m)^SRL_PASSWORD=(.*)$", data)
        if (re.search(r"(?m)^SRL_USERNAME=admin$", data) and password
                and (not password[1] or hashlib.sha256(password[1].encode()).hexdigest() == legacy_digest)):
            fill("SRL_PASSWORD", "Aa9-" + secrets.token_hex(20), replace_default=True)
            fill("TOPIC08_MANAGE_ADMIN", "1")
        for key in ("GRAFANA_ADMIN_PASSWORD", "SNMP_AUTH_PASSWORD", "SNMP_PRIV_PASSWORD"):
            fill(key, secrets.token_hex(24))
        if not path.exists() or data != old:
            with tempfile.NamedTemporaryFile(mode="w", dir=".", prefix=".env.tmp-", delete=False) as tmp:
                tmp.write(data)
            os.replace(tmp.name, path)
        path.chmod(0o600)
    finally:
        os.close(lock)


def compose_config():
    # Compose xử lý quoting và biến môi trường giống hệt khi dựng container.
    output = subprocess.check_output(["docker", "compose", "config", "--format", "json"])
    return json.loads(output)["services"]


def snmp_keys(services):
    env = services["snmp-exporter"]["environment"]
    keys = (env["SNMP_AUTH_PASSWORD"], env["SNMP_PRIV_PASSWORD"])
    if not all(re.fullmatch(r"[a-zA-Z0-9_-]{8,128}", value) for value in keys) or keys[0] == keys[1]:
        sys.exit("SNMPv3 cần hai mật khẩu riêng, 8–128 ký tự chữ, số, gạch ngang hoặc gạch dưới.")
    return keys


def configure_router(services):
    ca = Path(os.environ["CLAB_LABDIR_BASE"]) / "clab-topic08/.tls/ca/ca.pem"
    address = "172.20.8.11"
    # Xác minh CA và danh tính trước khi đổi xác thực trên router.
    tls = ssl.create_default_context(cafile=str(ca))
    with socket.create_connection((address, 57400), timeout=5) as sock:
        with tls.wrap_socket(sock, server_hostname=address):
            pass
    auth, priv = snmp_keys(services)
    group = "set / system snmp access-group topic08-v3"
    user = group + " security-entry telemetry"
    commands = [
        group + " security-level auth-priv",
        user + " user telemetry",
        user + " authentication protocol hmac-sha2-256",
        user + " authentication password " + auth,
        user + " privacy protocol cfb128-aes-128",
        user + " privacy password " + priv,
        "set / system snmp network-instance mgmt admin-state enable",
        "set / system snmp access-group SNMPv2-RO-Community security-level no-auth-no-priv",
        "set / system snmp access-group SNMPv2-RO-Community admin-state disable",
    ]
    if "TOPIC08_MANAGE_ADMIN=1" in Path(".env").read_text().splitlines():
        env = services["gnmic"]["environment"]
        password = env["GNMIC_PASSWORD"]
        if env["GNMIC_USERNAME"] != "admin" or not re.fullmatch(r"[A-Za-z0-9_-]{12,128}", password):
            sys.exit("Tài khoản admin do setup quản lý cần mật khẩu 12–128 ký tự chữ, số, - hoặc _.")
        commands.append("set / system aaa authentication admin-user password " + password)

    # Chỉ đặt secret trong tmpfs quyền 600, không đưa vào argv hoặc log trên host.
    shell = """
        set -eu
        file=$(mktemp /dev/shm/topic08.XXXXXX)
        trap 'rm -f "$file"' EXIT
        cat > "$file"
        sr_cli -d --pre-command "enter candidate private" "source $file"
    """
    result = subprocess.run(["docker", "exec", "-i", "clab-topic08-srl", "sh", "-c", shell],
                            input="\n".join(commands + ["commit save", ""]), text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    committed = ("All changes have been committed." in result.stdout
                 or "Nothing to commit." in result.stdout)
    if result.returncode or not committed or "error" in result.stdout.lower():
        sys.exit("SR Linux chưa áp dụng được cấu hình bảo mật. Kiểm tra schema và trạng thái candidate trên router.")


def walk_ifname(services):
    auth, priv = snmp_keys(services)
    config = f"defAuthPassphrase {auth}\ndefPrivPassphrase {priv}\n"
    shell = """
        set -eu
        dir=$(mktemp -d /dev/shm/topic08.XXXXXX)
        trap 'rm -rf "$dir"' EXIT
        umask 077
        cat > "$dir/snmp.conf"
        SNMPCONFPATH="$dir" snmpwalk -On -v3 -l authPriv -u telemetry -a SHA-256 -x AES \
            172.20.8.11 .1.3.6.1.2.1.31.1.1.1.1
    """
    subprocess.run(["docker", "exec", "-i", "clab-topic08-host-a", "sh", "-c", shell],
                   input=config, text=True, check=True)


if __name__ == "__main__":
    if sys.argv[1] == "init":
        init_env()
    elif sys.argv[1] == "router":
        configure_router(compose_config())
    elif sys.argv[1] == "ifname":
        walk_ifname(compose_config())
