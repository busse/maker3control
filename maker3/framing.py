"""Observed outer envelope. Payload-only length is an offline assumption."""
import struct

from maker3.transport import ByteStream

_HEADER = struct.Struct("<2sH2s")


def encode_frame(payload: bytes) -> bytes:
    if len(payload) > 65535:
        raise ValueError("frame too large")
    return _HEADER.pack(b"\xcc\x01", len(payload), b"\0\0") + payload


def _read_exact(stream: ByteStream, size: int) -> bytes:
    data = bytearray()
    while len(data) < size:
        part = stream.read(size - len(data))
        if not part:
            raise TimeoutError("incomplete frame")
        data.extend(part)
    return bytes(data)


def read_frame(stream: ByteStream) -> bytes:
    prefix, size, reserved = _HEADER.unpack(_read_exact(stream, _HEADER.size))
    if prefix != b"\xcc\x01" or reserved != b"\0\0":
        raise ValueError("invalid frame header")
    return _read_exact(stream, size)


def write_frame(stream: ByteStream, payload: bytes) -> None:
    data = memoryview(encode_frame(payload))
    while data:
        count = stream.write(bytes(data))
        if not 0 < count <= len(data):
            raise OSError("invalid frame write count")
        data = data[count:]
