from cowrie.shell.command import HoneyPotCommand
class command_ansible(HoneyPotCommand):
    def call(self):
        self.write("Ansible 2.16.4\n")
commands = {"ansible": command_ansible}
