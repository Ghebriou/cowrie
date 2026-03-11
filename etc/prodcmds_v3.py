#!/usr/bin/env python3
from pathlib import Path

ROOT = Path("/home/cowrie/cowrie")
CMDS = ROOT / "src/cowrie/commands"
INIT = CMDS / "__init__.py"
BIN = ROOT / "honeyfs/usr/bin"

STATE_PATH = "/home/cowrie/cowrie/var/lib/cowrie/deception_state.json"

ENGINE = f'''
from cowrie.shell.command import HoneyPotCommand
import json,random
from datetime import datetime,timedelta,UTC
from pathlib import Path

STATE = Path("{STATE_PATH}")

def st():
    if STATE.exists():
        return json.loads(STATE.read_text())
    return {{}}

def now():
    return datetime.now(UTC)

# ---------------- PS ----------------

class command_ps(HoneyPotCommand):
    def call(self):

        s = st()

        processes = [
            ("1","root","systemd"),
            ("412","root","sshd"),
            ("928","www-data","nginx: worker process"),
            ("1023","mysql","mysqld"),
            ("2044","redis","redis-server"),
            ("3055","root","docker daemon"),
            ("4001","root","kubelet"),
        ]

        out = "PID USER COMMAND\\n"

        for p in processes:
            out += f"{{p[0]:<6}}{{p[1]:<10}}{{p[2]}}\\n"

        out += f"{{random.randint(3000,9000)}} root ps\\n"

        self.write(out)

commands = {{}}

commands["ps"] = command_ps


# ---------------- FREE ----------------

class command_free(HoneyPotCommand):
    def call(self):

        s = st()
        mem = s.get("mem_total_mb",8192)

        used = random.randint(mem//4,mem//2)
        free = mem-used

        self.write(
f"""              total        used        free      shared  buff/cache   available
Mem:           {{mem}}        {{used}}        {{free}}         120        1024        {{free}}
Swap:          2048           0        2048
"""
        )

commands["free"] = command_free


# ---------------- UNAME ----------------

class command_uname(HoneyPotCommand):
    def call(self):

        s = st()

        kernel = s.get("kernel","5.15.0-105-generic")
        host = s.get("hostname","web-prod-01")

        self.write(f"Linux {{host}} {{kernel}} x86_64 GNU/Linux\\n")

commands["uname"] = command_uname


# ---------------- IFCONFIG ----------------

class command_ifconfig(HoneyPotCommand):
    def call(self):

        s = st()
        ip = s.get("ip","10.0.0.12")

        self.write(
f"""eth0      Link encap:Ethernet  HWaddr 02:42:ac:11:00:02
          inet addr:{{ip}}  Bcast:{{ip.rsplit('.',1)[0]}}.255  Mask:255.255.255.0
          RX packets:{{random.randint(10000,90000)}}  TX packets:{{random.randint(10000,90000)}}

lo        Link encap:Local Loopback
          inet addr:127.0.0.1
"""
        )

commands["ifconfig"] = command_ifconfig


# ---------------- UPTIME ----------------

class command_uptime(HoneyPotCommand):
    def call(self):

        hours = random.randint(5,200)

        self.write(
f"{{now().strftime('%H:%M:%S')}} up {{hours}} hours,  2 users,  load average: 0.01, 0.05, 0.03\\n"
        )

commands["uptime"] = command_uptime


# ---------------- W ----------------

class command_w(HoneyPotCommand):
    def call(self):

        ip = "192.168.1."+str(random.randint(10,200))

        self.write(
f""" {{now().strftime('%H:%M:%S')}} up 3 days,  2 users
USER     TTY      FROM              LOGIN@   IDLE   WHAT
root     pts/0    {{ip}}     09:10    1:20   bash
"""
        )

commands["w"] = command_w


# ---------------- WHO ----------------

class command_who(HoneyPotCommand):
    def call(self):

        ip = "192.168.1."+str(random.randint(10,200))

        self.write(
            f"root pts/0 {{now().strftime('%Y-%m-%d %H:%M')}} ({{ip}})\\n"
        )

commands["who"] = command_who


# ---------------- LAST ----------------

class command_last(HoneyPotCommand):
    def call(self):

        ip = "192.168.1."+str(random.randint(10,200))

        date = (now()-timedelta(hours=random.randint(2,20))).strftime("%a %b %d %H:%M")

        self.write(
f"""root pts/0 {{ip}} {{date}} still logged in

wtmp begins {{date}}
"""
        )

commands["last"] = command_last


# ---------------- DOCKER ----------------

class command_docker(HoneyPotCommand):
    def call(self):

        s = st()

        if len(self.args) and self.args[0] == "ps":

            out = "CONTAINER ID IMAGE COMMAND STATUS PORTS NAMES\\n"

            out += "a3f2c9e8 nginx:1.25 nginx Up 14 days 0.0.0.0:80 web_prod\\n"
            out += "c9a221ab mysql:8.0 mysqld Up 28 days 3306 db_master\\n"
            out += "9fa8811 redis redis-server Up 3 days 6379 redis_cache\\n"

            self.write(out)

        else:
            self.write("Usage: docker ps\\n")

commands["docker"] = command_docker


# ---------------- IP ----------------

class command_ip(HoneyPotCommand):
    def call(self):

        s = st()
        ip = s.get("ip","10.0.0.12")
        gw = s.get("gateway","10.0.0.1")

        if len(self.args) and self.args[0] == "route":

            self.write(
f"default via {{gw}} dev eth0\\n{{ip.rsplit('.',1)[0]}}.0/24 dev eth0\\n"
            )

        else:

            self.write(
f"""2: eth0: <BROADCAST,UP>
    inet {{ip}}/24 brd {{ip.rsplit('.',1)[0]}}.255
"""
            )

commands["ip"] = command_ip


# ---------------- SYSTEMCTL ----------------

class command_systemctl(HoneyPotCommand):
    def call(self):

        if len(self.args) and self.args[0] == "status":

            svc = self.args[1]

            self.write(
f"""● {{svc}}.service
   Loaded: loaded (/lib/systemd/system/{{svc}}.service)
   Active: active (running)
"""
            )

        else:

            self.write(
"""nginx.service loaded active running nginx
mysql.service loaded active running mysql
docker.service loaded active running docker
"""
            )

commands["systemctl"] = command_systemctl


# ---------------- KUBECTL ----------------

class command_kubectl(HoneyPotCommand):
    def call(self):

        if "pods" in self.args:

            self.write(
"""NAME READY STATUS AGE
api-6c97d6d6c9 Running 3d
worker-3d8f Running 2d
"""
            )

        else:

            self.write("kubectl get pods -A\\n")

commands["kubectl"] = command_kubectl
'''

MODULE = "dynamic_engine"

def install():

    CMDS.mkdir(parents=True,exist_ok=True)
    BIN.mkdir(parents=True,exist_ok=True)

    module_path = CMDS / f"{MODULE}.py"
    module_path.write_text(ENGINE)

    init = INIT.read_text()

    if MODULE not in init:
        init = init.replace("]",f'    "{MODULE}",\\n]')
        INIT.write_text(init)

    binaries = [
        "ps","free","uname","ifconfig","uptime","w","who","last",
        "docker","ip","systemctl","kubectl"
    ]

    for b in binaries:
        p = BIN / b
        if not p.exists():
            p.write_text("")
            p.chmod(0o755)

    print("[+] Dynamic command engine installed")
    print("[+] Commands overridden")
    print("[+] Restart cowrie now")

install()
