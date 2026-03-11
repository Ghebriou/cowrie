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
