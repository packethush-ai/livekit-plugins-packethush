"""A stand-in for the packethush SDK (it is not on PyPI), so these tests run anywhere."""

import pytest


class FakeSession:
    def __init__(self, sample_rate):
        self.sample_rate = sample_rate
        self.frame_samples = sample_rate // 50
        self.routes = []
        self.closed = self.passthrough = self.fail = False

    def process_frame(self, data):
        assert len(data) == 2 * self.frame_samples
        return self.process(data, "frame")

    def process(self, data, route="any"):
        if self.fail:
            raise RuntimeError("no")
        self.routes.append(route)
        return bytes(b ^ 0x01 for b in data)  # same length, visibly processed

    def close(self):
        self.closed = True


class FakeEngine:
    def __init__(self, **kwargs):
        self.kwargs, self.sessions, self.state = kwargs, [], "active"

    def session(self, sample_rate):
        self.sessions.append(FakeSession(sample_rate))
        return self.sessions[-1]

    def info(self):
        return self


@pytest.fixture
def engine():
    return FakeEngine()
