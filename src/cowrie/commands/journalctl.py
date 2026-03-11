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
