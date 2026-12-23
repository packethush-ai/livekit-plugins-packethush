"""packethush voice isolation as a LiveKit audio frame processor."""

from __future__ import annotations

from typing import Any

from livekit import rtc

from ._cleaner import Cleaner
from ._engine import require_sdk, shared_engine
from .log import logger

NATIVE_RATES = (8000, 16000)


class PacketHushProcessor(rtc.FrameProcessor[rtc.AudioFrame]):
    """Keep the caller's voice and remove other voices and noise, before VAD and STT.

    One processor holds one packethush session, for one audio track. ``noise_cancellation()``
    makes a new one for every track.

    Frames at 8000 and 16000 Hz are cleaned as they are. Other rates are resampled to 16000 Hz
    and back. Every frame keeps its size. Mono only: other channel counts pass through.

    The caller's audio is never dropped: while the licence is activating, above the licensed
    number of calls, or after an error, it passes through unchanged and the reason is logged once.
    """

    def __init__(self, *, engine: Any = None) -> None:
        """Initialize the processor.

        Args:
            engine: A ``packethush.Engine``. By default all processors share one per process,
                made from ``PACKETHUSH_LICENSE_KEY`` and ``PACKETHUSH_MODEL``.

        Raises:
            ImportError: If the packethush SDK is not installed.
        """
        if engine is None:
            require_sdk()
        self._engine = engine
        self._enabled = True
        self._session: Any = None
        self._cleaner: Cleaner | None = None
        self._rate = 0
        self._to_16k: rtc.AudioResampler | None = None
        self._from_16k: rtc.AudioResampler | None = None
        self._ready = bytearray()
        self._passing = False
        self._warned: set[str] = set()

    @property
    def enabled(self) -> bool:
        """Whether the audio is cleaned."""
        return self._enabled

    @enabled.setter
    def enabled(self, value: bool) -> None:
        self._enabled = value

    @property
    def session(self) -> Any:
        """The packethush session of this track, or None before its first frame."""
        return self._session

    def _process(self, frame: rtc.AudioFrame) -> rtc.AudioFrame:
        if not self._enabled:
            return frame
        if frame.num_channels != 1:
            self._warn("channels", f"mono only, passing {frame.num_channels} channels through")
            return frame
        try:
            if self._session is None or frame.sample_rate != self._rate:
                self._open(frame.sample_rate)
            cleaned = self._clean(frame)
        except Exception as e:
            self._warn("error", f"could not clean this audio, passing it through: {e}")
            return frame
        self._log_passthrough()
        return rtc.AudioFrame(cleaned, frame.sample_rate, 1, frame.samples_per_channel)

    def _close(self) -> None:
        if self._session is not None:
            self._session.close()
        self._session = self._cleaner = self._to_16k = self._from_16k = None
        self._ready.clear()

    def _open(self, rate: int) -> None:
        self._close()
        engine = self._engine or shared_engine()
        self._rate = rate
        if rate in NATIVE_RATES:
            self._session = engine.session(sample_rate=rate)
            self._cleaner = Cleaner(self._session)
            return
        self._session = engine.session(sample_rate=16000)
        self._to_16k = rtc.AudioResampler(rate, 16000)
        self._from_16k = rtc.AudioResampler(16000, rate)
        self._ready += bytes(2 * (rate // 100))  # 10 ms ahead, so the resamplers never run dry
        logger.info("packethush: resampling %d Hz to 16000 Hz and back", rate)

    def _clean(self, frame: rtc.AudioFrame) -> bytes:
        if self._cleaner is not None:
            return self._cleaner.clean(bytes(frame.data))
        assert self._to_16k is not None and self._from_16k is not None
        for f in self._to_16k.push(frame):
            y = self._session.process(bytes(f.data))
            for g in self._from_16k.push(rtc.AudioFrame(y, 16000, 1, len(y) // 2)):
                self._ready += bytes(g.data)
        size = 2 * frame.samples_per_channel
        if len(self._ready) < size:
            self._ready[:0] = bytes(size - len(self._ready))
        out = bytes(self._ready[:size])
        del self._ready[:size]
        return out

    def _log_passthrough(self) -> None:
        if self._session.passthrough == self._passing:
            return
        self._passing = self._session.passthrough
        if self._passing:
            state = (self._engine or shared_engine()).info().state
            logger.warning("packethush: audio passes through unchanged (licence: %s)", state)
        else:
            logger.info("packethush: cleaning")

    def _warn(self, key: str, message: str) -> None:
        if key not in self._warned:
            self._warned.add(key)
            logger.warning("packethush: %s", message)


def noise_cancellation(*, engine: Any = None) -> Any:
    """Voice isolation for ``AudioInputOptions(noise_cancellation=...)``.

    Args:
        engine: A ``packethush.Engine``. By default all tracks share one per process, made from
            ``PACKETHUSH_LICENSE_KEY`` and ``PACKETHUSH_MODEL``.

    Returns:
        A selector that gives every participant's track its own processor.

    Raises:
        ImportError: If the packethush SDK is not installed.
    """
    if engine is None:
        require_sdk()

    def select(params: Any) -> PacketHushProcessor:
        return PacketHushProcessor(engine=engine)

    return select
