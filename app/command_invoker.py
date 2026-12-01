from command import Command

class CommandInvoker:
    def run(self, command: Command):
        print(f"  [CMD] {type(command).__name__}")
        return command.execute()