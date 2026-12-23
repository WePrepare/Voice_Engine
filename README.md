# M11 · Voice and Conversation Engine

Interviews are spoken, and spoken interaction is a timing problem before it is an AI problem. This module owns the loop: hearing the student, deciding when they have finished, speaking the interviewer's line in a persona's voice, and stopping within 350 ms when the student starts talking. It is a latency-engineering module.

| | |
|---|---|
| Ports | API 8111 · web 5211 · WebSocket 8211 (reserved) ([PORTS.txt](PORTS.txt)) |
| Spec | [plan_in_depth/M11_Voice_Engine.md](plan_in_depth/M11_Voice_Engine.md) (Revision 2: browser-first and free) |
| Status | [plan_in_depth/M11_Voice_Engine_TODO.md](plan_in_depth/M11_Voice_Engine_TODO.md) |

Nothing upstream is needed to boot, test or run. [`/v1/deps`](dependencies.txt) says whether M06 is up.

## Run

```bat
cd Backend && python -m venv .venv && .venv\Scripts\python -m pip install -e ".[dev,tts]" && cd ..
start_voice.bat
cd Backend && python -m pytest
```

Tests need no network and no API key.

## Where the code lives

| Half | Where | Why |
|---|---|---|
| The interviewer's voice in the browser (choosing a voice per persona, speaking a sentence at a time, stopping, the mouth) | `src/voice/` in [`@ai/core`](https://github.com/WePrepare/Platform_Core), since v0.14.0 | More than one module speaks. A copy per module drifts. Changes are planned here and released through core |
| What outlives a page: the latency ledger, stored audio, server ASR with word timestamps | `Backend/backend_M11_Voice_Engine` | This repo |
| M11's own screens (`/voice`) | `Frontend/frontend_M11_Voice_Engine` | This repo, mounted by Platform_Shell |

## Status

Days 1 and 2 of the Revision 2 build order are done: the frame and the latency ledger.

- **Voice check** (`/voice`): plays each M06 interviewer in the browser voice chosen for them, flags when several share one voice, and plays a sample voice if M06 is down.
- **Identity guard** on the router, via `ai_core.guard`.
- **Own route noun** (`/v1/voice`), checked by a test against Platform_Shell's proxy table.
- **Latency ledger**: the browser records marks for each spoken line and `POST/GET /v1/voice/{session_id}/timings` stores them. Staff see p50 and p95 per stage against budget.

First live numbers (headless Edge, online voice, real model): answer sent to first audio 1.1 to 1.4 s (target 1.2 s at p95, so over); a page's first line takes 2 to 3 s because of the online voice's cold start; a stop takes 6 to 9 ms.

Next: browser VAD barge-in (day 3).

## Layout

```
Backend/backend_M11_Voice_Engine/
  app.py            FastAPI app, /health, /status
  router.py         /v1 routes
  access.py         identity at router level
  models.py         latency ledger table
  ledger.py         marks to stages; the targets
  dependencies.py   upstream probing from module.json
  tests/
Frontend/frontend_M11_Voice_Engine/
  src/routes.tsx    /voice
  src/components/   VoiceCheck, LatencyLedger (staff)
scripts/            launcher
plan_in_depth/      spec and TODO
```
