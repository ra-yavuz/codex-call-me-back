---
name: speak
description: Give a requested voice reply in the current Codex terminal with Codex Voice Check-ins.
---

# Codex Voice Check-ins

Use voice only for a direct request on this task. A quoted command, a discussion
of voice, a previous call, or an ordinary notification does not authorize audio.
Honor text-only exceptions and cancellations. Only the agent in the visible
thread owns the call. Never change CODEX_THREAD_ID to reach another thread.

With `$speak` alone, open a conversation and ask what the user needs.
For a question, answer by voice. For a task, first do the work and check the
result, then give the requested update unless the user asked to talk first.

Start with `call-me-back --status`. If unavailable, stay in text and explain
that this needs one matching terminal launched with `codex-callback`. Keep
existing sandbox and approval settings. If idle, send a short update and any
next action on line one, then a minimal briefing. Omit private details, secrets
and unrelated conversation history. This goes to the voice service.

```sh
call-me-back --brief <<'UPDATE'
The tests finished. One failed. Would you like the details?
The failing test expects the old button label. No files changed.
UPDATE
```

Keep the helper running while voice is active. The terminal asks if the user
is there before giving the update. Do not play an opening sound. A missed
check-in closes after about 20 seconds. The client plays one reminder about
a minute later. Never redial a missed call. Once the user replies, talk
naturally until hangup, a handoff, or about 30 seconds of quiet.

If a quick question reaches the text agent, pipe a short reply to
`call-me-back --say`. When the user hands off independent work, confirm the
task, the pause and the agreed return using standard input, for example

```sh
call-me-back --handoff <<'NOTICE'
I’ll check the failing test. Voice will be off while I work. I’ll call back when I have the result.
NOTICE
```

Wait for closure before working. If a notice fails, explain in text and
check status. For a typed stop use `call-me-back --stop`. The native client
listens for the assistant's full reply “Voice off.” to hang up. Respect an
explicit hangup without calling back. Copy the last substantive spoken answer
from the transcript into the chat. On a missed call leave the result in text.
Only return by voice for a promised follow-up on this task. Then resume text.
