from __future__ import annotations

import json
import random
from datetime import UTC, datetime, timedelta
from pathlib import Path
from cowrie.shell.command import HoneyPotCommand


STATE_PATH = Path("/home/cowrie/cowrie/var/lib/cowrie/deception_state.json")


def load_state():
    if STATE_PATH.exists():
        try:
            return json.loads(STATE_PATH.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {
        "hostname": "web-prod-01",
        "fqdn": "web-prod-01.corp.local",
        "ip": "10.0.20.100",
        "gateway": "10.0.20.1",
        "domain": "corp.local",
        "kernel": "5.15.0-105-generic",
        "os_name": "Ubuntu 22.04.4 LTS",
        "cpu_model": "Intel(R) Xeon(R) CPU E5-2680 v4 @ 2.40GHz",
        "cpu_cores": 8,
        "mem_total_mb": 16384,
        "disk_root_gb": 80,
        "disk_var_gb": 200,
        "docker_project": "payment_api",
        "k8s_cluster": "prod-cluster",
        "api_app": "payment-api",
        "web_app": "payments-web",
        "users": [{"username": "root"}],
        "cronjobs": ["0 2 * * * /opt/scripts/backup.sh"],
        "docker": [
            {"name": "web_prod_01", "image": "nginx:1.25-alpine", "port": "0.0.0.0:80->80/tcp", "status": "Up 12 days"},
            {"name": "db_master", "image": "mysql:8.0", "port": "3306/tcp", "status": "Up 28 days"},
        ],
        "services": [
            {"name": "nginx", "desc": "nginx web server", "state": "active (running)"},
            {"name": "mysql", "desc": "MySQL database server", "state": "active (running)"},
            {"name": "docker", "desc": "Docker Application Container Engine", "state": "active (running)"},
        ],
    }


def current_user(cmd):
    try:
        u = getattr(cmd.protocol.user, "username", None)
        if isinstance(u, bytes):
            return u.decode("utf-8", "ignore")
        if u:
            return str(u)
    except Exception:
        pass
    return "root"


def rand_hex(n):
    return "".join(random.choice("0123456789abcdef") for _ in range(n))


def rand_mem_split(total):
    used = random.randint(max(512, total // 6), max(1024, total // 2))
    free = max(256, total - used - random.randint(256, 1024))
    buff = max(128, total - used - free)
    avail = max(512, free + buff - random.randint(64, 512))
    return used, free, buff, avail


def rand_uptime():
    days = random.randint(3, 57)
    hours = random.randint(0, 23)
    mins = random.randint(0, 59)
    return days, hours, mins


class Base(HoneyPotCommand):
    def st(self):
        return load_state()

    def args_str(self):
        out = []
        for a in self.args:
            if isinstance(a, bytes):
                out.append(a.decode("utf-8", "ignore"))
            else:
                out.append(str(a))
        return out


class command_ps(Base):
    def call(self):
        st = self.st()
        user = current_user(self)
        if self.args_str() == ["aux"] or self.args_str() == ["-aux"]:
            out = [
                "USER       PID %CPU %MEM    VSZ   RSS TTY      STAT START   TIME COMMAND",
                "root         1  0.0  0.1 169000 11000 ?        Ss   Mar05   0:01 /sbin/init",
                "root       540  0.0  0.2  15844  5500 ?        Ss   Mar05   0:00 /usr/sbin/sshd -D",
                "www-data   820  0.2  1.1 232000 44000 ?        S    Mar05   0:12 nginx: worker process",
                "mysql      932  0.4  3.2 912000 128000 ?       Sl   Mar05   1:34 /usr/sbin/mysqld",
                "root      1102  0.1  0.9 552000 36000 ?        Sl   Mar05   0:28 /usr/bin/dockerd",
                "redis     1230  0.2  0.5  68200 22000 ?        Ssl  Mar05   0:11 redis-server *:6379",
                f"{user:<10} 1410  0.0  0.3  12000  4200 pts/0    Ss   10:42   0:00 -bash",
                f"{user:<10} 1488  0.0  0.1   9240  1800 pts/0    R+   10:43   0:00 ps aux",
            ]
            self.write("\n".join(out) + "\n")
            return
        out = [
            "PID TTY          TIME CMD",
            "5422 pts/0    00:00:00 -bash",
            "5424 pts/0    00:00:00 ps",
        ]
        self.write("\n".join(out) + "\n")


class command_docker(Base):
    def call(self):
        st = self.st()
        args = self.args_str()
        if not args:
            self.write("Usage: docker [OPTIONS] COMMAND\n")
            return
        if args[0] == "ps":
            lines = [
                f"{'CONTAINER ID':<15} {'IMAGE':<34} {'COMMAND':<24} {'CREATED':<14} {'STATUS':<18} {'PORTS':<24} {'NAMES':<18}"
            ]
            for c in st.get("docker", []):
                cid = rand_hex(12)
                created = random.choice(["2 weeks ago", "3 days ago", "1 month ago", "6 days ago"])
                cmd = random.choice(['"nginx -g daemon off;"', '"docker-entrypoint.sh"', '"redis-server"', '"python app.py"'])
                lines.append(f"{cid:<15} {c['image']:<34} {cmd:<24} {created:<14} {c['status']:<18} {c['port']:<24} {c['name']:<18}")
            self.write("\n".join(lines) + "\n")
            return
        if args[0] == "images":
            lines = [
                "REPOSITORY                                  TAG       IMAGE ID       CREATED         SIZE",
                f"registry.internal.local/{st['api_app']:<28} latest    {rand_hex(12)}   6 days ago      189MB",
                "mysql                                       8.0       8f3d2b1c4a9e   3 weeks ago     612MB",
                "redis                                       7-alpine  6a7b8c9d0e1f   2 weeks ago     39MB",
                "nginx                                       1.25      a1b2c3d4e5f6   2 weeks ago     142MB",
            ]
            self.write("\n".join(lines) + "\n")
            return
        if args[0] == "compose":
            lines = [
                "NAME                STATUS              CONFIG FILES",
                f"{st['docker_project']:<18} running(4)          docker-compose.yml",
            ]
            self.write("\n".join(lines) + "\n")
            return
        if args[0] == "network" and len(args) > 1 and args[1] == "ls":
            lines = [
                "NETWORK ID     NAME                 DRIVER    SCOPE",
                f"{rand_hex(12)}   bridge               bridge    local",
                f"{rand_hex(12)}   host                 host      local",
                f"{rand_hex(12)}   none                 null      local",
                f"{rand_hex(12)}   {st['docker_project']}_default  bridge    local",
            ]
            self.write("\n".join(lines) + "\n")
            return
        self.write("docker: unsupported subcommand in honeypot\n")


class command_ip(Base):
    def call(self):
        st = self.st()
        args = self.args_str()
        if not args or args == ["a"] or args == ["addr"] or args == ["addr", "show"]:
            self.write(
                "1: lo: <LOOPBACK,UP,LOWER_UP> mtu 65536 qdisc noqueue state UNKNOWN group default\n"
                "    inet 127.0.0.1/8 scope host lo\n"
                "2: eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> mtu 1500 qdisc fq_codel state UP group default\n"
                f"    inet {st['ip']}/24 brd {st['ip'].rsplit('.',1)[0]}.255 scope global eth0\n"
                "    inet6 fe80::f6a7:b601:64 scope link\n"
            )
            return
        if args == ["r"] or args == ["route"]:
            self.write(
                f"default via {st['gateway']} dev eth0 proto dhcp src {st['ip']}\n"
                f"{st['ip'].rsplit('.',1)[0]}.0/24 dev eth0 proto kernel scope link src {st['ip']}\n"
            )
            return
        self.write("Usage: ip [ a | route ]\n")


class command_ifconfig(Base):
    def call(self):
        st = self.st()
        self.write(
            "eth0      Link encap:Ethernet  HWaddr 02:f6:c5:f3:84:53\n"
            f"          inet addr:{st['ip']}  Bcast:{st['ip'].rsplit('.',1)[0]}.255  Mask:255.255.255.0\n"
            "          inet6 addr: fe80::f6a7:b601:64 Scope:Link\n"
            "          UP BROADCAST RUNNING MULTICAST  MTU:1500  Metric:1\n"
            f"          RX packets:{random.randint(50000,200000)} errors:0 dropped:0 overruns:0 frame:0\n"
            f"          TX packets:{random.randint(30000,150000)} errors:0 dropped:0 overruns:0 carrier:0\n"
            "\n"
            "lo        Link encap:Local Loopback\n"
            "          inet addr:127.0.0.1  Mask:255.0.0.0\n"
            "          inet6 addr: ::1/128 Scope:Host\n"
        )


class command_netstat(Base):
    def call(self):
        st = self.st()
        args = self.args_str()
        if args and args[0] == "-an":
            self.write(
                "Active Internet connections (servers and established)\n"
                "Proto Recv-Q Send-Q Local Address           Foreign Address         State\n"
                "tcp        0      0 0.0.0.0:80              0.0.0.0:*               LISTEN\n"
                "tcp        0      0 0.0.0.0:2222            0.0.0.0:*               LISTEN\n"
                "tcp        0      0 127.0.0.1:3306          0.0.0.0:*               LISTEN\n"
                "tcp        0      0 127.0.0.1:6379          0.0.0.0:*               LISTEN\n"
                "tcp        0      0 127.0.0.1:8080          0.0.0.0:*               LISTEN\n"
            )
            return
        self.write("Usage: netstat -an\n")


class command_ss(Base):
    def call(self):
        self.write(
            "Netid State  Recv-Q Send-Q Local Address:Port  Peer Address:Port Process\n"
            "tcp   LISTEN 0      511    0.0.0.0:80         0.0.0.0:*\n"
            "tcp   LISTEN 0      511    0.0.0.0:2222       0.0.0.0:*\n"
            "tcp   LISTEN 0      151    127.0.0.1:3306     0.0.0.0:*\n"
            "tcp   LISTEN 0      511    127.0.0.1:6379     0.0.0.0:*\n"
            "tcp   LISTEN 0      511    127.0.0.1:8080     0.0.0.0:*\n"
        )


class command_crontab(Base):
    def call(self):
        st = self.st()
        args = self.args_str()
        if args == ["-l"] or not args:
            self.write("\n".join(st.get("cronjobs", [])) + "\n")
            return
        self.write("Usage: crontab -l\n")


class command_free(Base):
    def call(self):
        st = self.st()
        total = int(st.get("mem_total_mb", 16384))
        used, free, buff, avail = rand_mem_split(total)
        self.write(
            "              total        used        free      shared  buff/cache   available\n"
            f"Mem:          {total:<11} {used:<11} {free:<11} {random.randint(64,256):<11} {buff:<11} {avail:<11}\n"
            "Swap:         2047        0           2047\n"
        )


class command_df(Base):
    def call(self):
        st = self.st()
        root = int(st.get("disk_root_gb", 80))
        var = int(st.get("disk_var_gb", 200))
        root_used = random.randint(root // 5, root // 2)
        var_used = random.randint(var // 4, var // 2)
        self.write(
            "Filesystem      Size  Used Avail Use% Mounted on\n"
            f"/dev/sda1       {root}G   {root_used}G   {root-root_used}G  {int(root_used*100/root)}% /\n"
            "tmpfs           1.6G     0  1.6G   0% /dev/shm\n"
            f"/dev/sda2       {var}G   {var_used}G  {var-var_used}G  {int(var_used*100/var)}% /var\n"
        )


class command_uname(Base):
    def call(self):
        st = self.st()
        args = self.args_str()
        if args == ["-a"]:
            self.write(f"Linux {st['hostname']} {st['kernel']} #1 SMP Tue Mar 5 10:21:00 UTC 2026 x86_64 x86_64 x86_64 GNU/Linux\n")
            return
        self.write("Linux\n")


class command_hostnamectl(Base):
    def call(self):
        st = self.st()
        self.write(
            f" Static hostname: {st['hostname']}\n"
            f"       Icon name: computer-vm\n"
            "         Chassis: vm\n"
            "      Machine ID: " + rand_hex(32) + "\n"
            "         Boot ID: " + rand_hex(32) + "\n"
            "  Operating System: " + st["os_name"] + "\n"
            "            Kernel: " + st["kernel"] + "\n"
            "      Architecture: x86-64\n"
        )


class command_lscpu(Base):
    def call(self):
        st = self.st()
        self.write(
            f"Architecture:                    x86_64\n"
            f"CPU(s):                          {st['cpu_cores']}\n"
            f"On-line CPU(s) list:             0-{st['cpu_cores']-1}\n"
            f"Model name:                      {st['cpu_model']}\n"
            f"Thread(s) per core:              1\n"
            f"Core(s) per socket:              {st['cpu_cores']}\n"
            f"Socket(s):                       1\n"
            f"Virtualization:                  VT-x\n"
        )


class command_lsblk(Base):
    def call(self):
        st = self.st()
        self.write(
            "NAME   MAJ:MIN RM  SIZE RO TYPE MOUNTPOINTS\n"
            f"sda      8:0    0  {st['disk_root_gb'] + st['disk_var_gb']}G  0 disk\n"
            f"├─sda1   8:1    0   {st['disk_root_gb']}G  0 part /\n"
            f"└─sda2   8:2    0  {st['disk_var_gb']}G  0 part /var\n"
        )


class command_mount(Base):
    def call(self):
        self.write(
            "/dev/sda1 on / type ext4 (rw,relatime)\n"
            "/dev/sda2 on /var type ext4 (rw,relatime)\n"
            "tmpfs on /run type tmpfs (rw,nosuid,nodev,size=327680k)\n"
        )


class command_systemctl(Base):
    def call(self):
        st = self.st()
        args = self.args_str()
        if args[:1] == ["status"]:
            if len(args) == 1:
                self.write("Specify a service name.\n")
                return
            svc = args[1].replace(".service", "")
            for s in st.get("services", []):
                if s["name"] == svc:
                    self.write(
                        f"● {svc}.service - {s['desc']}\n"
                        "   Loaded: loaded (/lib/systemd/system/" + svc + ".service)\n"
                        "   Active: " + s["state"] + " since Tue 2026-03-03 10:11:00 UTC; 4 days ago\n"
                    )
                    return
            self.write(f"Unit {svc}.service could not be found.\n")
            return
        if args[:1] == ["list-units"]:
            lines = []
            for s in st.get("services", []):
                lines.append(f"{s['name']}.service loaded active running {s['desc']}")
            self.write("\n".join(lines) + "\n")
            return
        self.write("Usage: systemctl status <service> | list-units\n")


class command_who(Base):
    def call(self):
        user = current_user(self)
        self.write(f"{user} pts/0 2026-03-05 10:42 ({load_state()['ip']})\n")


class command_w(Base):
    def call(self):
        st = self.st()
        user = current_user(self)
        self.write(
            " 10:44:13 up 12 days,  2:11,  1 user,  load average: 0.21, 0.18, 0.16\n"
            "USER     TTY      FROM             LOGIN@   IDLE   JCPU   PCPU WHAT\n"
            f"{user:<8} pts/0    {st['ip']:<16} 10:42    0.00s  0.04s  0.00s -bash\n"
        )


class command_last(Base):
    def call(self):
        st = self.st()
        lines = [
            f"sysadmin pts/0        10.0.10.15       Tue Mar  5 09:33   still logged in",
            f"deploy   pts/1        10.0.20.45       Mon Mar  4 22:11 - 22:44  (00:33)",
            f"reboot   system boot  {st['kernel']}    Mon Mar  4 21:58   still running",
        ]
        self.write("\n".join(lines) + "\n")


class command_uptime(Base):
    def call(self):
        d, h, m = rand_uptime()
        self.write(f" {10+h:02d}:{m:02d}:13 up {d} days,  {h}:{m:02d},  1 user,  load average: 0.21, 0.18, 0.16\n")


class command_id(Base):
    def call(self):
        st = self.st()
        user = current_user(self)
        if user == "root":
            self.write("uid=0(root) gid=0(root) groups=0(root)\n")
            return
        for u in st.get("users", []):
            if u.get("username") == user:
                uid = u.get("uid", 1000)
                self.write(f"uid={uid}({user}) gid={uid}({user}) groups={uid}({user}),27(sudo),999(docker)\n")
                return
        self.write(f"uid=1000({user}) gid=1000({user}) groups=1000({user})\n")


class command_env(Base):
    def call(self):
        st = self.st()
        user = current_user(self)
        lines = [
            f"USER={user}",
            f"HOME={'/root' if user == 'root' else '/home/' + user}",
            "SHELL=/bin/bash",
            f"HOSTNAME={st['hostname']}",
            "PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
            "TERM=xterm-256color",
            "LANG=en_US.UTF-8",
            "APP_ENV=production",
            f"AWS_DEFAULT_REGION={st['region']}",
        ]
        self.write("\n".join(lines) + "\n")


class command_printenv(command_env):
    pass


class command_journalctl(Base):
    def call(self):
        args = self.args_str()
        unit = "nginx"
        if "-u" in args:
            try:
                unit = args[args.index("-u") + 1].replace(".service", "")
            except Exception:
                unit = "nginx"
        now = datetime.now(UTC)
        lines = []
        for i in range(12, 0, -1):
            ts = (now - timedelta(minutes=i * 7)).strftime("%b %d %H:%M:%S")
            msg = random.choice([
                "Started worker process",
                "Health check passed",
                "Configuration reload complete",
                "Accepted connection from 127.0.0.1",
                "Reload signal received",
            ])
            lines.append(f"{ts} {load_state()['hostname']} {unit}[{random.randint(800,3000)}]: {msg}")
        self.write("\n".join(lines) + "\n")


class command_kubectl(Base):
    def call(self):
        st = self.st()
        args = self.args_str()
        if args[:2] == ["get", "pods"] or args[:3] == ["get", "pods", "-A"]:
            self.write(
                "NAMESPACE     NAME                                READY   STATUS    RESTARTS   AGE\n"
                f"default       {st['api_app']}-6c97d6d6c9-m7v8x   1/1     Running   0          3d\n"
                f"default       {st['api_app']}-6c97d6d6c9-r5n2k   1/1     Running   0          3d\n"
                "kube-system   coredns-565d847f94-9kj2m           1/1     Running   0          28d\n"
            )
            return
        if args[:2] == ["get", "nodes"]:
            self.write(
                "NAME            STATUS   ROLES           AGE   VERSION\n"
                "prod-master-01  Ready    control-plane   28d   v1.29.1\n"
                "prod-worker-01  Ready    worker          28d   v1.29.1\n"
                "prod-worker-02  Ready    worker          28d   v1.29.1\n"
            )
            return
        self.write("kubectl: unsupported subcommand in honeypot\n")


class command_ansible(Base):
    def call(self):
        self.write("Ansible 2.16.4\n")


class command_ansible_playbook(Base):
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


commands = {
    "ps": command_ps,
    "docker": command_docker,
    "ip": command_ip,
    "ifconfig": command_ifconfig,
    "netstat": command_netstat,
    "ss": command_ss,
    "crontab": command_crontab,
    "free": command_free,
    "df": command_df,
    "uname": command_uname,
    "hostnamectl": command_hostnamectl,
    "lscpu": command_lscpu,
    "lsblk": command_lsblk,
    "mount": command_mount,
    "systemctl": command_systemctl,
    "who": command_who,
    "w": command_w,
    "last": command_last,
    "uptime": command_uptime,
    "id": command_id,
    "env": command_env,
    "printenv": command_printenv,
    "journalctl": command_journalctl,
    "kubectl": command_kubectl,
    "ansible": command_ansible,
    "ansible-playbook": command_ansible_playbook,
}
