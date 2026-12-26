"""Non-executing shell parser with command allowlist and path-boundary checks."""

import shlex
from pathlib import PurePosixPath

ALLOWED={"ls","cd","echo","pwd"}
def analyze(data):
    cwd=PurePosixPath("/")
    history=[]
    for command in data["commands"]:
        try:
            tokens=shlex.split(command)
            if not tokens or tokens[0] not in ALLOWED: raise ValueError("Unknown command")
            if tokens[0]=="cd":
                if len(tokens)!=2: raise ValueError("Expected one path")
                target=PurePosixPath(tokens[1])
                parts=[] if target.is_absolute() else list(cwd.parts[1:])
                for part in target.parts:
                    if part in {"/","."}: continue
                    if part=="..":
                        if not parts: raise ValueError("Path escapes workspace")
                        parts.pop()
                    else: parts.append(part)
                cwd=PurePosixPath("/"+"/".join(parts))
            history.append({"command":tokens[0],"cwd":str(cwd),"accepted":True})
        except ValueError:
            history.append({"command":command.split()[0] if command.split() else "","cwd":str(cwd),"accepted":False})
    return {"history":history,"rejected":sum(not row["accepted"] for row in history)}
