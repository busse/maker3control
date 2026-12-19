import pytest

from maker3.freeknife import OfflineSession


@pytest.fixture(params=[False, True])
def session(request):
    return OfflineSession(bytes(32), peer_credential=bytes(32), two_byte_length=request.param)


def test_no_commands_on_mismatch():
    with pytest.raises(PermissionError):
        OfflineSession(bytes(32), peer_credential=b"x" * 32)


def test_status(session):
    status = session.parse_status(session.mock_reply(b"\x60\x02\x01"))
    assert status["notMoving"] == status["materialLoaded"] == 1
    assert sum(status.values()) == 2
    with pytest.raises(ValueError):
        session.parse_status(session.mock_reply(b"\x60\x02"))
    with pytest.raises(ValueError):
        session.parse_status(session.mock_reply(bytes(3)))


def test_reject_bad_frames(session):
    good = session.mock_reply(b"abc")
    assert session.response(good) == b"abc"
    unflagged = bytes([good[0] & 127]) + good[1:]
    for packet in (b"", good[:-1], good + b"x", unflagged, b"\x81x"):
        with pytest.raises(ValueError):
            session.response(packet)


def test_size_limits(session):
    with pytest.raises(ValueError):
        session.command(b"")
    with pytest.raises(ValueError):
        session.command(bytes(32768))
    with pytest.raises(ValueError):
        session.mock_reply(bytes(256))


def test_short_header_capacity():
    client = OfflineSession(bytes(32), peer_credential=bytes(32))
    assert len(client.command(bytes(109))) == 113
    with pytest.raises(ValueError):
        client.command(bytes(110))
