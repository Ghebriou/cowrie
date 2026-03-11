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
