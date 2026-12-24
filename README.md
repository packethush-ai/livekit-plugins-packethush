<div align="center">

<a href="https://packethush.ai"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/packethush-ai/livekit-plugins-packethush/main/assets/packethush-wordmark-white.png"><img alt="packethush" src="https://raw.githubusercontent.com/packethush-ai/livekit-plugins-packethush/main/assets/packethush-wordmark.png" width="300"></picture></a>

### Your LiveKit agent hears the caller, not the room.

[![PyPI](https://img.shields.io/pypi/v/livekit-plugins-packethush?color=FF4D1A)](https://pypi.org/project/livekit-plugins-packethush/) [![Python](https://img.shields.io/badge/python-3.10%2B-3776AB)](https://pypi.org/project/livekit-plugins-packethush/) [![Tests](https://github.com/packethush-ai/livekit-plugins-packethush/actions/workflows/tests.yml/badge.svg)](https://github.com/packethush-ai/livekit-plugins-packethush/actions/workflows/tests.yml) [![License](https://img.shields.io/badge/license-Apache--2.0-blue)](https://github.com/packethush-ai/livekit-plugins-packethush/blob/main/LICENSE)

**[Hear it](https://packethush.ai/hear)** · **[Try it yourself](https://try.packethush.ai/)** · [Benchmarks](https://packethush.ai/benchmarks) · [Get Model and SDK](https://packethush.ai/access)

</div>

# 🎧 Voice isolation for LiveKit Agents

**livekit-plugins-packethush** brings [packethush](https://packethush.ai) to [LiveKit Agents](https://github.com/livekit/agents). It goes where noise cancellation goes: it keeps the caller's voice and removes other voices and noise before VAD, turn detection and speech recognition. Your agent answers only what the caller said, not the room.

> Already on LiveKit Agents? It is one line: `noise_cancellation=packethush.noise_cancellation()`.

## 🚀 Why packethush

- **Removes voices, not only noise.** A second person beside the caller or across the room is removed, with traffic, fans and crowds.
- **Built for phone calls.** 8 and 16 kHz audio, cleaned at its own rate in 20 ms frames.
- **Fast.** Causal. It adds 12 ms at 8 kHz and 16 ms at 16 kHz.
- **Light.** CPU only, no GPU. 320 calls at 8 kHz on one 8-vCPU server.
- **Every Indian language, and English.** No language setting.
- **On your servers.** It runs inside your agent's process, so it works on self-hosted LiveKit too. Audio never leaves your network.
- **Never drops audio.** If anything goes wrong, audio passes through unchanged.

## 📊 Results

1,152 Hindi test calls at 8 kHz with a second voice 0 to 15 dB below the caller, transcribed by Deepgram nova-3:

| | Before | After |
| --- | --- | --- |
| Word error rate | 0.709 | **0.488** |
| Words the caller never said, per call | 17.9 | **6.5** |

With the caller alone it changes nothing measurable: 0.272 before, 0.273 after (161 recordings).

[How we measured](https://packethush.ai/benchmarks) · [Open Call Benchmark](https://huggingface.co/datasets/packethush-ai/open-call-hindi-v1): the calls, our output, the transcripts and the scoring script.

## ⚡ Quickstart

**1. Install the plugin**

```bash
uv add livekit-plugins-packethush
```

**2. Get the SDK.** The plugin runs on the packethush SDK, which is not on PyPI. Click [Get Model and SDK](https://packethush.ai/access) for a free trial (30,000 minutes, 30 days) with the wheel, the model file and a licence key:

```bash
uv pip install packethush-<version>-py3-none-<platform>.whl
export PACKETHUSH_LICENSE_KEY=...
export PACKETHUSH_MODEL=/path/to/model.phe
```

**3. Add it to your session.** Every participant's track gets its own session:

```python
from livekit.agents import room_io
from livekit.plugins import packethush

await session.start(
    agent=MyAgent(),
    room=ctx.room,
    room_options=room_io.RoomOptions(
        audio_input=room_io.AudioInputOptions(
            sample_rate=16000,
            frame_size_ms=20,
            noise_cancellation=packethush.noise_cancellation(),
        )
    ),
)
```

## ⚙️ Options

- **Sample rates:** 8000 and 16000 Hz are cleaned as they are, so set `sample_rate=16000`. LiveKit's default, 24000 Hz, is resampled to 16000 Hz and back.
- **Delay:** 12 ms at 8 kHz and 16 ms at 16 kHz when audio arrives in whole 20 ms frames. LiveKit sends 50 ms by default, which adds 20 ms, so set `frame_size_ms=20`.
- **Pass-through:** while the licence activates, above the licensed number of calls, or after an error, audio passes through unchanged and the reason is logged.
- **Your own engine:** pass `noise_cancellation(engine=...)` a `packethush.Engine`. By default all tracks share one per process, made from the environment.

## 🧪 Example

[`voice_agent.py`](https://github.com/packethush-ai/livekit-plugins-packethush/blob/main/examples/voice_agent.py) is a full voice agent with Deepgram, OpenAI and Cartesia:

```bash
uv add "livekit-agents[deepgram,openai,cartesia,silero]"
python examples/voice_agent.py dev
```

## ✅ Compatibility

- **Python:** 3.10 or later
- **Platforms:** Linux (x86-64, ARM64), macOS (Apple silicon). No GPU.
- **Tested with:** livekit-agents 1.9.7 and 1.8.10, packethush 0.6.5

## 🧩 More from packethush

- [pipecat-packethush](https://github.com/packethush-ai/pipecat-packethush): the same voice isolation for Pipecat.
- [packethush on Hugging Face](https://huggingface.co/packethush-ai/packethush-voice-isolation): the model card and a demo call.
- [Open Call Benchmark (Hindi)](https://huggingface.co/datasets/packethush-ai/open-call-hindi-v1): open calls, outputs and scoring.
- SDKs for Python, Go, Rust and C, and a FreeSWITCH module: [packethush.ai](https://packethush.ai).

## 🛟 Getting help

- **Questions:** `hello@packethush.ai`
- **A bug in this plugin:** [open an issue](https://github.com/packethush-ai/livekit-plugins-packethush/issues)

## 📄 License

This plugin is Apache-2.0. The packethush SDK and model have their own commercial licence. Maintained by [packethush](https://packethush.ai).
