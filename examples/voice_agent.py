"""A LiveKit agent that hears the caller, not the room.

    python examples/voice_agent.py dev

Needs LIVEKIT_URL, LIVEKIT_API_KEY, LIVEKIT_API_SECRET, DEEPGRAM_API_KEY, OPENAI_API_KEY,
CARTESIA_API_KEY, PACKETHUSH_LICENSE_KEY and PACKETHUSH_MODEL.
"""

from dotenv import load_dotenv
from livekit.agents import Agent, AgentServer, AgentSession, JobContext, cli, room_io

from livekit.plugins import cartesia, deepgram, openai, packethush, silero

load_dotenv()

server = AgentServer()


@server.rtc_session()
async def entrypoint(ctx: JobContext):
    session = AgentSession(
        vad=silero.VAD.load(),
        stt=deepgram.STT(model="nova-3"),
        llm=openai.LLM(model="gpt-4o-mini"),
        tts=cartesia.TTS(),
    )
    await session.start(
        agent=Agent(instructions="You are a helpful assistant on a phone call. Be brief."),
        room=ctx.room,
        room_options=room_io.RoomOptions(
            audio_input=room_io.AudioInputOptions(
                sample_rate=16000,
                frame_size_ms=20,
                noise_cancellation=packethush.noise_cancellation(),
            )
        ),
    )
    await session.generate_reply(instructions="Greet the caller.")


if __name__ == "__main__":
    cli.run_app(server)
