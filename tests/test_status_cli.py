import json
import os
from pathlib import Path
import subprocess

import pytest

from maker3 import cli, freeknife as fk
from maker3.transport import SerialTransport


@pytest.fixture(autouse=True)
def no_hardware(monkeypatch):
    def fail(*args, **kwargs):
        pytest.fail("serial hardware access attempted")
    monkeypatch.setattr(SerialTransport, "__init__", fail)


@pytest.mark.parametrize("wide", [False, True])
def test_cli_status(wide, monkeypatch, capsys):
    import secrets
    transcript = []
    exchange = fk._DummyPeer.exchange
    sequence = iter(range(51))

    def record(peer, request):
        reply = exchange(peer, request)
        transcript.append((request.hex(), reply.hex()))
        return reply

    monkeypatch.setattr(fk._DummyPeer, "exchange", record)
    monkeypatch.setattr(secrets, "token_bytes", lambda size: b"\xab" * size)
    monkeypatch.setattr(fk, "token_bytes", lambda size: b"\x42" * size if size == 32
                        else bytes(next(sequence) for _ in range(size)))
    args = ["status", "--offline", "--json"]
    if wide:
        args.append("--two-byte-length")
    assert cli.main(args) == 0
    result = json.loads(capsys.readouterr().out)
    assert result["simulated"] is True
    assert result["status"]["materialLoaded"] == result["status"]["notMoving"] == 1
    assert len(transcript) == 5
    if os.getenv("FREEKNIFE_JS"):
        harness = Path(__file__).with_name("freeknife_upstream.cjs")
        case = {"name": "GetStatus", "expected": result["status"]}
        run = subprocess.run(
            ["node", str(harness), os.environ["FREEKNIFE_JS"]],
            input=json.dumps({"wide": wide, "transcript": transcript, "cases": [case]}),
            text=True, stdout=subprocess.PIPE, check=True, timeout=5,
            env={"PATH": os.environ["PATH"]},
        )
        assert run.stdout == "verified"


def test_status_requires_offline(capsys):
    assert cli.main(["status"]) == 2
    assert "--offline" in capsys.readouterr().err


def test_repeated_status():
    with fk.offline_client(bytes(32), peer_credential=bytes(32)) as client:
        assert client.status() == client.status()
    with pytest.raises(OSError):
        client.status()


def test_mismatch_closes_before_status(monkeypatch):
    close = fk._DummyPeer.close
    closed = []

    def track(peer):
        close(peer)
        closed.append(peer.step)

    monkeypatch.setattr(fk._DummyPeer, "close", track)
    with pytest.raises(PermissionError):
        with fk.offline_client(bytes(32), peer_credential=b"x" * 32):
            pytest.fail("unexpected connection")
    assert closed == [4]


def test_short_response(monkeypatch, capsys):
    exchange = fk._DummyPeer.exchange
    peers = []

    def truncate(peer, request):
        if peer.step == 4:
            peers.append(peer)
            return exchange(peer, request)[:-1]
        return exchange(peer, request)

    monkeypatch.setattr(fk._DummyPeer, "exchange", truncate)
    assert cli.main(["status", "--offline"]) == 1
    output = capsys.readouterr()
    assert not output.out and "incomplete" in output.err
    assert peers[0].closed
