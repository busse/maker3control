"""Synchronous status client. Profiles must be selected explicitly."""
from enum import Enum, auto
from typing import Protocol

from maker3.transport import ByteStream


class EncryptedSessionUnavailable(NotImplementedError):
    """No verified Maker 3 session profile is installed."""


class Profile(Protocol):
    def authenticate(self, stream: ByteStream, key: bytes) -> None: ...
    def status(self, stream: ByteStream) -> str | dict[str, int]: ...


class SessionState(Enum):
    DISCONNECTED = auto()
    PENDING_STATUS = auto()
    CONFIRMED = auto()
    FAILED = auto()


class Client:
    """The caller owns the stream. A failed exchange invalidates the session."""

    def __init__(self, stream: ByteStream, profile: Profile):
        self._stream = stream
        self._profile = profile
        self._state = SessionState.DISCONNECTED

    @property
    def state(self) -> SessionState:
        return self._state

    @property
    def confirmed(self) -> bool:
        """A valid status has been received and no subsequent exchange failed."""
        return self._state is SessionState.CONFIRMED

    def connect(self, key: bytes) -> None:
        if self._state in (SessionState.PENDING_STATUS, SessionState.CONFIRMED):
            raise RuntimeError("already connected")
        if not isinstance(key, bytes) or not key:
            raise ValueError("expected nonempty key bytes")
        try:
            self._profile.authenticate(self._stream, key)
        except Exception:
            self._state = SessionState.FAILED
            raise
        self._state = SessionState.PENDING_STATUS

    def status(self) -> str | dict[str, int]:
        if self._state not in (SessionState.PENDING_STATUS, SessionState.CONFIRMED):
            raise RuntimeError("session unavailable")
        try:
            result = self._profile.status(self._stream)
        except Exception:
            self._state = SessionState.FAILED
            raise
        self._state = SessionState.CONFIRMED
        return result


def open_session(transport: ByteStream, *, key: bytes = b"", profile: Profile | None = None) -> Client:
    if profile is None:
        raise EncryptedSessionUnavailable("No verified Maker 3 NewAES profile available")
    client = Client(transport, profile)
    client.connect(key)
    return client
