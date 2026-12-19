"""FreeKnife interoperability and experimental serial status.

Reference: https://github.com/OddPig/FreeKnife/blob/main/src/main/UnofficialCricutDevice/index.js
The serial profile includes ClearErrors. Maker 3 compatibility is unverified.
"""
from contextlib import contextmanager, nullcontext
from secrets import compare_digest, token_bytes

from maker3.session import open_session
from maker3.transport import ByteStream, PortIdentity, SerialTransport, maker3_port_identity

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


def _cipher(key: bytes) -> Cipher:
    if not isinstance(key, bytes) or len(key) != 32:
        raise ValueError("expected a 32-byte AES credential")
    return Cipher(algorithms.AES(key), modes.ECB())


def _requests(width: int, seed: bytes, challenge: bytes) -> tuple[bytes, ...]:
    if width not in (1, 2) or len(seed) != 3 or len(challenge) != 48:
        raise ValueError("invalid handshake parameters")
    bodies = (b"\xe5" + bytes(63 - width), b"\xcf" + seed, b"\x0a", b"\xc7" + challenge)
    return tuple(len(body).to_bytes(width, "big") + body for body in bodies)


def _body(packet: bytes, width: int) -> bytes:
    if len(packet) <= width or int.from_bytes(packet[:width], "big") != len(packet) - width:
        raise ValueError("invalid plaintext response envelope")
    return packet[width:]


class _DummyPeer:
    """Synthetic acknowledgments and a known test session, never a serial device."""

    def __init__(self, credential: bytes, width: int, expected: bytes):
        self.width = width
        self.step = 0
        self.count_requested = False
        self.status_inner = len(_FIXTURE).to_bytes(width, "little") + _FIXTURE
        self.expected = expected
        self._pending = bytearray()
        self.closed = False
        # Offset and filler are fixture choices, not claims about Maker firmware.
        block = b"\x10" + bytes(15) + expected
        encrypt = _cipher(credential).encryptor()
        self.response = encrypt.update(block) + encrypt.finalize()

    def exchange(self, request: bytes) -> bytes:
        if self.step == 4:
            cipher = _cipher(self.expected)
            if request != _command(cipher, self.width, _GET_STATUS):
                raise ValueError("mock accepts only encrypted GetStatus")
            return _seal(cipher, self.width, self.status_inner)
        body = _body(request, self.width)
        if self.step == 3 and self.width == 2 and body == b"\xa4":
            if self.count_requested:
                raise ValueError("duplicate count query")
            self.count_requested = True
            return bytes.fromhex("00 05 a4 34 12 00 00")
        opcode, size = ((229, 64 - self.width), (207, 4), (10, 1), (199, 49))[self.step]
        if len(body) != size or body[0] != opcode or (self.step == 0 and any(body[1:])):
            raise ValueError("unexpected handshake request")
        self.step += 1
        reply = self.response if self.step == 4 else b"\x00"
        if self.step == 1 and self.width == 2:
            reply = bytes.fromhex("65 68")
        return len(reply).to_bytes(self.width, "big") + reply


    def write(self, data: bytes) -> int:
        if self.closed or self._pending:
            raise OSError("mock serial unavailable")
        self._pending.extend(self.exchange(data))
        return len(data)

    def read(self, size: int) -> bytes:
        if self.closed:
            raise OSError("mock serial closed")
        count = min(size, 3)
        result = bytes(self._pending[:count])
        del self._pending[:count]
        return result

    def close(self) -> None:
        self.closed = True
        self._pending.clear()


_GET_STATUS = bytes.fromhex("60 00 00 00")
_FIXTURE = bytes.fromhex("60 02 01")


def _round_trip(peer: ByteStream, packet: bytes, width: int, *, limit: int = 1024,
                allow_empty: bool = False) -> bytes:
    encrypted = bool(packet[0] & 0x80)
    while packet:
        written = peer.write(packet)
        if not 0 < written <= len(packet):
            raise OSError("serial write failed")
        packet = packet[written:]

    def read_exact(n: int) -> bytes:
        data = bytearray()
        while len(data) < n:
            part = peer.read(n - len(data))
            if not part:
                raise TimeoutError("incomplete serial response")
            data.extend(part)
        return bytes(data)

    header = read_exact(width)
    if bool(header[0] & 0x80) != encrypted:
        raise ValueError("unexpected FreeKnife response header")
    size = int.from_bytes(header, "big") & ((1 << (8 * width - 1)) - 1)
    if size > limit or (size == 0 and not allow_empty):
        raise ValueError("unexpected FreeKnife response size")
    return header + read_exact(size)


def _stage(peer: ByteStream, name: str):
    return peer.stage(name) if isinstance(peer, SerialTransport) else nullcontext()


@contextmanager
def _setup_stage(peer: ByteStream, name: str):
    """Keep failures tied to the request that was in progress."""
    try:
        with _stage(peer, name):
            yield
    except TimeoutError as exc:
        raise TimeoutError(f"{name} timeout: {exc}") from exc
    except OSError as exc:
        raise OSError(f"{name} transport error: {exc}") from exc
    except ValueError as exc:
        raise ValueError(f"{name} failed: {exc}") from exc


class Maker3Handshake:
    """Experimental additional setup checks for the wide Maker 3 profile."""

    def __init__(self):
        self.persistent_value_count: int | None = None

    @staticmethod
    def check_alert(body: bytes) -> None:
        # Design Space 10.17.106, AthenaBluetoothAlertCommand. Only proceed
        # on a recognized flag-clear reply. No inference about physical state.
        if (len(body), body[:1]) not in ((2, b"\x65"), (62, b"\xe5")):
            raise ValueError("unrecognized alert format")
        if body[1] in (0x57, 0x59):
            raise ValueError("device state blocks setup")
        if body[1] not in (0x68, 0x86):
            raise ValueError("unknown device state")

    def clear_and_query_count(self, peer: ByteStream, clear_request: bytes) -> None:
        # ClearError consumes a framed reply but ignores the body (PROTOCOL §5.1).
        with _setup_stage(peer, "ClearError"):
            _round_trip(peer, clear_request, 2, limit=512, allow_empty=True)
        with _setup_stage(peer, "GetPersistentValueCount"):
            packet = _round_trip(peer, bytes.fromhex("00 01 a4"), 2, limit=512)
            body = _body(packet, 2)
            if len(body) < 5 or body[0] != 0xa4:
                raise ValueError("invalid persistent-value count response")
            self.persistent_value_count = int.from_bytes(body[1:5], "little")


class NewAESTimeout(TimeoutError):
    """No complete response during NewAES."""


class NewAESFailure(ValueError):
    """The NewAES reply could not establish a provisional session."""


class GetStatusTimeout(TimeoutError):
    """No complete response to GetStatus."""


class GetStatusFailure(ValueError):
    """GetStatus returned an invalid response."""


def _handshake(peer: ByteStream, credential: bytes, width: int, expected: bytes | None,
               setup: Maker3Handshake | None = None):
    decrypt = _cipher(credential).decryptor()
    if setup is not None and width != 2:
        raise ValueError("Maker 3 setup requires two-byte framing")
    preamble, seed, clear_error, new_aes = _requests(width, token_bytes(3), token_bytes(48))

    def send(request: bytes) -> bytes:
        packet = _round_trip(peer, request, width, limit=512 if setup else 1024)
        return _body(packet, width)

    with _setup_stage(peer, "BluetoothAlert" if setup else "PreHandshake"):
        response = send(preamble)
        if setup is not None:
            setup.check_alert(response)
    with _setup_stage(peer, "ResetAES" if setup else "SeedRandom"):
        if setup is None:
            send(seed)
        else:
            # ZorroResetAESCommand's response handler is a bare return (§5.1).
            _round_trip(peer, seed, width, limit=512, allow_empty=True)
    if setup is None:
        with _setup_stage(peer, "ClearErrors"):
            send(clear_error)
    else:
        setup.clear_and_query_count(peer, clear_error)
    try:
        with _stage(peer, "NewAES"):
            reply = send(new_aes)
            if len(reply) < 32 or len(reply) % 16:
                raise ValueError("invalid NewAES response size")
            clear = decrypt.update(reply) + decrypt.finalize()
            start = clear[0]
            session = clear[start:start + 32]
            if expected is not None and not compare_digest(session, expected):
                return None
            if len(session) != 32:
                raise ValueError("invalid session response")
            return _cipher(session), width
    except TimeoutError as exc:
        raise NewAESTimeout(f"NewAES timeout: {exc}") from exc
    except ValueError as exc:
        raise NewAESFailure(f"NewAES failed: {exc}") from exc
    except OSError as exc:
        raise OSError(f"NewAES transport error: {exc}") from exc


def _authenticate(peer: _DummyPeer, credential: bytes):
    return _handshake(peer, credential, peer.width, peer.expected)


def _start(credential: bytes, peer_credential: bytes, two_byte_length: bool):
    peer = _DummyPeer(peer_credential, 2 if two_byte_length else 1, token_bytes(32))
    try:
        return _authenticate(peer, credential)
    finally:
        peer.close()


def check_handshake(credential: bytes, *, peer_credential: bytes, two_byte_length: bool = False) -> bool:
    return _start(credential, peer_credential, two_byte_length) is not None


def _seal(cipher: Cipher, width: int, inner: bytes) -> bytes:
    # FreeKnife adds a full padding block when inner + checksum is already aligned.
    padding = 16 - (len(inner) + 1) % 16
    size = len(inner) + padding + 1
    flag = 1 << (8 * width - 1)
    if size >= flag:
        raise ValueError("encrypted packet too large")
    clear = inner + bytes(padding) + bytes([sum(inner) & 255])
    encrypt = cipher.encryptor()
    return (flag | size).to_bytes(width, "big") + encrypt.update(clear) + encrypt.finalize()


def _command(cipher: Cipher, width: int, body: bytes) -> bytes:
    if not body or len(body) >= 1 << (8 * width - 1):
        raise ValueError("invalid command length")
    return _seal(cipher, width, len(body).to_bytes(width, "big") + body)


def _decrypt_envelope(cipher: Cipher, width: int, packet: bytes) -> bytes:
    flag = 1 << (8 * width - 1)
    size = int.from_bytes(packet[:width], "big") - flag
    if size <= 0 or size % 16 or size != len(packet) - width:
        raise ValueError("invalid encrypted envelope")
    decrypt = cipher.decryptor()
    return decrypt.update(packet[width:]) + decrypt.finalize()


def _response(cipher: Cipher, width: int, packet: bytes) -> bytes:
    clear = _decrypt_envelope(cipher, width, packet)
    # Upstream uses byte zero for both widths. It does not verify a response MAC.
    end = width + clear[0]
    if end > len(clear):
        raise ValueError("truncated response body")
    return clear[width:end]


def _status(body: bytes) -> dict[str, int]:
    if len(body) < 3 or body[0] != 0x60:
        raise ValueError("invalid status response")
    names = {2: "notMoving", 9: "materialLoaded"}
    bits = int.from_bytes(body[1:3], "little")
    return {names.get(i, f"unknown{i}"): (bits >> (i - 1)) & 1 for i in range(1, 14)}


class OfflineSession:
    """FreeKnife command codec bound to a verified synthetic handshake only."""

    def __init__(self, credential: bytes, *, peer_credential: bytes, two_byte_length=False):
        result = _start(credential, peer_credential, two_byte_length)
        if result is None:
            raise PermissionError("dummy session mismatch")
        self._cipher, self._width = result

    def command(self, body: bytes) -> bytes:
        return _command(self._cipher, self._width, body)

    def response(self, packet: bytes) -> bytes:
        return _response(self._cipher, self._width, packet)

    def mock_reply(self, body: bytes) -> bytes:
        """Synthetic response layout for testing the published parser."""
        if len(body) > 255:
            raise ValueError("response body too large")
        inner = bytes([len(body)]) + bytes(self._width - 1) + body
        return _seal(self._cipher, self._width, inner)

    def status_request(self) -> bytes:
        return self.command(_GET_STATUS)

    def parse_status(self, packet: bytes) -> dict[str, int]:
        return _status(self.response(packet))


class _StatusProfile:
    def __init__(self, width: int):
        self._width = width
        self._setup: Maker3Handshake | None = None

    def authenticate(self, stream: ByteStream, key: bytes) -> None:
        if type(stream) is SerialTransport:
            result = _handshake(stream, key, self._width, None, self._setup)
        elif type(stream) is _DummyPeer:
            result = _handshake(stream, key, stream.width, stream.expected, self._setup)
        else:
            raise TypeError("unexpected status transport")
        if result is None:
            raise PermissionError("dummy session mismatch")
        self._peer = stream
        self._cipher, self._width = result

    response_limit = 1024

    def decode_status(self, packet: bytes) -> dict[str, int]:
        return _status(_response(self._cipher, self._width, packet))

    def status(self, stream: ByteStream) -> dict[str, int]:
        if stream is not self._peer:
            raise TypeError("session belongs to a different stream")
        packet = _command(self._cipher, self._width, _GET_STATUS)
        try:
            with _stage(stream, "GetStatus"):
                reply = _round_trip(stream, packet, self._width, limit=self.response_limit)
                return self.decode_status(reply)
        except TimeoutError as exc:
            raise GetStatusTimeout(f"GetStatus timeout: {exc}. Session unconfirmed.") from exc
        except ValueError as exc:
            raise GetStatusFailure(f"GetStatus failed: {exc}. Session unconfirmed.") from exc
        except OSError as exc:
            raise OSError(f"GetStatus transport error: {exc}. Session unconfirmed.") from exc


class Maker3ResponseProfile(_StatusProfile):
    """Wide GetStatus response inferred from Design Space. See PROTOCOL §2.3."""

    response_limit = 512

    def __init__(self):
        super().__init__(2)
        self._setup = Maker3Handshake()

    def authenticate(self, stream: ByteStream, key: bytes) -> None:
        if type(stream) is _DummyPeer and stream.width != 2:
            raise TypeError("Maker 3 profile requires two-byte framing")
        super().authenticate(stream, key)

    @staticmethod
    def parse_status(clear: bytes) -> dict[str, int]:
        """Parse a decoded block including its prefix, padding and final checksum."""
        if len(clear) < 3 or len(clear) > 512 or len(clear) % 16:
            raise ValueError("invalid Maker 3 block length")
        if sum(clear[:-1]) & 0xff != clear[-1]:
            raise ValueError("Maker 3 status checksum mismatch")
        # Design Space swaps the first two bytes if byte zero is nonzero,
        # then reads byte one. This is not a general 16-bit length.
        size = clear[0] or clear[1]
        if size < 9 or size > len(clear) - 3:
            raise ValueError("invalid Maker 3 status length")
        body = clear[2:2 + size]
        fields = _status(body)
        fields["rawFlagByte1"], fields["rawFlagByte2"] = body[1:3]
        fields["raw16"] = int.from_bytes(body[3:5], "big")
        fields["raw32"] = int.from_bytes(body[5:9], "big")
        return fields

    def decode_status(self, packet: bytes) -> dict[str, int]:
        fields = self.parse_status(_decrypt_envelope(self._cipher, self._width, packet))
        count = self._setup.persistent_value_count
        if count is None:
            raise RuntimeError("missing persistent-value count")
        fields["persistentValueCount"] = count
        return fields


@contextmanager
def offline_client(credential: bytes, *, peer_credential: bytes, two_byte_length: bool = False,
                   profile: str = "freeknife"):
    """Open one simulated serial session and close it even if authentication fails."""
    if profile not in ("freeknife", "maker3"):
        raise ValueError("unknown offline profile")
    width = 2 if profile == "maker3" or two_byte_length else 1
    peer = _DummyPeer(peer_credential, width, token_bytes(32))
    if profile == "maker3":
        # Deliberately exercise the length order FreeKnife's parser misses.
        peer.status_inner = bytes.fromhex("00 09 60 02 01 12 34 89 ab cd ef")
        handler = Maker3ResponseProfile()
    else:
        handler = _StatusProfile(width)
    try:
        yield open_session(peer, key=credential, profile=handler)
    finally:
        peer.close()


def serial_status(port: str, credential: bytes, *, allow_clear_errors: bool = False,
                  two_byte_length: bool = False, profile: str,
                  expected_port: PortIdentity | None = None, diagnostics: bool = False) -> dict[str, int]:
    """Make one explicit FreeKnife status query. No retries or device discovery."""
    if not allow_clear_errors:
        raise ValueError("FreeKnife handshake requires ClearErrors acknowledgment")
    if not port.strip():
        raise ValueError("a serial port is required")
    _cipher(credential)  # Reject malformed credentials before opening the serial port.
    identity = None
    if profile == "maker3":
        identity = maker3_port_identity(port)
        if expected_port is not None and expected_port != identity:
            raise ValueError("Maker 3 port changed during credential entry")
        handler = Maker3ResponseProfile()
    elif profile == "freeknife":
        handler = _StatusProfile(2 if two_byte_length else 1)
    else:
        raise ValueError("unknown status profile")
    with SerialTransport(port, diagnostics=diagnostics) as stream:
        if identity is not None:
            with stream.stage("VerifyPort"):
                stream.verify_port(identity)
        client = open_session(stream, key=credential, profile=handler)
        fields = client.status()
        if not client.confirmed or not isinstance(fields, dict):
            raise GetStatusFailure("GetStatus failed: session unconfirmed")
        return fields
