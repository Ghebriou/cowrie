from cowrie.shell.command import HoneyPotCommand
class command_mount(HoneyPotCommand):
    def call(self):
        self.write("/dev/sda1 on / type ext4 (rw,relatime)\n/dev/sda2 on /var type ext4 (rw,relatime)\ntmpfs on /run type tmpfs (rw,nosuid,nodev,size=327680k)\n")
commands = {"mount": command_mount}
