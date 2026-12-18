# Codex Voice Check-ins

**Give Codex a job by voice, close the call while it works, and talk through the result when it comes back.**

[See how it works](https://ra-yavuz.github.io/codex-call-me-back/) · [Install](#install) · [Why I built it](https://ramazan-yavuz.tr/articles/when-codex-should-hang-up.html) · [Privacy](#privacy-and-limits)

![Illustration of a voice handoff, a test run with voice closed and a follow-up after you answer](docs/callback.svg)

*Scripted animation with compressed timing. The example uses fictional test results.*

I kept going back to the terminal to see whether a job had finished. Leaving voice open would also leave my end of the conversation in a room where other people talk. I wanted to tell Codex to call me back, then carry on with my day.

Codex Voice Check-ins is an **experimental Linux patch for Codex CLI 0.177.4**, with a small Python helper and an explicit `$speak` skill. It uses Codex's native voice session in the same terminal thread. There is no phone number, separate speech service or background listener to run. The terminal must stay open.

## What to try

| In the Codex prompt | What to expect |
| --- | --- |
| `$speak` | Start a conversation. Voice asks if you can hear it. |
| `$speak Explain the last test failure.` | Answer the check-in to hear the explanation and ask follow-ups. |
| `$speak Run the tests and call me back when they finish.` | The agent runs the job in text and opens voice for the result. |
| During a call, ask for a longer job and a callback. | Hear what the agent will do. Voice closes during the work and returns with a short briefing. |
| Ask to hang up. | The model is prompted to say “Voice off.” The terminal recognizes that complete assistant reply and closes after playback. |

Answering keeps the conversation going. About **30 seconds of quiet** ends it. An unanswered opening closes after **20 seconds**, followed by one local chime about a minute later. No redial. Starting another call in that widget or closing the terminal cancels a pending chime. The skill asks the agent to leave the result in chat.

## Install

Use a trusted local x86-64 Linux machine with glibc, a working audio session and a ChatGPT sign-in that supports native Codex voice. Check ordinary `/voice` first, then close it. This is a separate client built from source. Installing the skill alone cannot add the controls to stock Codex.

You need Git, Bash, curl, GNU tar and coreutils, patch, Python 3.10+, Rust via rustup, a C/C++ compiler, CMake, make, pkg-config, protoc, OpenSSL and ALSA development files. Use a recent PulseAudio or PipeWire Pulse server with `pactl` and `paplay`. Allow several GB for Cargo and a substantial first build. Set `CARGO_BUILD_JOBS=4` on a memory-constrained machine.

```sh
git clone https://github.com/ra-yavuz/codex-call-me-back.git
cd codex-call-me-back
rustup toolchain install 1.99.1 --profile minimal
./build
```

The build verifies the pinned archives, patches a fresh [Codex checkout](https://github.com/openai/codex/tree/rust-v0.177.4), uses the matching OpenAI V8 build and voice host, and stages a client under `.build/client`. It leaves your installed Codex executable in place. It shares your normal Codex configuration and sign-in.

Make the skill available to local agents. The following creates a link only if the destination is free. If you already have a skill named `speak`, review it before making changes.

```sh
skills="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills"
ln -sT "$PWD/skills/speak" "$skills/speak"
bin/codex-callback
```

Run the launcher from the checkout, or add its `bin` directory to your PATH. Use `bin/codex-callback resume` to select an existing thread. The launcher enables the local control and starts in text. Type `$speak` **in Codex**, outside the shell. For a first test use a harmless prompt such as `$speak What is two plus two?`

To remove it, close this client and remove the link you created. You can then remove the checkout and its local build directory. Your regular Codex installation and chat history are separate.

## How it works

1. The skill asks the helper to locate exactly one terminal with the current thread ID. The helper checks the default audio sink and sends the update over a local Unix socket.
2. The terminal opens native voice. It supplies a short briefing and asks the model to check for a response before reading the update. The microphone accepts interruptions from the start.
3. The terminal watches transcript events and playback. For a work handoff it waits until the previous reply is quiet, plays the notice and waits for speech to finish before closing.
4. The agent continues the work in the original thread. A follow-up is a fresh voice session with relevant task context. The agent decides when to call back, so the timing depends on the task and the agent following the skill.

### Helper commands

These run in the current Codex task environment. Keep the starting command alive until the call closes. Use standard input for the update and optional task context.

```sh
call-me-back --status
call-me-back --brief <<'UPDATE'
The tests finished. One failed. Want the details?
The failing test expects a different label.
UPDATE
```

During an active call, the agent can use these from another command in the same thread.

```sh
echo 'The expected label is Save.' | call-me-back --say
echo 'I will check the label. Voice will be off. I will call back with the result.' | call-me-back --handoff
call-me-back --stop
```

## Privacy and limits

- Voice is opt-in through the skill. The agent follows this instruction. The local socket has no separate consent prompt. Processes running as your user with access to the socket and thread ID can initiate voice. Use only trusted sessions.
- An incoming check-in opens the microphone **before** you answer. Nearby speech can count as an answer. The availability question does not verify who is speaking. Use text for sensitive updates. OpenAI processes voice and task context. Transcripts can remain in chat.
- Closing the call releases that Codex audio stream. It leaves your system mute setting alone. Speech recognition and model behavior vary. If a spoken hangup fails, use the terminal's voice toggle or the stop command. Check status after any interrupted command.
- [OpenAI's pricing page](https://developers.openai.com/codex/pricing/) separates desktop voice time from task tokens. This project shortens the time connected. It does not measure CLI billing or guarantee a saving.
- A sandbox, remote session or separate app server can block the helper, the audio server or the runtime socket. Use text if the check fails. Keep your normal approval and sandbox settings. If multiple matching clients are open, close duplicates.

## Development

```sh
python3 -m unittest discover -s tests
shellcheck build bin/codex-callback
./build --prepare
```

The first command exercises the real helper against temporary Unix sockets. The last one downloads the pinned source, checks the patch and compiles its timing tests with Rust 2024 support. CI runs these checks without signing in or using a microphone. A full build and a voice-capable account are needed to test actual audio.

## License and disclaimer

An independent project by **Ramazan Yavuz**. This project is unaffiliated with OpenAI. The original tools, artwork and skill use the [MIT license](LICENSE). The Codex patch and upstream code are covered by [Apache 2.0](LICENSE-CODEX). See [NOTICE](NOTICE). Upstream runtime components remain subject to their own terms.

**No warranty. You accept all risk**, including unintended audio capture, disclosure, usage charges, data loss and interrupted work.
