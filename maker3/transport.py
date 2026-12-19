"""Serial byte stream. Quit Design Space before opening a serial connection. See docs/STATUS.md."""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
from os import name as os_name, fstat, lstat, stat_result
import re
import sys
from stat import S_ISCHR
from sys import platform
from time import monotonic
from typing import Protocol


PortIdentity = tuple[int, int, int]


def _identity(info: stat_result) -> PortIdentity:
    if not S_ISCHR(info.st_mode):
        raise ValueError("Maker 3 port must be a character device, without symlinks")
    return info.st_dev, info.st_ino, info.st_rdev


def maker3_port_identity(port: str) -> PortIdentity | None:
    """Check the documented macOS Bluetooth path without opening it."""
    if platform != "darwin":
        return None
    if not re.fullmatch(r"/dev/(?:cu|tty)\.Maker3-[A-Za-z0-9]+", port):
        raise ValueError("expected a macOS Maker 3 Bluetooth port such as /dev/cu.Maker3-XXXX")
    try:
        info = lstat(port)
    except OSError as exc:
        raise ValueError("cannot inspect the selected Maker 3 port") from exc
    return _identity(info)


class ByteStream(Protocol):
    """The minimal duplex byte interface the session/job layers will sit on."""

    def write(self, data: bytes) -> int: ...

    def read(self, size: int) -> bytes: ...

    def close(self) -> None: ...


DEFAULT_BAUDRATE = 115200


class SerialTransport:
    """A `pyserial`-backed byte-stream over a `/dev/cu.*` node (Bluetooth RFCOMM or USB)."""

    def __init__(self, port: str, baudrate: int = DEFAULT_BAUDRATE, timeout: float = 2.0,
                 *, budget: float = 12.0, diagnostics: bool = False):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self._serial = None
        self._budget = budget
        self._diagnostics = diagnostics
        self._tx = self._rx = 0
        self._deadline = None

    @contextmanager
    def stage(self, name: str):
        """Report only byte counts and fixed labels, even on failed validation."""
        if not self._diagnostics:
            yield
            return
        self._tx = self._rx = 0
        outcome = "failed"
        try:
            yield
            outcome = "ok"
        except TimeoutError:
            outcome = "timeout"
            raise
        finally:
            stamp = datetime.now(timezone.utc).isoformat(timespec="milliseconds")
            print(f"{stamp} {name} tx={self._tx} rx={self._rx} {outcome}", file=sys.stderr)

    def _remaining(self) -> float:
        if self._deadline is None:
            raise RuntimeError("transport is not open")
        remaining = self._deadline - monotonic()
        if remaining <= 0:
            raise TimeoutError("overall serial deadline exceeded")
        return min(self.timeout, remaining)

    def open(self) -> None:
        try:
            import serial  # pyserial; imported lazily so the rest of the package needs no dep
        except ImportError as error:
            raise RuntimeError(
                "pyserial is required for SerialTransport; install the serial extra"
            ) from error
        if self._serial is not None:
            raise RuntimeError("serial port already open")
        self._deadline = monotonic() + self._budget
        try:
            limit = self._remaining()
            self._serial = serial.Serial(self.port, self.baudrate, timeout=limit,
                                         write_timeout=limit, exclusive=True if os_name == "posix" else None)
            self._remaining()  # OS open is synchronous and may outlast the budget.
        except (OSError, ValueError) as exc:
            self.close()
            if isinstance(exc, TimeoutError):
                raise TimeoutError(f"Serial open timeout: {exc}") from exc
            raise OSError(f"Serial open failed: {exc}") from exc

    def verify_port(self, expected: PortIdentity) -> None:
        """Check the opened endpoint before the first protocol write."""
        if self._serial is None:
            raise RuntimeError("transport is not open")
        if _identity(fstat(self._serial.fileno())) != expected:
            raise OSError("Maker 3 port changed during open")

    def write(self, data: bytes) -> int:
        if self._serial is None:
            raise RuntimeError("transport is not open")
        import serial
        limit = self._remaining()
        if self._serial.write_timeout != limit:
            self._serial.write_timeout = limit
        self._remaining()
        try:
            written = self._serial.write(data)
            self._tx += written
        except serial.SerialTimeoutException as exc:
            raise TimeoutError("serial write timed out") from exc
        self._remaining()
        return written

    def read(self, size: int) -> bytes:
        if self._serial is None:
            raise RuntimeError("transport is not open")
        limit = self._remaining()
        if self._serial.timeout != limit:
            self._serial.timeout = limit
        self._remaining()
        data = self._serial.read(size)
        self._rx += len(data)
        self._remaining()
        return data

    def close(self) -> None:
        port, self._serial = self._serial, None
        self._deadline = None
        if port is not None:
            port.close()

    def __enter__(self) -> "SerialTransport":
        try:
            with self.stage("Open"):
                self.open()
        except BaseException:
            self.close()
            raise
        return self

    def __exit__(self, *exc) -> None:
        with self.stage("Close"):
            self.close()
