# Command Shell

A local command interpreter provides a compact exercise in parsing, state and path normalization. This project intentionally restricts commands to a virtual demo rather than invoking an operating-system shell.

[![Tests](https://github.com/Ykpern/command-shell/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/command-shell/actions/workflows/tests.yml)

## Quick start

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/command-shell.git
cd command-shell
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Navigate a virtual directory without running commands

The sample lists entries, changes into `docs`, echoes a literal and attempts a root-escaping path plus an unknown command. The latter two are rejected; the virtual working directory stays in `docs`.

`commands` contains text such as virtual listing, directory changes or echo commands.

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "commands": [
    "ls",
    "cd docs",
    "ls",
    "echo hello",
    "cd ../../",
    "unknown"
  ]
}
```

- Core virtual working directory: `"docs"` (`final_cwd`)
- Core rejected commands: `2` (`rejected`)
- Independent parser outcomes and virtual paths: 6 items; first: `{"command": "ls", "cwd": "/", "accepted": true}` (`engineering_analysis.history`)

## Parsing does not grant execution

The shell model interprets a small command vocabulary and keeps virtual current-directory state. The independent parser uses shlex to tokenize strings, checks an explicit allowlist and rejects paths that would escape the virtual root.

Use tokenization and an explicit allowlist, then validate paths against the virtual root. The tool interprets its own small command set and does not pass arbitrary strings to the operating-system shell.

### Non-executing command parser

The virtual parser checks a small command allowlist and normalizes directory components without launching shell programs.

```mermaid
flowchart TD
    START["Initialize virtual root and transcript"] --> A
    A["Command text and virtual cwd"] --> B["Tokenize using shlex"]
    B --> C{"Known nonempty command?"}
    C -->|No| X["Record rejected command"]
    C -->|Yes| D{"Directory change?"}
    D -->|No| E["Record accepted command without executing OS process"]
    D -->|Yes| F{"Exactly one path argument?"}
    F -->|No| X
    F -->|Yes| G["Walk absolute or relative path components"]
    G --> H{"Parent traversal escapes virtual root?"}
    H -->|Yes| X
    H -->|No| I["Update virtual cwd"]
    I --> E
    E --> J{"More commands?"}
    X --> J
    J -->|Yes| A
    J -->|No| K["Transcript and rejection count"]
```

### Source paths

- [`sandbox_shell.py`](sandbox_shell.py) — Replay virtual shell state. Code: `Shell`.
- [`shell_transcript.py`](shell_transcript.py) — Accepted command transcript (scenario orchestration). Code: `base_run`, `run`.
- [`command_parser.py`](command_parser.py) — Validate arguments and virtual paths. Code: `analyze`.

## Try another case

Use a quoted argument, a valid directory change and an invalid traversal to examine the transcript.

## Check the implementation

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_sandbox_shell.py
python test_shell_transcript.py
python test_server.py
python test_command_parser.py
python test_client.py
python test_batch_runner.py
```

[`test_command_parser.py`](test_command_parser.py) checks the sample invariants, including:

```python
self.assertEqual(report['rejected'], 2)
self.assertEqual(report['history'][1]['cwd'], '/docs')
```

## Known limitations

It does not execute arbitrary commands or function as a general shell, and the parser is not a sandbox for running untrusted programs.

<details>
<summary>HTTP and batch tools — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
