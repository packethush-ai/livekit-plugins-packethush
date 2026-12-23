"""One packethush engine per process, shared by every processor that is not given its own."""

import threading

try:
    import packethush
except ImportError:
    packethush = None

NO_SDK = (
    "The packethush SDK is not installed. It is not on PyPI: get it with a free trial at "
    "https://packethush.ai/access, then `pip install packethush-<version>-py3-none-<platform>.whl`."
)

_lock = threading.Lock()
_shared = None


def require_sdk() -> None:
    """Raise an ImportError that says where to get the SDK, when it is missing."""
    if packethush is None:
        raise ImportError(NO_SDK)


def shared_engine():
    """Return the process-wide engine, made on first use from the environment.

    It does not wait for the licence: audio passes through unchanged for the moment that takes.
    """
    global _shared
    require_sdk()
    with _lock:
        if _shared is None:
            _shared = packethush.Engine(wait=0)
        return _shared
