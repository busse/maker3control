"""The session boundary must stay closed: no code path transmits a job."""

import pytest

from maker3.session import EncryptedSessionUnavailable, open_session


class _NullStream:
    def write(self, data: bytes) -> int:
        raise AssertionError("nothing should be written to the machine")

    def read(self, size: int) -> bytes:
        raise AssertionError("nothing should be read from the machine")

    def close(self) -> None:
        pass


def test_open_session_refuses():
    with pytest.raises(EncryptedSessionUnavailable):
        open_session(_NullStream())
