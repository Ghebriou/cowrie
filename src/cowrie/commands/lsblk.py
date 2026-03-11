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
