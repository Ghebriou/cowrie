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
