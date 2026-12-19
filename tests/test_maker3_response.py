"""Maker 3 response tests use only the in-memory connection."""
import json

import pytest

from maker3 import cli, freeknife as fk
from maker3.transport import SerialTransport

KEY = bytes(range(32))
BODY = bytes.fromhex("60 02 01 12 34 89 ab cd ef")
ARGS = ["status", "--offline", "--profile", "maker3"]


@pytest.fixture(autouse=True)
def forbid_serial(monkeypatch):
    def fail(*args, **kwargs):
        pytest.fail("offline test attempted serial access")
    monkeypatch.setattr(SerialTransport, "__init__", fail)


def test_cli(monkeypatch, capsys):
    frames = []
    exchange = fk._DummyPeer.exchange

    def record(peer, request):
        frames.append(request)
        return exchange(peer, request)

    monkeypatch.setattr(fk._DummyPeer, "exchange", record)
    assert cli.main(ARGS + ["--json"]) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["simulated"] is True
    assert len(frames) == 6
    assert [frame[2] for frame in frames[:5]] == [0xe5, 0xcf, 0x0a, 0xa4, 0xc7]
    assert frames[3] == bytes.fromhex("00 01 a4")
    assert result["status"]["persistentValueCount"] == 0x1234
    assert frames[-1][:2] == bytes.fromhex("80 10")
    status = result["status"]
    assert status["notMoving"] == status["materialLoaded"] == 1
    assert status["raw16"] == 0x1234
    assert status["raw32"] == 0x89abcdef


def test_profile_requires_explicit_serial_consent(capsys):
    assert cli.main(["status", "--profile", "maker3", "--freeknife-port", "mock"]) == 2
    assert "--allow-clear-errors" in capsys.readouterr().err


@pytest.mark.parametrize("prefix", ["09 00", "00 09"])
def test_full_flow_both_orders(monkeypatch, prefix):
    exchange = fk._DummyPeer.exchange

    def reply(peer, request):
        peer.status_inner = bytes.fromhex(prefix) + BODY
        return exchange(peer, request)

    monkeypatch.setattr(fk._DummyPeer, "exchange", reply)
    with fk.offline_client(KEY, peer_credential=KEY, profile="maker3") as client:
        assert client.status()["raw16"] == 0x1234
        assert client.status()["raw32"] == 0x89abcdef


@pytest.mark.parametrize("prefix,body,error", [
    ("03 00", BODY[:3], "length"),
    ("00 03", BODY[:3], "length"),
    ("00 08", BODY[:8], "length"),
    ("00 0e", BODY, "length"),  # extends into checksum
    ("00 09", bytes([0x61]) + BODY[1:], "invalid status"),
])
def test_malformed_body(prefix, body, error):
    block = (bytes.fromhex(prefix) + body).ljust(15, bytes(1))
    with pytest.raises(ValueError, match=error):
        fk.Maker3ResponseProfile.parse_status(block + bytes([sum(block) % 256]))


@pytest.mark.parametrize("fault", ["checksum", "oversize", "truncated"])
def test_bad_reply_closes_without_status(monkeypatch, capsys, fault):
    exchange = fk._DummyPeer.exchange
    seen = []

    def reply(peer, request):
        if peer.step != 4:
            return exchange(peer, request)
        seen.append(peer)
        if fault == "oversize":
            return bytes.fromhex("82 01")
        if fault == "truncated":
            return exchange(peer, request)[:-1]
        block = peer.status_inner.ljust(15, bytes(1))
        bad = block + bytes([(sum(block) + 1) % 256])
        enc = fk._cipher(peer.expected).encryptor()
        return bytes.fromhex("80 10") + enc.update(bad) + enc.finalize()

    monkeypatch.setattr(fk._DummyPeer, "exchange", reply)
    assert cli.main(ARGS) == 1
    output = capsys.readouterr()
    assert not output.out
    expected = {"checksum": "checksum", "oversize": "response size", "truncated": "incomplete"}
    assert expected[fault] in output.err
    assert seen[0].closed


def test_wrong_credential():
    with pytest.raises(PermissionError):
        with fk.offline_client(KEY, peer_credential=bytes(32), profile="maker3"):
            pytest.fail("unexpected successful handshake")
