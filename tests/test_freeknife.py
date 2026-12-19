"""Only deterministic dummy values are passed to the independent Node reference."""
import json
import shutil
import subprocess

import pytest

from maker3 import freeknife as fk

DUMMY = bytes(range(32))


@pytest.mark.parametrize("wide", [False, True])
def test_known_session(wide):
    assert fk.check_handshake(DUMMY, peer_credential=DUMMY, two_byte_length=wide)
    assert not fk.check_handshake(DUMMY[::-1], peer_credential=DUMMY, two_byte_length=wide)


@pytest.mark.parametrize("size", [0, 16, 24, 31, 33])
def test_bad_credentials(size):
    with pytest.raises(ValueError):
        fk.check_handshake(bytes(size), peer_credential=DUMMY)


@pytest.mark.parametrize("packet", [b"", b"\x00", b"\x02a", b"\x01ab", b"\x81a"])
def test_bad_envelope(packet):
    with pytest.raises(ValueError):
        fk._body(packet, 1)


@pytest.mark.skipif(not shutil.which("node"), reason="Node.js required for cross-runtime checks")
@pytest.mark.parametrize("width", [1, 2])
def test_node_interop(width, monkeypatch):
    # Independent implementation, using the same crypto API as FreeKnife.
    script = """
    const crypto = require('node:crypto');
    const width = Number(process.argv[1]);
    const seq = n => Buffer.from(Array.from({length:n}, (_, i) => i));
    const frame = bytes => {
        const header = Buffer.alloc(width);
        header.writeUIntBE(bytes.length, 0, width);
        return Buffer.concat([header, Buffer.from(bytes)]).toString('hex');
    };
    const requests = [frame([0xe5, ...Buffer.alloc(63-width)]),
        frame([0xcf, ...seq(3)]), frame([10]), frame([199, ...seq(48)])];
    const cipher = crypto.createCipheriv('aes-256-ecb', seq(32), null);
    cipher.setAutoPadding(false);
    const plain = Buffer.concat([Buffer.from([7]), Buffer.alloc(6), seq(32), Buffer.alloc(9)]);
    const response = frame(Buffer.concat([cipher.update(plain), cipher.final()]));
    console.log(JSON.stringify({requests, response}));
    """
    ref = json.loads(subprocess.check_output(["node", "-e", script, str(width)]))
    monkeypatch.setattr(fk, "token_bytes", lambda n: bytes(range(n)))
    seen = []

    def exchange(self, request):
        seen.append(request.hex())
        if len(seen) == 4:
            return bytes.fromhex(ref["response"])
        return (1).to_bytes(width, "big") + b"\x00"

    monkeypatch.setattr(fk._DummyPeer, "exchange", exchange)
    assert fk.check_handshake(DUMMY, peer_credential=DUMMY, two_byte_length=width == 2)
    assert seen == ref["requests"]
