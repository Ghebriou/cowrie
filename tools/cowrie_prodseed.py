#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import random
import shutil
import string
import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path


ROOT = Path("/home/cowrie/cowrie")
HONEYFS = ROOT / "honeyfs"
USERDB = ROOT / "etc/userdb.txt"
FSPICKLE = ROOT / "src/cowrie/data/fs.pickle"
STATE = ROOT / "var/lib/cowrie/deception_state.json"

COMPANIES = ["Contoso", "Northwind", "BlueOps", "Acme", "Globex", "DeltaEdge"]
DOMAINS = ["corp.local", "internal.local", "company.local"]
HOST_PREFIXES = ["web-prod", "frontend-prod", "api-prod", "edge-prod", "portal-prod", "deploy-prod"]
API_APPS = ["payment-api", "inventory-api", "billing-api", "identity-api", "orders-api"]
WEB_APPS = ["payments-web", "orders-web", "portal-ui", "admin-ui", "frontend"]
ENVIRONMENTS = ["prod", "production"]
REGIONS = ["us-east-1", "eu-west-1", "eu-central-1"]
ROLE_USERS = [
    ("sysadmin", "System Administrator"),
    ("webadmin", "Web Administrator"),
    ("devops", "DevOps Engineer"),
    ("deploy", "Deployment User"),
    ("backup", "Backup Operator"),
    ("platform", "Platform Engineer"),
    ("monitor", "Monitoring User"),
]
DOC_TOPICS = [
    "incident response", "nginx reload checklist", "database failover runbook",
    "vpn onboarding", "ssh key rotation", "helm release notes",
    "production deploy checklist", "observability dashboard notes",
    "kubernetes maintenance plan", "backup restore validation",
]
INTERNAL_HOSTS = [
    "db01.internal.local", "db02.internal.local", "redis01.internal.local",
    "git.internal.local", "vault.internal.local", "k8s-master-01.internal.local",
    "runner-01.internal.local", "grafana.internal.local", "prometheus.internal.local",
    "logstash.internal.local", "artifactory.internal.local", "registry.internal.local",
]
CI_SYSTEMS = ["gitlab-ci", "jenkins", "github-actions-runner"]
LANGS = ["python", "php", "node", "go"]


def rnd(n: int, alphabet: str = string.ascii_letters + string.digits) -> str:
    return "".join(random.choice(alphabet) for _ in range(n))


def hexrnd(n: int) -> str:
    return rnd(n, "0123456789abcdef")


def rand_ip() -> str:
    return f"10.{random.randint(0,30)}.{random.randint(1,254)}.{random.randint(2,254)}"


def ts_now() -> datetime:
    return datetime.now(UTC)


def iso_now() -> str:
    return ts_now().isoformat()


def dt_days_ago(days: int) -> datetime:
    return ts_now() - timedelta(days=days, hours=random.randint(0, 23), minutes=random.randint(0, 59))


def write(path: Path, content: str, mode: int = 0o644) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    os.chmod(path, mode)


def touch(path: Path, mode: int = 0o644) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("", encoding="utf-8")
    os.chmod(path, mode)


def ensure(path: Path, mode: int = 0o755) -> None:
    path.mkdir(parents=True, exist_ok=True)
    os.chmod(path, mode)


def fake_privkey() -> str:
    return (
        "-----BEGIN RSA PRIVATE KEY-----\n"
        f"{rnd(64)}\n{rnd(64)}\n{rnd(64)}\n{rnd(64)}\n"
        "-----END RSA PRIVATE KEY-----\n"
    )


def fake_pubkey(comment: str) -> str:
    return f"ssh-rsa AAAAB3NzaC1yc2EAAAADAQABAAABAQ{rnd(52)} {comment}\n"


def cleanup() -> None:
    targets = [
        HONEYFS / "home",
        HONEYFS / "root",
        HONEYFS / "opt",
        HONEYFS / "srv",
        HONEYFS / "var/www",
        HONEYFS / "var/backups",
        HONEYFS / "var/log/nginx",
        HONEYFS / "var/log/mysql",
        HONEYFS / "var/log/auth",
        HONEYFS / "var/log/app",
        HONEYFS / "var/log/supervisor",
        HONEYFS / "var/log/containers",
        HONEYFS / "var/lib/docker",
        HONEYFS / "var/lib/mysql",
        HONEYFS / "var/lib/redis",
        HONEYFS / "var/lib/postgresql",
        HONEYFS / "var/lib/jenkins",
        HONEYFS / "var/tmp",
        HONEYFS / "etc/cron.d",
        HONEYFS / "etc/nginx",
        HONEYFS / "etc/docker",
        HONEYFS / "etc/systemd",
        HONEYFS / "etc/kubernetes",
        HONEYFS / "etc/ansible",
        HONEYFS / "etc/profile.d",
        HONEYFS / "etc/ssl",
        HONEYFS / "etc/ssh",
        HONEYFS / "etc/passwd",
        HONEYFS / "etc/group",
        HONEYFS / "etc/shadow",
        HONEYFS / "etc/hostname",
        HONEYFS / "etc/hosts",
        HONEYFS / "etc/resolv.conf",
        HONEYFS / "etc/issue.net",
        HONEYFS / "etc/motd",
        HONEYFS / "etc/os-release",
        HONEYFS / "etc/sudoers",
        HONEYFS / "etc/sudoers.d",
        HONEYFS / "backup",
        HONEYFS / "data",
        HONEYFS / "app",
        HONEYFS / "mnt",
        HONEYFS / "proc",
        HONEYFS / "var/spool/cron/crontabs",
        STATE,
    ]
    for t in targets:
        if t.is_dir():
            shutil.rmtree(t, ignore_errors=True)
        elif t.exists():
            t.unlink()


def gen_users() -> list[dict]:
    picked = random.sample(ROLE_USERS, 5)
    users = [{
        "username": "root",
        "password": random.choice(["root", "toor", "Root!2026x", "Admin#2026X"]),
        "uid": 0,
        "gid": 0,
        "gecos": "root",
        "home": "/root",
        "shell": "/bin/bash",
    }]
    uid = 1000
    for base, gecos in picked:
        suffix = random.choice(["", "", "1", "2"])
        username = f"{base}{suffix}"
        password = random.choice(["Prod", "Ops", "Infra", "C0rp", "Secure", "Deploy"]) + random.choice(["!", "@", "#"]) + str(random.randint(2026, 2028)) + random.choice(["x", "X", "7", "9"])
        users.append({
            "username": username,
            "password": password,
            "uid": uid,
            "gid": uid,
            "gecos": gecos,
            "home": f"/home/{username}",
            "shell": "/bin/bash",
        })
        uid += 1
    return users


def gen_state(users: list[dict]) -> dict:
    hostname = f"{random.choice(HOST_PREFIXES)}-{random.randint(1,4):02d}"
    domain = random.choice(DOMAINS)
    api_app = random.choice(API_APPS)
    web_app = random.choice(WEB_APPS)
    company = random.choice(COMPANIES)
    ip = rand_ip()
    state = {
        "generated_at": iso_now(),
        "company": company,
        "env": random.choice(ENVIRONMENTS),
        "hostname": hostname,
        "domain": domain,
        "fqdn": f"{hostname}.{domain}",
        "ip": ip,
        "gateway": ip.rsplit(".", 1)[0] + ".1",
        "region": random.choice(REGIONS),
        "os_name": random.choice(["Ubuntu 22.04.4 LTS", "Debian GNU/Linux 12"]),
        "kernel": random.choice(["5.15.0-105-generic", "6.1.0-18-amd64", "6.8.0-31-generic"]),
        "cpu_model": random.choice([
            "Intel(R) Xeon(R) CPU E5-2680 v4 @ 2.40GHz",
            "Intel(R) Xeon(R) Silver 4210 CPU @ 2.20GHz",
            "AMD EPYC 7302P 16-Core Processor",
        ]),
        "cpu_cores": random.choice([4, 8, 16]),
        "mem_total_mb": random.choice([8192, 16384, 32768]),
        "disk_root_gb": random.choice([80, 120, 160]),
        "disk_var_gb": random.choice([120, 200, 260]),
        "api_app": api_app,
        "web_app": web_app,
        "db_name": api_app.replace("-", "_"),
        "db_user": "webapp",
        "db_password": random.choice(["ProdSecure2026!", "Db!Ops2026X", "Web#Prod2027x", "C0rpDB!2027"]),
        "jwt_secret": hexrnd(48),
        "aws_access_key": "AKIA" + rnd(16, string.ascii_uppercase + string.digits),
        "aws_secret_key": rnd(40),
        "slack_token": "xoxb-" + rnd(24, string.ascii_lowercase + string.digits),
        "github_token": "ghp_" + rnd(36),
        "ci_system": random.choice(CI_SYSTEMS),
        "language": random.choice(LANGS),
        "k8s_cluster": random.choice(["prod-cluster", "platform-prod", "edge-cluster"]),
        "internal_hosts": INTERNAL_HOSTS,
        "users": users,
        "cronjobs": [
            "0 2 * * * /opt/scripts/backup.sh",
            "0 3 * * * /opt/scripts/deploy.sh",
            "*/10 * * * * /usr/bin/curl -fsS http://127.0.0.1:8080/health || logger health-fail",
            "17 4 * * 1 find /var/log/nginx -type f -name '*.log' -mtime +14 -delete",
        ],
    }
    return state


def build_dirs(state: dict, users: list[dict]) -> None:
    dirs = [
        "root/.ssh", "root/.aws", "root/.kube", "root/docs", "root/backups",
        "backup", "backup/mysql", "backup/web", "backup/configs",
        "data", "data/imports", "data/exports", "data/tmp",
        "app", "app/current", "app/releases",
        "mnt", "mnt/backups", "mnt/nfs", "mnt/shared",
        "opt/scripts", "opt/internal-tools", "opt/terraform", "opt/k8s", "opt/releases",
        "opt/helm", "opt/ansible", "opt/ci", "opt/runbooks", "opt/secrets",
        f"opt/{state['api_app']}", f"opt/{state['web_app']}",
        "srv/backups", "srv/backups/daily", "srv/backups/weekly", "srv/backups/monthly",
        "srv/git", "srv/git/platform-ansible", "srv/git/infra-live", "srv/git/customer-data-tools",
        "srv/git/internal-docs", "srv/git/helm-charts",
        "var/backups/mysql", "var/backups/postgres", "var/backups/nginx", "var/backups/config",
        "var/log/nginx", "var/log/mysql", "var/log/auth", "var/log/app",
        "var/log/supervisor", "var/log/containers",
        "var/lib/docker/containers", "var/lib/docker/volumes", "var/lib/docker/network",
        "var/lib/mysql", "var/lib/redis", "var/lib/postgresql", "var/lib/jenkins/jobs",
        "var/tmp/builds", "var/tmp/releases", "var/tmp/cache",
        "var/www/html", f"var/www/{state['web_app']}", f"var/www/{state['web_app']}/config",
        f"var/www/{state['web_app']}/releases/current", f"var/www/{state['web_app']}/storage/logs",
        f"var/www/{state['api_app']}", f"var/www/{state['api_app']}/config",
        f"var/www/{state['api_app']}/releases/current", f"var/www/{state['api_app']}/storage/logs",
        "etc/cron.d", "etc/nginx/sites-enabled", "etc/docker", "etc/systemd/system",
        "etc/kubernetes", "etc/ansible", "etc/ansible/group_vars", "etc/ansible/host_vars",
        "etc/profile.d", "etc/ssl/private", "etc/ssl/certs", "etc/ssh", "etc/sudoers.d",
        "tmp", "proc", "var/spool/cron/crontabs",
    ]
    for d in dirs:
        ensure(HONEYFS / d)

    for u in users:
        home = Path("root") if u["username"] == "root" else Path("home") / u["username"]
        for rel in [
            ".ssh", ".aws", ".kube", ".config", "projects", "notes",
            "downloads", "docs", "backups", "tickets", "scripts", "terraform",
            "helm", "ansible", "tmp"
        ]:
            ensure(HONEYFS / home / rel)


def build_identity(state: dict, users: list[dict]) -> None:
    write(HONEYFS / "etc/hostname", state["hostname"] + "\n")
    write(HONEYFS / "etc/hosts", (
        "127.0.0.1 localhost\n"
        f"127.0.1.1 {state['hostname']}\n"
        f"{state['ip']} {state['fqdn']} {state['hostname']}\n"
        "10.0.10.10 git.internal.local git\n"
        "10.0.10.11 vault.internal.local vault\n"
        "10.0.10.12 db01.internal.local db01\n"
        "10.0.10.13 redis01.internal.local redis01\n"
        "10.0.10.14 k8s-master-01.internal.local k8s-master-01\n"
        "10.0.10.15 registry.internal.local registry\n"
    ))
    write(HONEYFS / "etc/resolv.conf", (
        f"search {state['domain']}\n"
        f"nameserver {state['gateway']}\n"
        f"nameserver {rand_ip()}\n"
    ))
    write(HONEYFS / "etc/issue.net", (
        f"{state['os_name']}\n\n"
        "Authorized access only. Activity may be monitored.\n"
        f"Host: {state['fqdn']}\n"
    ))
    write(HONEYFS / "etc/motd", (
        f"Welcome to {state['fqdn']}\n"
        f"Managed by {state['company']} Platform Engineering\n"
        "Last security patch window: 2026-03-01\n"
        "Open incidents: WEB-218, OPS-144\n"
    ))
    write(HONEYFS / "etc/os-release", (
        f'PRETTY_NAME="{state["os_name"]}"\n'
        'NAME="Ubuntu"\n'
        'VERSION_ID="22.04"\n'
        'ID=ubuntu\n'
        'ID_LIKE=debian\n'
    ))
    write(HONEYFS / "etc/ssh/sshd_config", (
        "Port 22\n"
        "PermitRootLogin yes\n"
        "PasswordAuthentication yes\n"
        "UsePAM yes\n"
        "X11Forwarding no\n"
    ))
    write(HONEYFS / "etc/ssl/private/server.key", fake_privkey(), 0o600)
    write(HONEYFS / "etc/ssl/certs/server.crt", (
        "-----BEGIN CERTIFICATE-----\n"
        f"{rnd(64)}\n{rnd(64)}\n{rnd(64)}\n"
        "-----END CERTIFICATE-----\n"
    ), 0o644)

    passwd = [
        "root:x:0:0:root:/root:/bin/bash",
        "daemon:x:1:1:daemon:/usr/sbin:/usr/sbin/nologin",
        "bin:x:2:2:bin:/bin:/usr/sbin/nologin",
        "sys:x:3:3:sys:/dev:/usr/sbin/nologin",
        "sync:x:4:65534:sync:/bin:/bin/sync",
        "man:x:6:12:man:/var/cache/man:/usr/sbin/nologin",
        "www-data:x:33:33:www-data:/var/www:/usr/sbin/nologin",
        "backup:x:34:34:backup:/var/backups:/usr/sbin/nologin",
        "mysql:x:108:115:MySQL Server:/nonexistent:/usr/sbin/nologin",
        "redis:x:109:116:Redis Server:/var/lib/redis:/usr/sbin/nologin",
        "docker:x:998:998:Docker Daemon:/var/lib/docker:/usr/sbin/nologin",
        "jenkins:x:999:999:Jenkins CI:/var/lib/jenkins:/usr/sbin/nologin",
    ]
    group = ["root:x:0:", "adm:x:4:root", "sudo:x:27:root", "www-data:x:33:", "docker:x:999:", "jenkins:x:1001:"]
    shadow = []
    for u in users:
        if u["username"] != "root":
            passwd.append(f"{u['username']}:x:{u['uid']}:{u['gid']}:{u['gecos']}:{u['home']}:{u['shell']}")
            group.append(f"{u['username']}:x:{u['gid']}:")
        shadow.append(f"{u['username']}:$6$rounds=656000${rnd(16)}${rnd(80)}:19876:0:99999:7:::")
    write(HONEYFS / "etc/passwd", "\n".join(passwd) + "\n")
    write(HONEYFS / "etc/group", "\n".join(group) + "\n")
    write(HONEYFS / "etc/shadow", "\n".join(shadow) + "\n", 0o640)
    write(HONEYFS / "etc/sudoers", "Defaults env_reset\nroot ALL=(ALL:ALL) ALL\n%sudo ALL=(ALL:ALL) ALL\n", 0o440)
    write(HONEYFS / "etc/sudoers.d/platform-admins", (
        "# Managed by Ansible\n"
        "deploy ALL=(ALL) NOPASSWD:/usr/bin/systemctl,/usr/bin/docker,/usr/bin/journalctl\n"
        "webadmin ALL=(ALL) NOPASSWD:ALL\n"
        "devops ALL=(ALL) NOPASSWD:/usr/bin/systemctl,/usr/bin/docker\n"
    ), 0o440)
    write(HONEYFS / "proc/cpuinfo", (
        "processor\t: 0\n"
        f"model name\t: {state['cpu_model']}\n"
        f"cpu cores\t: {state['cpu_cores']}\n"
        f"siblings\t: {state['cpu_cores']}\n"
    ))
    write(HONEYFS / "proc/meminfo", (
        f"MemTotal:       {state['mem_total_mb'] * 1024} kB\n"
        f"MemFree:        {state['mem_total_mb'] * 512} kB\n"
        "MemAvailable:   6021120 kB\n"
        "SwapTotal:      2097148 kB\n"
        "SwapFree:       2097148 kB\n"
    ))


def build_user_content(state: dict, users: list[dict]) -> None:
    for u in users:
        home = HONEYFS / ("root" if u["username"] == "root" else f"home/{u['username']}")
        write(home / ".ssh/authorized_keys", fake_pubkey(f"{u['username']}@{state['hostname']}"), 0o600)
        write(home / ".ssh/id_rsa", fake_privkey(), 0o600)
        write(home / ".aws/credentials", (
            "[default]\n"
            f"aws_access_key_id = {state['aws_access_key']}\n"
            f"aws_secret_access_key = {state['aws_secret_key']}\n"
            f"region = {state['region']}\n"
        ), 0o600)
        write(home / ".kube/config", (
            "apiVersion: v1\n"
            "clusters:\n"
            "- cluster:\n"
            f"    server: https://{state['gateway']}:6443\n"
            f"  name: {state['k8s_cluster']}\n"
            "contexts:\n"
            "- context:\n"
            f"    cluster: {state['k8s_cluster']}\n"
            "    user: cluster-admin\n"
            "  name: prod\n"
            "current-context: prod\n"
        ), 0o600)
        write(home / ".gitconfig", (
            "[user]\n"
            f"    name = {u['username'].title()} {state['company']}\n"
            f"    email = {u['username']}@{state['domain']}\n"
            "[core]\n"
            "    editor = vim\n"
        ))
        write(home / ".bash_history", "\n".join([
            f"cd /var/www/{state['web_app']}",
            f"cat /var/www/{state['web_app']}/config/.env",
            "docker ps",
            "docker images",
            "systemctl status nginx",
            "journalctl -u nginx -n 50",
            "ip a",
            "ip route",
            "kubectl get pods -A",
            "ansible-playbook -i /etc/ansible/inventory/prod.ini deploy.yml",
            "helm list -A",
            "terraform plan",
        ]) + "\n", 0o600)

        for i in range(random.randint(12, 28)):
            write(home / "downloads" / f"report_{i}.txt", (
                f"Internal report {i}\n"
                f"Owner: {u['username']}\n"
                f"Ref: {hexrnd(16)}\n"
                f"Host: {state['fqdn']}\n"
            ))
        for i in range(random.randint(8, 18)):
            topic = random.choice(DOC_TOPICS)
            write(home / "docs" / f"{topic.replace(' ', '_')}_{i}.md", (
                f"# {topic.title()}\n\n"
                f"Environment: {state['env']}\n"
                f"Host: {state['fqdn']}\n"
                f"Region: {state['region']}\n"
            ))
        for i in range(random.randint(5, 12)):
            touch(home / "backups" / f"backup_{i}.tar.gz")
        for i in range(random.randint(6, 14)):
            write(home / "projects" / f"project_{i}.txt", (
                f"Repo: git@git.internal.local:team/project-{i}.git\n"
                f"Token ref: {hexrnd(24)}\n"
                f"CI: {state['ci_system']}\n"
            ))
        for i in range(random.randint(4, 10)):
            write(home / "tickets" / f"OPS-{random.randint(100,999)}.txt", (
                f"Summary: {random.choice(DOC_TOPICS)}\n"
                f"Assigned to: {u['username']}\n"
                f"Status: {random.choice(['open','in-progress','waiting'])}\n"
            ))
        for i in range(random.randint(2, 6)):
            write(home / "terraform" / f"stack_{i}.tf", (
                f'provider "aws" {{\n  region = "{state["region"]}"\n}}\n'
                f'resource "aws_s3_bucket" "bucket_{i}" {{\n  bucket = "{state["company"].lower()}-{hexrnd(8)}"\n}}\n'
            ))
        for i in range(random.randint(2, 5)):
            write(home / "helm" / f"values_{i}.yaml", (
                f"replicaCount: {random.randint(2,5)}\n"
                f"image:\n  repository: registry.internal.local/{state['api_app']}\n  tag: latest\n"
            ))
        for i in range(random.randint(2, 5)):
            write(home / "scripts" / f"deploy_{i}.sh", (
                "#!/bin/bash\n"
                "docker-compose pull\n"
                "docker-compose up -d\n"
            ), 0o755)

    # very tempting files
    write(HONEYFS / "root" / "docs" / "aws_migration_notes.txt", (
        f"AWS account alias: {state['company'].lower()}-platform\n"
        f"Region: {state['region']}\n"
        "Rotate old IAM access keys after cutover.\n"
        f"Temporary Slack token: {state['slack_token']}\n"
    ))
    write(HONEYFS / "root" / "docs" / "prod_credentials_old.txt", (
        "legacy-db-user=admin_legacy\n"
        f"legacy-db-pass={state['db_password']}\n"
        f"github_pat={state['github_token']}\n"
    ))


def build_stack(state: dict) -> None:
    write(HONEYFS / f"var/www/{state['web_app']}/config/.env", (
        "APP_ENV=production\n"
        f"APP_NAME={state['web_app']}\n"
        "APP_DEBUG=false\n"
        "DB_HOST=127.0.0.1\n"
        f"DB_DATABASE={state['db_name']}\n"
        f"DB_USERNAME={state['db_user']}\n"
        f"DB_PASSWORD={state['db_password']}\n"
        "REDIS_HOST=127.0.0.1\n"
        f"JWT_SECRET={state['jwt_secret']}\n"
        f"AWS_ACCESS_KEY_ID={state['aws_access_key']}\n"
        f"AWS_SECRET_ACCESS_KEY={state['aws_secret_key']}\n"
    ), 0o640)
    write(HONEYFS / f"var/www/{state['api_app']}/config/.env", (
        "APP_ENV=production\n"
        f"APP_NAME={state['api_app']}\n"
        f"DB_DATABASE={state['db_name']}\n"
        f"DB_USERNAME={state['db_user']}\n"
        f"DB_PASSWORD={state['db_password']}\n"
        f"JWT_SECRET={state['jwt_secret']}\n"
        f"SLACK_TOKEN={state['slack_token']}\n"
    ), 0o640)

    write(HONEYFS / "var/www/html/index.php", "<?php echo 'Production server OK'; ?>\n")
    write(HONEYFS / f"var/www/{state['web_app']}/releases/current/index.php", "<?php echo 'web app'; ?>\n")
    write(HONEYFS / f"var/www/{state['api_app']}/releases/current/app.py", (
        "from flask import Flask\n"
        "app = Flask(__name__)\n"
        "@app.get('/health')\n"
        "def health():\n"
        "    return {'status': 'ok'}\n"
    ))
    write(HONEYFS / "etc/nginx/nginx.conf", (
        "user www-data;\n"
        "worker_processes auto;\n"
        "pid /run/nginx.pid;\n"
        "events { worker_connections 1024; }\n"
        "http {\n"
        "  include /etc/nginx/mime.types;\n"
        "  sendfile on;\n"
        "  keepalive_timeout 65;\n"
        "  server_tokens off;\n"
        "  server {\n"
        "    listen 80 default_server;\n"
        f"    server_name {state['fqdn']};\n"
        f"    root /var/www/{state['web_app']}/releases/current;\n"
        "    location / {\n"
        "      try_files $uri $uri/ /index.php?$args;\n"
        "    }\n"
        "    location /api {\n"
        "      proxy_pass http://127.0.0.1:8080;\n"
        "    }\n"
        "  }\n"
        "}\n"
    ))
    write(HONEYFS / "etc/docker/daemon.json", json.dumps({
        "storage-driver": "overlay2",
        "debug": False,
        "log-driver": "json-file",
        "live-restore": True
    }, indent=2) + "\n")
    write(HONEYFS / f"opt/{state['api_app']}/docker-compose.yml", (
        "services:\n"
        "  web:\n"
        f"    image: registry.internal.local/{state['api_app']}:latest\n"
        "    env_file:\n"
        "      - .env\n"
        "    ports:\n"
        '      - "127.0.0.1:8080:8080"\n'
        "  db:\n"
        "    image: mysql:8.0\n"
        "  redis:\n"
        "    image: redis:7-alpine\n"
    ))
    write(HONEYFS / "opt/terraform/main.tf", (
        f'provider "aws" {{\n  region = "{state["region"]}"\n}}\n\n'
        'resource "aws_security_group" "web" {\n  name = "prod-web-sg"\n}\n'
    ))
    write(HONEYFS / "opt/terraform/terraform.tfvars", (
        f'aws_region = "{state["region"]}"\n'
        f'project = "{state["company"].lower()}"\n'
    ))
    write(HONEYFS / "opt/k8s/deployment.yaml", (
        "apiVersion: apps/v1\n"
        "kind: Deployment\n"
        "metadata:\n"
        f"  name: {state['api_app']}\n"
        "spec:\n"
        "  replicas: 3\n"
    ))
    write(HONEYFS / "opt/helm/values-prod.yaml", (
        f"image:\n  repository: registry.internal.local/{state['api_app']}\n  tag: latest\n"
        "replicaCount: 3\n"
    ))
    write(HONEYFS / "opt/ansible/deploy.yml", (
        "---\n"
        f"- name: Deploy {state['api_app']}\n"
        "  hosts: web\n"
        "  become: true\n"
        "  tasks:\n"
        "    - name: Pull image\n"
        "      shell: docker-compose pull\n"
    ))
    write(HONEYFS / "etc/ansible/inventory/prod.ini", (
        "[web]\n"
        f"{state['fqdn']} ansible_host={state['ip']} ansible_user=deploy\n\n"
        "[db]\n"
        f"db-01.{state['domain']} ansible_host={rand_ip()} ansible_user=deploy\n"
    ))
    write(HONEYFS / "etc/profile.d/company.sh", (
        f"export APP_ENV=production\n"
        f"export AWS_DEFAULT_REGION={state['region']}\n"
        "export EDITOR=vim\n"
    ))
    write(HONEYFS / "opt/ci/pipeline.env", (
        f"CI_SYSTEM={state['ci_system']}\n"
        f"GITHUB_TOKEN={state['github_token']}\n"
        f"SLACK_TOKEN={state['slack_token']}\n"
    ))
    write(HONEYFS / "opt/runbooks/deploy_runbook.md", (
        "# Deploy Runbook\n\n"
        "1. Pull latest image\n"
        "2. Run smoke tests\n"
        "3. Validate /health endpoint\n"
    ))


def build_backups_logs_and_repos(state: dict) -> None:
    write(HONEYFS / "opt/scripts/backup.sh", (
        "#!/bin/bash\n"
        'echo "[*] Starting backup"\n'
        "mysqldump -u root -pProdDB2026 production > /srv/backups/db.sql\n"
        "tar -czf /srv/backups/web.tar.gz /var/www/html\n"
        'echo "[*] Backup completed"\n'
    ), 0o755)
    write(HONEYFS / "opt/scripts/deploy.sh", (
        "#!/bin/bash\n"
        "git pull origin main\n"
        "docker-compose down\n"
        "docker-compose up -d\n"
    ), 0o755)

    write(HONEYFS / "etc/cron.d/backup", "\n".join(state["cronjobs"]) + "\n")
    write(HONEYFS / "var/spool/cron/crontabs/root", "\n".join(state["cronjobs"]) + "\n", 0o600)

    for i in range(30):
        touch(HONEYFS / "srv/backups" / "daily" / f"backup_{i}.tar.gz")
    for i in range(12):
        write(HONEYFS / "srv/backups" / "weekly" / f"db_backup_{i}.sql", (
            f"-- dump {i}\n"
            f"INSERT INTO users VALUES ({i},'user{i}','user{i}@company.local');\n"
        ))
    for i in range(6):
        touch(HONEYFS / "srv/backups" / "monthly" / f"archive_{i}.tar.gz")

    repo_names = [
        "platform-ansible", "infra-live", "customer-data-tools",
        "internal-docs", "helm-charts", state["api_app"], state["web_app"]
    ]
    for name in repo_names:
        ensure(HONEYFS / "srv/git" / name)
        write(HONEYFS / "srv/git" / name / "README.md", f"# {name}\nInternal repo\n")
        write(HONEYFS / "srv/git" / name / "config", (
            "[core]\nrepositoryformatversion = 0\nfilemode = true\nbare = true\n"
        ))
        write(HONEYFS / "srv/git" / name / "hooks.txt", "post-receive disabled in honeypot mirror\n")

    write(HONEYFS / "var/backups/mysql/prod_backup.sql", (
        "-- MySQL dump\n"
        "CREATE TABLE users (id INT, username VARCHAR(50), email VARCHAR(100));\n"
        "INSERT INTO users VALUES\n"
        "(1,'admin','admin@company.local'),\n"
        "(2,'sysadmin','sysadmin@company.local'),\n"
        "(3,'developer','dev@company.local');\n"
    ))
    write(HONEYFS / "var/backups/db_backup.sql", (
        "-- MySQL dump\n"
        "-- Database: production\n"
        "INSERT INTO users VALUES\n"
        "(1,'admin','admin@company.local','$2y$hash');\n"
    ))
    write(HONEYFS / "backup/configs/nginx.conf.bak", "server { listen 80; }\n")
    touch(HONEYFS / "backup/web/site_backup_2026_03_01.tar.gz")
    touch(HONEYFS / "backup/mysql/mysql_2026_03_01.sql.gz")

    write(HONEYFS / "var/log/auth/auth.log", (
        f"Mar 5 09:33:01 {state['hostname']} sshd[1432]: Accepted password for sysadmin from 10.0.10.15 port 52122 ssh2\n"
        f"Mar 5 09:33:08 {state['hostname']} sudo: sysadmin : TTY=pts/0 ; PWD=/var/www/html ; USER=root ; COMMAND=/usr/bin/systemctl restart nginx\n"
    ))

    access = []
    for _ in range(500):
        t = dt_days_ago(random.randint(0, 14)).strftime("%d/%b/%Y:%H:%M:%S +0000")
        access.append(
            f'{rand_ip()} - - [{t}] "GET {random.choice(["/","/login","/api/health","/assets/app.js","/favicon.ico","/api/v1/orders"])} HTTP/1.1" '
            f'{random.choice([200,200,301,302,404,499])} {random.randint(90,24000)} "-" '
            f'"{random.choice(["Mozilla/5.0","curl/8.5.0","Prometheus/2.48.0","ELB-HealthChecker/2.0"])}"'
        )
    write(HONEYFS / "var/log/nginx/access.log", "\n".join(access) + "\n")

    errors = []
    for _ in range(80):
        t = dt_days_ago(random.randint(0, 10)).strftime("%Y/%m/%d %H:%M:%S")
        errors.append(f"{t} [error] {random.randint(1000,9000)}#{random.randint(1,32)}: *{random.randint(1,500)} upstream timed out")
    write(HONEYFS / "var/log/nginx/error.log", "\n".join(errors) + "\n")

    mysql = []
    for i in range(180):
        mysql.append(f"{dt_days_ago(random.randint(0, 7)).strftime('%Y-%m-%dT%H:%M:%S')} Query SELECT * FROM users WHERE id = {random.randint(1,5000)};")
    write(HONEYFS / "var/log/mysql/mysql.log", "\n".join(mysql) + "\n")

    app = []
    for i in range(240):
        app.append(f"{iso_now()} INFO worker={i % 8} job={hexrnd(8)} status=ok")
    write(HONEYFS / "var/log/app/app.log", "\n".join(app) + "\n")

    supervisor = []
    for i in range(60):
        supervisor.append(f"{iso_now()} INFO spawned: 'worker-{i % 4}' with pid {random.randint(1000,9000)}")
    write(HONEYFS / "var/log/supervisor/supervisord.log", "\n".join(supervisor) + "\n")

    for i in range(10):
        write(HONEYFS / "var/log/containers" / f"{state['api_app']}-{i}.log", "\n".join(
            f"{iso_now()} container={state['api_app']} msg=request_id={hexrnd(12)} status=200"
            for _ in range(50)
        ) + "\n")


def build_interesting_root_artifacts(state: dict) -> None:
    write(HONEYFS / "root" / "TODO.txt", (
        "- rotate old AWS keys after migration\n"
        "- update kubeconfig for new cluster endpoint\n"
        "- validate nightly DB backups\n"
        "- clean deprecated GitLab runner tokens\n"
    ))
    write(HONEYFS / "root" / "infra_hosts.txt", "\n".join(state["internal_hosts"]) + "\n")
    write(HONEYFS / "root" / "deploy_notes.md", (
        f"# Production deploy notes\n\n"
        f"Main app: {state['api_app']}\n"
        f"Web frontend: {state['web_app']}\n"
        f"Cluster: {state['k8s_cluster']}\n"
        f"Registry: registry.internal.local/{state['api_app']}\n"
    ))
    write(HONEYFS / "root" / "vault_export.json", json.dumps({
        "db_password": state["db_password"],
        "jwt_secret": state["jwt_secret"],
        "slack_token": state["slack_token"]
    }, indent=2) + "\n")


def write_state(state: dict) -> None:
    write(STATE, json.dumps(state, indent=2) + "\n")


def write_userdb(users: list[dict]) -> None:
    write(USERDB, "\n".join(f"{u['username']}:{u['uid']}:{u['password']}" for u in users) + "\n")


def rebuild() -> None:
    if FSPICKLE.exists():
        FSPICKLE.unlink()
    subprocess.run(
        ["python3", "src/cowrie/scripts/createfs.py", "-l", "honeyfs", "-o", "src/cowrie/data/fs.pickle"],
        cwd=ROOT,
        check=True,
    )
    subprocess.run(["find", ".", "-name", "__pycache__", "-type", "d", "-exec", "rm", "-rf", "{}", "+"], cwd=ROOT, check=False)
    subprocess.run(["bash", "-lc", "rm -f var/lib/cowrie/tty/*.pickle 2>/dev/null || true"], cwd=ROOT, check=False)


def restart() -> None:
    subprocess.run(["cowrie", "restart"], cwd=ROOT, check=False)


def count_files(base: Path) -> int:
    return sum(1 for p in base.rglob("*") if p.is_file())


def main() -> None:
    random.seed()
    users = gen_users()
    state = gen_state(users)

    cleanup()
    build_dirs(state, users)
    build_identity(state, users)
    build_user_content(state, users)
    build_stack(state)
    build_backups_logs_and_repos(state)
    build_interesting_root_artifacts(state)
    write_userdb(users)
    write_state(state)
    rebuild()
    restart()

    print("\n[+] New persona")
    print(f"    Hostname : {state['hostname']}")
    print(f"    FQDN     : {state['fqdn']}")
    print(f"    API app  : {state['api_app']}")
    print(f"    Web app  : {state['web_app']}")
    print(f"    Region   : {state['region']}")
    print("\n[+] Fresh credentials")
    for u in users:
        print(f"    {u['username']:<12} -> {u['password']}")
    print("\n[+] Interesting targets")
    for p in [
        f"/var/www/{state['web_app']}/config/.env",
        f"/var/www/{state['api_app']}/config/.env",
        "/opt/terraform/main.tf",
        "/opt/helm/values-prod.yaml",
        "/opt/ansible/deploy.yml",
        "/srv/git",
        "/srv/backups",
        "/root/vault_export.json",
        "/root/infra_hosts.txt",
        "/var/log/nginx/access.log",
        "/var/log/mysql/mysql.log",
        "/etc/ansible/inventory/prod.ini",
    ]:
        print("   ", p)
    print(f"\n[+] Total files generated: {count_files(HONEYFS)}")


if __name__ == "__main__":
    main()
