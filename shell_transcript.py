"""Replay a safe command session in an isolated temporary tree, capture working-directory transitions, stdout and rejected commands."""
from tempfile import TemporaryDirectory
from pathlib import Path
from sandbox_shell import Shell

def base_run(data):
    with TemporaryDirectory() as d:
        root = Path(d)
        (root / 'docs').mkdir()
        (root / 'docs' / 'sample.txt').write_text('demo')
        shell = Shell(root)
        trace = []
        for command in data['commands']:
            try:
                tokens = __import__('shlex').split(command)
                if tokens and tokens[0] == 'cd' and (len(tokens) != 2 or not (shell.cwd / tokens[1]).resolve().is_relative_to(root)):
                    raise ValueError('Virtual session boundary')
                output = shell.run(command).replace(str(root), '<workspace>')
                trace.append({'command': command, 'output': output, 'status': 'ok'})
            except (ValueError, OSError, IndexError) as exc:
                trace.append({'command': command, 'status': 'rejected', 'reason': str(exc)})
        return {'trace': trace, 'final_cwd': str(shell.cwd.relative_to(root)), 'rejected': sum((r['status'] == 'rejected' for r in trace))}


from command_parser import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data)}
