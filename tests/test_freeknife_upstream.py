"""Optional upstream interoperability tests. No downloads or serial devices."""
import json
import os
from pathlib import Path
import subprocess

import pytest

from maker3 import freeknife as fk


@pytest.mark.skipif(not os.getenv("FREEKNIFE_JS"), reason="set FREEKNIFE_JS to pinned index.js")
@pytest.mark.parametrize("wide", [False, True])
def test_original_freeknife(wide, monkeypatch):
    transcript = []
    original = fk._DummyPeer.exchange
    random_bytes = iter(range(51))

    def deterministic(size):
        if size == 32:
            return b"\x42" * size
        return bytes(next(random_bytes) for _ in range(size))

    def record(peer, request):
        reply = original(peer, request)
        transcript.append((request.hex(), reply.hex()))
        return reply

    monkeypatch.setattr(fk, "token_bytes", deterministic)
    monkeypatch.setattr(fk._DummyPeer, "exchange", record)
    dummy = b"\xab" * 32
    session = fk.OfflineSession(dummy, peer_credential=dummy, two_byte_length=wide)
    assert len(transcript) == 4
    cases = []
    for flags in (b"\x02\x01", b"\xfd\x1e"):
        reply = session.mock_reply(b"\x60" + flags)
        transcript.append((session.status_request().hex(), reply.hex()))
        cases.append({"name": "GetStatus", "expected": session.parse_status(reply)})
    # Opaque mock arguments exercise the exact padding boundary and multiple blocks.
    for size in (12 - int(wide), 13 - int(wide), 14 - int(wide), 48):
        value = bytes(range(size))
        reply = session.mock_reply(value[::-1])
        transcript.append((session.command(b"\x30" + value).hex(), reply.hex()))
        cases.append({"name": "Unknown30", "value": value.hex(),
                      "expected": session.response(reply).hex()})
    harness = Path(__file__).with_name("freeknife_upstream.cjs")
    result = subprocess.run(
        ["node", str(harness), os.environ["FREEKNIFE_JS"]],
        input=json.dumps({"wide": wide, "transcript": transcript, "cases": cases}),
        text=True, stdout=subprocess.PIPE, check=True, timeout=5,
        env={"PATH": os.environ["PATH"]},
    )
    assert result.stdout == "verified"
