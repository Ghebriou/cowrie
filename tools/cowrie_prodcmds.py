#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path

ROOT = Path("/home/cowrie/cowrie")
CMDS = ROOT / "src/cowrie/commands"
INIT = CMDS / "__init__.py"
HONEY_BIN = ROOT / "honeyfs/usr/bin"

MODULES = {
    "docker": r'''
from cowrie.shell.command import HoneyPotCommand
import json, random
from pathlib import Path
STATE = Path("/home/cowrie/cowrie/var/lib/cowrie/deception_state.json")

def st():
    return json.loads(STATE.read_text()) if STATE.exists() else {"docker":[],"api_app":"payment-api"}

class command_docker(HoneyPotCommand):
    def call(self):
        args = [a.decode("utf8","ignore") if isinstance(a, bytes) else str(a) for a in self.args]
        data = st()
        if len(args) == 0:
            self.write("Usage: docker [OPTIONS] COMMAND\n")
            return
        if args[0] == "ps":
            out = f"{'CONTAINER ID':<15} {'IMAGE':<28} {'COMMAND':<24} {'CREATED':<14} {'STATUS':<18} {'PORTS':<22} {'NAMES':<18}\n"
            for c in data.get("docker", []):
                cid = "".join(random.choices("0123456789abcdef", k=12))
                cmd = random.choice(['"nginx -g daemon off;"','"docker-entrypoint.sh"','"redis-server"','"python app.py"'])
                created = random.choice(["2 weeks ago","3 days ago","1 month ago","6 days ago"])
                out += f"{cid:<15} {c['image']:<28} {cmd:<24} {created:<14} {c['status']:<18} {c['port']:<22} {c['name']:<18}\n"
            self.write(out)
            return
        if args[0] == "images":
            out = "REPOSITORY                                  TAG       IMAGE ID       CREATED         SIZE\n"
            out += f"registry.internal.local/{data.get('api_app','payment-api'):<20} latest    a1b2c3d4e5f6   6 days ago      189MB\n"
            out += "mysql                                       8.0       8f3d2b1c4a9e   3 weeks ago     612MB\n"
            out += "redis                                       7-alpine  6a7b8c9d0e1f   2 weeks ago     39MB\n"
            out += "nginx                                       1.25      c1d2e3f4a5b6   2 weeks ago     142MB\n"
            self.write(out)
            return
        if args[0] == "compose":
            self.write("NAME                STATUS              CONFIG FILES\nprod_stack          running(4)          docker-compose.yml\n")
            return
        self.write("docker: unsupported subcommand in honeypot\n")

commands = {"docker": command_docker}
''',

    "ip": r'''
from cowrie.shell.command import HoneyPotCommand
import json
from pathlib import Path
STATE = Path("/home/cowrie/cowrie/var/lib/cowrie/deception_state.json")
def st():
    return json.loads(STATE.read_text()) if STATE.exists() else {"ip":"10.0.20.100","gateway":"10.0.20.1"}

class command_ip(HoneyPotCommand):
    def call(self):
        args = [a.decode("utf8","ignore") if isinstance(a, bytes) else str(a) for a in self.args]
        data = st()
        if len(args) == 0 or args == ["a"] or args == ["addr"] or args == ["addr","show"]:
            self.write(
                "1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN group default\n"
                "    inet 127.0.0.1/8 scope host lo\n"
                "2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc fq_codel state UP group default\n"
                f"    inet {data['ip']}/24 brd {data['ip'].rsplit('.',1)[0]}.255 scope global eth0\n"
                "    inet6 fe80::f6a7:b601:64 scope link\n"
            )
            return
        if args == ["route"] or args == ["r"]:
            self.write(
                f"default via {data['gateway']} dev eth0 proto dhcp src {data['ip']}\n"
                f"{data['ip'].rsplit('.',1)[0]}.0/24 dev eth0 proto kernel scope link src {data['ip']}\n"
            )
            return
        self.write("Usage: ip [ a | route ]\n")

commands = {"ip": command_ip}
''',

    "systemctl": r'''
from cowrie.shell.command import HoneyPotCommand
import json
from pathlib import Path
STATE = Path("/home/cowrie/cowrie/var/lib/cowrie/deception_state.json")
def st():
    return json.loads(STATE.read_text()) if STATE.exists() else {"services":[]}

class command_systemctl(HoneyPotCommand):
    def call(self):
        args = [a.decode("utf8","ignore") if isinstance(a, bytes) else str(a) for a in self.args]
        data = st()
        services = data.get("services", [
            {"name":"nginx","desc":"nginx web server","state":"active (running)"},
            {"name":"mysql","desc":"MySQL database server","state":"active (running)"},
            {"name":"docker","desc":"Docker Application Container Engine","state":"active (running)"},
        ])
        if args[:1] == ["status"] and len(args) > 1:
            svc = args[1].replace(".service","")
            for s in services:
                if s["name"] == svc:
                    self.write(f"● {svc}.service - {s['desc']}\n   Loaded: loaded (/lib/systemd/system/{svc}.service)\n   Active: {s['state']} since Tue 2026-03-03 10:11:00 UTC; 4 days ago\n")
                    return
            self.write(f"Unit {svc}.service could not be found.\n")
            return
        if args[:1] == ["list-units"]:
            self.write("\n".join(f"{s['name']}.service loaded active running {s['desc']}" for s in services) + "\n")
            return
        self.write("Usage: systemctl status <service> | list-units\n")

commands = {"systemctl": command_systemctl}
''',

    "journalctl": r'''
from cowrie.shell.command import HoneyPotCommand
from datetime import datetime, UTC, timedelta
import random, json
from pathlib import Path
STATE = Path("/home/cowrie/cowrie/var/lib/cowrie/deception_state.json")
def host():
    if STATE.exists():
        return json.loads(STATE.read_text()).get("hostname", "web-prod-01")
    return "web-prod-01"

class command_journalctl(HoneyPotCommand):
    def call(self):
        args = [a.decode("utf8","ignore") if isinstance(a, bytes) else str(a) for a in self.args]
        unit = "nginx"
        if "-u" in args:
            try:
                unit = args[args.index("-u")+1].replace(".service","")
            except Exception:
                pass
        now = datetime.now(UTC)
        lines = []
        for i in range(12, 0, -1):
            ts = (now - timedelta(minutes=i*7)).strftime("%b %d %H:%M:%S")
            msg = random.choice(["Started worker process","Health check passed","Configuration reload complete","Reload signal received"])
            lines.append(f"{ts} {host()} {unit}[{random.randint(800,3000)}]: {msg}")
        self.write("\n".join(lines) + "\n")

commands = {"journalctl": command_journalctl}
''',

    "kubectl": r'''
from cowrie.shell.command import HoneyPotCommand
import json
from pathlib import Path
STATE = Path("/home/cowrie/cowrie/var/lib/cowrie/deception_state.json")
def st():
    return json.loads(STATE.read_text()) if STATE.exists() else {"api_app":"payment-api"}

class command_kubectl(HoneyPotCommand):
    def call(self):
        args = [a.decode("utf8","ignore") if isinstance(a, bytes) else str(a) for a in self.args]
        data = st()
        if args[:3] == ["get","pods","-A"] or args[:2] == ["get","pods"]:
            self.write(
                "NAMESPACE     NAME                                READY   STATUS    RESTARTS   AGE\n"
                f"default       {data['api_app']}-6c97d6d6c9-m7v8x   1/1     Running   0          3d\n"
                f"default       {data['api_app']}-6c97d6d6c9-r5n2k   1/1     Running   0          3d\n"
                "kube-system   coredns-565d847f94-9kj2m           1/1     Running   0          28d\n"
            )
            return
        if args[:2] == ["get","nodes"]:
            self.write(
                "NAME            STATUS   ROLES           AGE   VERSION\n"
                "prod-master-01  Ready    control-plane   28d   v1.29.1\n"
                "prod-worker-01  Ready    worker          28d   v1.29.1\n"
                "prod-worker-02  Ready    worker          28d   v1.29.1\n"
            )
            return
        self.write("kubectl: unsupported subcommand in honeypot\n")

commands = {"kubectl": command_kubectl}
''',

    "ansible": r'''
from cowrie.shell.command import HoneyPotCommand
class command_ansible(HoneyPotCommand):
    def call(self):
        self.write("Ansible 2.16.4\n")
commands = {"ansible": command_ansible}
''',

    "ansible-playbook": r'''
from cowrie.shell.command import HoneyPotCommand
class command_ansible_playbook(HoneyPotCommand):
    def call(self):
        self.write(
            "PLAY [Deploy production application] ****************************************\n"
            "TASK [Gathering Facts] *******************************************************\n"
            "ok: [web-prod-01]\n"
            "TASK [Pull latest image] *****************************************************\n"
            "changed: [web-prod-01]\n"
            "TASK [Restart service] *******************************************************\n"
            "changed: [web-prod-01]\n"
            "PLAY RECAP *******************************************************************\n"
            "web-prod-01              : ok=3    changed=2    unreachable=0    failed=0\n"
        )
commands = {"ansible-playbook": command_ansible_playbook}
''',

    "hostnamectl": r'''
from cowrie.shell.command import HoneyPotCommand
import json
from pathlib import Path
STATE = Path("/home/cowrie/cowrie/var/lib/cowrie/deception_state.json")
def st():
    return json.loads(STATE.read_text()) if STATE.exists() else {"hostname":"web-prod-01","os_name":"Ubuntu 22.04.4 LTS","kernel":"5.15.0-105-generic"}

class command_hostnamectl(HoneyPotCommand):
    def call(self):
        data = st()
        self.write(
            f" Static hostname: {data['hostname']}\n"
            "       Icon name: computer-vm\n"
            "         Chassis: vm\n"
            "      Machine ID: 8d2b31f6881945c3a1b3bcf6e61c0a14\n"
            "         Boot ID: 2f4b87972d584ec6a2fd1c09a5276034\n"
            f"  Operating System: {data['os_name']}\n"
            f"            Kernel: {data['kernel']}\n"
            "      Architecture: x86-64\n"
        )

commands = {"hostnamectl": command_hostnamectl}
''',

    "lsblk": r'''
from cowrie.shell.command import HoneyPotCommand
import json, random
from pathlib import Path
STATE = Path("/home/cowrie/cowrie/var/lib/cowrie/deception_state.json")
def st():
    return json.loads(STATE.read_text()) if STATE.exists() else {"disk_root_gb":80,"disk_var_gb":200}

class command_lsblk(HoneyPotCommand):
    def call(self):
        d = st()
        total = d["disk_root_gb"] + d["disk_var_gb"]
        self.write(
            "NAME   MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS\n"
            f"sda      8:0    0  {total}G  0 disk\n"
            f"├─sda1   8:1    0   {d['disk_root_gb']}G  0 part /\n"
            f"└─sda2   8:2    0  {d['disk_var_gb']}G  0 part /var\n"
        )

commands = {"lsblk": command_lsblk}
''',

    "mount": r'''
from cowrie.shell.command import HoneyPotCommand
class command_mount(HoneyPotCommand):
    def call(self):
        self.write("/dev/sda1 on / type ext4 (rw,relatime)\n/dev/sda2 on /var type ext4 (rw,relatime)\ntmpfs on /run type tmpfs (rw,nosuid,nodev,size=327680k)\n")
commands = {"mount": command_mount}
''',

    "df": r'''
from cowrie.shell.command import HoneyPotCommand
import json, random
from pathlib import Path
STATE = Path("/home/cowrie/cowrie/var/lib/cowrie/deception_state.json")
def st():
    return json.loads(STATE.read_text()) if STATE.exists() else {"disk_root_gb":80,"disk_var_gb":200}

class command_df(HoneyPotCommand):
    def call(self):
        args = [a.decode("utf8","ignore") if isinstance(a, bytes) else str(a) for a in self.args]
        d = st()
        root = d["disk_root_gb"]
        var = d["disk_var_gb"]
        root_used = random.randint(root//5, root//2)
        var_used = random.randint(var//4, var//2)
        self.write(
            "Filesystem      Size  Used Avail Use% Mounted on\n"
            f"/dev/sda1       {root}G   {root_used}G   {root-root_used}G  {int(root_used*100/root)}% /\n"
            "tmpfs           1.6G     0  1.6G   0% /dev/shm\n"
            f"/dev/sda2       {var}G   {var_used}G  {var-var_used}G  {int(var_used*100/var)}% /var\n"
        )
commands = {"df": command_df}
''',
}

REQUIRED = ["docker", "ip", "systemctl", "journalctl", "kubectl", "ansible", "ansible-playbook", "hostnamectl", "lsblk", "mount", "df"]

def ensure_in_all(name: str, text: str) -> str:
    if f'"{name}"' in text or f"'{name}'" in text:
        return text
    marker = "]"
    pos = text.rfind(marker)
    if pos == -1:
        return text
    return text[:pos] + f'    "{name}",\n' + text[pos:]

def main():
    CMDS.mkdir(parents=True, exist_ok=True)
    HONEY_BIN.mkdir(parents=True, exist_ok=True)

    for name, code in MODULES.items():
        (CMDS / f"{name}.py").write_text(code.lstrip(), encoding="utf-8")

    text = INIT.read_text(encoding="utf-8")
    for name in REQUIRED:
        text = ensure_in_all(name, text)
    INIT.write_text(text, encoding="utf-8")

    for name in REQUIRED:
        p = HONEY_BIN / name
        if not p.exists():
            p.write_text("", encoding="utf-8")
            p.chmod(0o755)

    print("[+] Installed dynamic command modules")
    print("[+] Added commands to __all__")
    print("[+] Created placeholder binaries in honeyfs/usr/bin")
    print("[+] Now run:")
    print("    find . -name '__pycache__' -type d -exec rm -rf {} +")
    print("    rm -f var/lib/cowrie/tty/*.pickle 2>/dev/null")
    print("    cowrie restart")

if __name__ == "__main__":
    main()
