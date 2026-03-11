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
