import shlex
from pathlib import Path

class Shell:

    def __init__(self, cwd=None):
        self.cwd = Path(cwd or '.').resolve()

    def run(self, line):
        parts = shlex.split(line)
        if not parts:
            return ''
        cmd, *args = parts
        if cmd == 'pwd':
            return str(self.cwd)
        if cmd == 'echo':
            return ' '.join(args)
        if cmd == 'ls':
            return '\n'.join(sorted((p.name for p in self.cwd.iterdir())))
        if cmd == 'cd':
            p = (self.cwd / args[0]).resolve()
            if not p.is_dir():
                raise NotADirectoryError(p)
            self.cwd = p
            return str(p)
        raise ValueError('Unsupported command')
if __name__ == '__main__':
    s = Shell()
    while True:
        try:
            line = input('mini> ')
            if line == 'exit':
                break
            print(s.run(line))
        except (EOFError, KeyboardInterrupt):
            break
        except (ValueError, OSError, IndexError) as e:
            print(e)
