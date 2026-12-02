from __future__ import annotations

import subprocess

# A tmux server that stops answering must not freeze the GTK main loop forever.
TIMEOUT_SECONDS = 3.0

# Same code as `timeout(1)`, so callers can treat it like any other failure.
TIMEOUT_RETURNCODE = 124


def run(argv: list[str], **kwargs) -> subprocess.CompletedProcess:
    kwargs.setdefault("timeout", TIMEOUT_SECONDS)
    try:
        return subprocess.run(argv, **kwargs)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(argv, TIMEOUT_RETURNCODE, stdout="", stderr="")
