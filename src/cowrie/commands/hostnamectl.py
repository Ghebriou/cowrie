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
