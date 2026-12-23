"""packethush voice isolation for LiveKit Agents."""

from livekit.agents import Plugin

from .log import logger
from .processor import PacketHushProcessor, noise_cancellation
from .version import __version__

__all__ = ["PacketHushProcessor", "noise_cancellation", "__version__"]


class PacketHushPlugin(Plugin):
    """Registers the plugin with LiveKit Agents."""

    def __init__(self) -> None:
        super().__init__(__name__, __version__, __package__ or __name__, logger)


Plugin.register_plugin(PacketHushPlugin())
