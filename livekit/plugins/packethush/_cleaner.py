"""Cleans chunks of any length over one packethush session, by the route with the least delay."""

from typing import Any


class Cleaner:
    """Returns every chunk of 16-bit mono PCM at the length it went in.

    Whole 20 ms frames go through ``process_frame()``, which holds nothing back. The first chunk of
    another length moves the session to ``process()`` for the rest of the call: it takes any length
    and adds one frame (20 ms) of delay.
    """

    def __init__(self, session: Any) -> None:
        """Initialize the cleaner.

        Args:
            session: A ``packethush`` session.
        """
        self._session = session
        self._frame_bytes = 2 * session.frame_samples
        self._whole_frames = True

    def clean(self, audio: bytes) -> bytes:
        """Clean one chunk.

        Args:
            audio: The caller's audio, any length.

        Returns:
            The cleaned audio, at the same length.
        """
        n = self._frame_bytes
        if len(audio) % n:
            self._whole_frames = False
        if not self._whole_frames:
            return bytes(self._session.process(audio))
        return b"".join(
            self._session.process_frame(audio[i : i + n]) for i in range(0, len(audio), n)
        )
