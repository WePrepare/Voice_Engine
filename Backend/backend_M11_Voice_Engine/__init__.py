"""M11 — Voice & Conversation Engine.

Spec: plan_in_depth/M11_Voice_Engine.md, Revision 2 (§0): browser-first and
free. The interviewer's voice runs in the browser — `@ai/core`'s
`useInterviewerVoice`, which is this module's code living in core because more
than one module speaks. This package is the server half: what has to outlive a
page (the latency ledger, stored audio, misheard flags) and what a browser
cannot do (server ASR with word timestamps).
"""

import os as _os
from pathlib import Path as _Path

# The database sits beside Backend/ wherever the server is started from (2026-12-10, register D2).
# Platform_Core's default, sqlite:///./dev.db, followed the working directory, so a server started
# from another folder came up on a new, empty database. Set before Platform_Core reads it, which is
# at its first import; DATABASE_URL, when set, still wins.
_os.environ.setdefault(
    "DATABASE_URL", f"sqlite:///{(_Path(__file__).resolve().parent.parent / 'dev.db').as_posix()}"
)


MODULE_ID = "M11"

__all__ = ["MODULE_ID"]
