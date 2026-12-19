import io

import pytest

from maker3.framing import encode_frame, read_frame, write_frame
from maker3.offline import check_status, _MockProfile
from maker3.session import open_session, EncryptedSessionUnavailable


def test_external_keys():
    assert check_status(b"test", simulator_key=b"test") == "simulated-idle"
    with pytest.raises(PermissionError):
        check_status(b"wrong", simulator_key=b"test")
    with pytest.raises(ValueError):
        check_status(b"", simulator_key=b"test")


def test_no_hardware_writes():
    stream = io.BytesIO()
    with pytest.raises(EncryptedSessionUnavailable):
        open_session(stream, key=b"test")
    with pytest.raises(TypeError):
        open_session(stream, key=b"test", profile=_MockProfile())
    assert stream.getvalue() == b""


def test_short_writes_and_consecutive_frames():
    class Slow(io.BytesIO):
        def write(self, data):
            return super().write(data[:2])
    stream = Slow()
    write_frame(stream, b"abc")
    assert stream.getvalue() == bytes.fromhex("cc 01 03 00 00 00 61 62 63")
    write_frame(stream, b"")
    stream.seek(0)
    assert read_frame(stream) == b"abc"
    assert read_frame(stream) == b""


def test_limits_and_errors():
    assert read_frame(io.BytesIO(encode_frame(bytes(65535)))) == bytes(65535)
    with pytest.raises(ValueError):
        encode_frame(bytes(65536))
    with pytest.raises(TimeoutError):
        read_frame(io.BytesIO(encode_frame(b"x")[:-1]))
    with pytest.raises(ValueError):
        read_frame(io.BytesIO(bytes(6)))
