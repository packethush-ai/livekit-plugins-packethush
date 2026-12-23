# livekit-plugins-packethush

[packethush](https://packethush.ai) voice isolation for [LiveKit Agents](https://github.com/livekit/agents): your agent hears the caller, not the room.

It goes where noise cancellation goes. It keeps the caller's voice and removes other voices and noise before VAD, turn detection and speech recognition. It runs on CPU inside your agent's process, so it works on self-hosted LiveKit too.

On 1,152 Hindi test calls with a second voice, transcribed by Deepgram nova-3 ([how we measured](https://packethush.ai/benchmarks)):

| | Before | After |
| --- | --- | --- |
| Word error rate | 0.709 | 0.488 |
| Words the caller never said, per call | 17.9 | 6.5 |

> Maintained by [packethush](https://packethush.ai), the company behind the SDK.

## Installation

```bash
uv add livekit-plugins-packethush
```

The plugin needs the packethush SDK, which is **not on PyPI**. [Start a free trial](https://packethush.ai/access) (10,000 minutes, 30 days) to get the wheel, the model file and a licence key:

```bash
uv pip install packethush-<version>-py3-none-<platform>.whl
export PACKETHUSH_LICENSE_KEY=...
export PACKETHUSH_MODEL=/path/to/model.phe
```

Python 3.10 or later, on Linux (x86-64, ARM64) or macOS (Apple silicon). No GPU.

## Usage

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

Every participant's track gets its own session.

- **Sample rates:** 8000 and 16000 Hz are cleaned as they are, so set `sample_rate=16000`. LiveKit's default, 24000 Hz, is resampled to 16000 Hz and back.
- **Delay:** 12 ms at 8 kHz, 16 ms at 16 kHz, when audio arrives in whole 20 ms frames. LiveKit sends 50 ms by default, which adds 20 ms, so set `frame_size_ms=20`.
- **Never drops audio:** while the licence activates, above the licensed number of calls, or after an error, audio passes through unchanged and the reason is logged.
- **Your own engine:** pass `noise_cancellation(engine=...)` a `packethush.Engine`. By default all tracks share one per process, made from the environment.

## Example

[`examples/voice_agent.py`](examples/voice_agent.py) is a full agent with Deepgram, OpenAI and Cartesia:

```bash
uv add "livekit-agents[deepgram,openai,cartesia,silero]"
python examples/voice_agent.py dev
```

## Compatibility

Tested with livekit-agents 1.9.7 and 1.8.10, and packethush 0.6.5.

## Links

[Hear it](https://packethush.ai/hear) · [Benchmarks](https://packethush.ai/benchmarks) · [Pricing](https://packethush.ai/pricing) · [Pipecat filter](https://github.com/packethush-ai/pipecat-packethush)

This plugin is Apache-2.0. The packethush SDK has its own licence.
