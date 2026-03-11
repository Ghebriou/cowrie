from cowrie.shell.command import HoneyPotCommand
class command_ansible_playbook(HoneyPotCommand):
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
commands = {"ansible-playbook": command_ansible_playbook}
