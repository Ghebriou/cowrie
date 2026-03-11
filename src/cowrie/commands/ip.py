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
