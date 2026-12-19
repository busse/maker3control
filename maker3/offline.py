"""In-memory smoke test only. Synthetic HMAC messages are unrelated to NewAES."""
import hmac
import io
import secrets

from maker3.framing import encode_frame, read_frame, write_frame
from maker3.session import open_session


class _Simulator:
    def __init__(self, key: bytes):
        self._key = key
        self._response = io.BytesIO()

    def write(self, data: bytes) -> int:
        request = read_frame(io.BytesIO(data))
        if request.startswith(b"mock-auth:") and len(request) == 42:
            reply = hmac.digest(self._key, request, "sha256")
        elif request == b"mock-status":
            reply = b"simulated-idle"
        else:
            raise ValueError("unknown simulated request")
        self._response = io.BytesIO(encode_frame(reply))
        return len(data)

    def read(self, size: int) -> bytes:
        return self._response.read(min(size, 3))

    def close(self) -> None:
        self._response.close()


class _MockProfile:
    def authenticate(self, stream, key: bytes) -> None:
        if type(stream) is not _Simulator:
            raise TypeError("mock profile requires the in-memory simulator")
        challenge = b"mock-auth:" + secrets.token_bytes(32)
        write_frame(stream, challenge)
        if not hmac.compare_digest(read_frame(stream), hmac.digest(key, challenge, "sha256")):
            raise PermissionError("simulated device authentication failed")

    def status(self, stream) -> str:
        write_frame(stream, b"mock-status")
        if read_frame(stream) != b"simulated-idle":
            raise ValueError("unexpected simulated status")
        return "simulated-idle"


def check_status(key: bytes, *, simulator_key: bytes) -> str:
    device = _Simulator(simulator_key)
    try:
        return open_session(device, key=key, profile=_MockProfile()).status()
    finally:
        device.close()


if __name__ == "__main__":
    from getpass import getpass

    test_key = getpass("Disposable simulator key (any nonempty test string): ").encode()
    print(check_status(test_key, simulator_key=test_key))
