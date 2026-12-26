from sandbox_shell import Shell
from tempfile import TemporaryDirectory
from pathlib import Path
with TemporaryDirectory() as d:
    (Path(d) / 'folder').mkdir()
    s = Shell(d)
    assert s.run('ls') == 'folder'
    assert s.run('echo "hello world"') == 'hello world'
    assert s.run('cd folder').endswith('folder')
print('Shell tests passed')
