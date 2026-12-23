from types import SimpleNamespace

import pytest
from conftest import FakeEngine
from livekit.agents import Plugin

from livekit import rtc
from livekit.plugins import packethush
from livekit.plugins.packethush import _engine


def frame(rate, ms=20, channels=1, value=1000):
    n = rate * ms // 1000
    return rtc.AudioFrame(value.to_bytes(2, "little") * n * channels, rate, channels, n)


@pytest.mark.parametrize("rate", [8000, 16000, 24000, 48000])
@pytest.mark.parametrize("ms", [10, 20, 50])
def test_every_frame_keeps_its_size(engine, rate, ms):
    p = packethush.PacketHushProcessor(engine=engine)
    for _ in range(40):
        out = p._process(frame(rate, ms))
        assert (out.sample_rate, out.num_channels) == (rate, 1)
        assert out.samples_per_channel == rate * ms // 1000
    assert bytes(out.data) != bytes(frame(rate, ms).data)
    assert p.session.sample_rate == (rate if rate in (8000, 16000) else 16000)
    session = p.session
    p._close()
    assert session.closed and p.session is None


def test_whole_frames_take_the_route_with_less_delay(engine):
    a, b = (packethush.PacketHushProcessor(engine=engine) for _ in range(2))
    a._process(frame(16000, 20))
    b._process(frame(16000, 50))
    assert a.session.routes == ["frame"] and b.session.routes == ["any"]


def test_off_and_on(engine):
    p, x = packethush.PacketHushProcessor(engine=engine), frame(16000)
    p.enabled = False
    assert p._process(x) is x
    p.enabled = True
    assert p._process(x) is not x


def test_audio_is_never_dropped(engine):
    p, x, stereo = packethush.PacketHushProcessor(engine=engine), frame(16000), frame(16000, 20, 2)
    assert p._process(stereo) is stereo
    p._process(x)
    p.session.fail = True
    assert p._process(x) is x
    p.session.fail = False
    p.session.passthrough = True
    assert p._process(x).samples_per_channel == x.samples_per_channel


def test_a_session_per_track_on_one_engine(monkeypatch):
    monkeypatch.setattr(_engine, "packethush", SimpleNamespace(Engine=FakeEngine))
    monkeypatch.setattr(_engine, "_shared", None)
    select = packethush.noise_cancellation()
    a, b = select(None), select(None)
    a._process(frame(16000))
    b._process(frame(16000))
    assert a.session is not b.session and len(_engine._shared.sessions) == 2


def test_missing_sdk_says_where_to_get_it(monkeypatch):
    monkeypatch.setattr(_engine, "packethush", None)
    with pytest.raises(ImportError, match="packethush.ai/access"):
        packethush.noise_cancellation()


def test_registered():
    assert "livekit.plugins.packethush" in [p.package for p in Plugin.registered_plugins]
