"""Replace pyserial before invoking any CLI serial path."""
import getpass
import io
import json
import os
import sys

import pytest
import serial

from types import SimpleNamespace

from maker3 import cli, freeknife as fk, transport
from maker3.session import Client, SessionState

MOCK_PORT = "/dev/cu.Maker3-TEST"
NODE = SimpleNamespace(st_mode=0o020600, st_dev=1, st_ino=123, st_rdev=456)
KEY = bytes(range(32))
OPTIONS = ["status", "--freeknife-port", MOCK_PORT, "--allow-clear-errors"]


@pytest.fixture(autouse=True)
def ports(monkeypatch):
    opened = []
    monkeypatch.setattr(transport, "platform", "darwin")
    monkeypatch.setattr(transport, "lstat", lambda path: NODE)
    monkeypatch.setattr(transport, "fstat", lambda fd: NODE)

    class FakeSerial:
        def __init__(self, port, baudrate, timeout, write_timeout, *, exclusive):
            assert exclusive is (True if os.name == "posix" else None)
            assert port == MOCK_PORT
            assert baudrate == 115200 and timeout == write_timeout == 2
            self.timeout = timeout
            self.write_timeout = write_timeout
            self.tx = bytearray()
            self.rx = bytearray()
            self.frames = 0
            self.peer = None
            self.closed = False
            opened.append(self)

        def fileno(self):
            return -1

        def write(self, data):
            count = min(5, len(data))
            self.tx.extend(data[:count])
            if self.peer is None:
                width = 2 if self.tx[0] == 0 else 1
                self.peer = fk._DummyPeer(KEY, width, b"x" * 32)
            width = self.peer.width
            size = int.from_bytes(self.tx[:width], "big") & (2 ** (8 * width - 1) - 1)
            if len(self.tx) == width + size:
                self.rx.extend(self.peer.exchange(bytes(self.tx)))
                self.tx.clear()
                self.frames += 1
            return count

        def read(self, size):
            return bytes([self.rx.pop(0)]) if self.rx else b""

        def close(self):
            self.closed = True

    monkeypatch.setattr(serial, "Serial", FakeSerial)
    return opened


@pytest.mark.parametrize("wide", [False, True])
@pytest.mark.parametrize("stdin", [False, True])
def test_serial_status(ports, monkeypatch, capsys, wide, stdin):
    monkeypatch.setattr(sys, "stdin", io.StringIO(KEY.hex() + "\n"))
    monkeypatch.setattr(getpass, "getpass", lambda prompt: KEY.hex())
    args = OPTIONS + ["--profile", "freeknife", "--json"]
    if wide:
        args.append("--two-byte-length")
    if stdin:
        args.append("--key-stdin")
    assert cli.main(args) == 0
    output = capsys.readouterr()
    assert KEY.hex() not in output.out + output.err
    result = json.loads(output.out)
    assert result["simulated"] is False and result["sessionConfirmed"] is True
    assert result["status"]["notMoving"] == result["status"]["materialLoaded"] == 1
    port, = ports
    assert port.frames == 5 and port.closed


def test_preflight(ports, monkeypatch, capsys):
    assert cli.main(OPTIONS[:-1] + ["--profile", "freeknife"]) == 2
    assert cli.main(OPTIONS + ["--offline"]) == 2
    monkeypatch.setattr(sys, "stdin", io.StringIO("invalid-secret"))
    assert cli.main(OPTIONS + ["--profile", "freeknife", "--key-stdin"]) == 1
    assert "invalid-secret" not in capsys.readouterr().err
    assert not ports


def test_timeout(ports, monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO(KEY.hex()))
    monkeypatch.setattr(serial.Serial, "read", lambda self, size: b"")
    assert cli.main(OPTIONS + ["--profile", "freeknife", "--key-stdin"]) == 1
    assert not capsys.readouterr().out
    assert ports[0].closed and ports[0].frames == 1


def test_unexpected_header_stops_immediately(ports, monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO(KEY.hex()))
    monkeypatch.setattr(serial.Serial, "read", lambda self, size: b"\xcc")
    assert cli.main(OPTIONS + ["--profile", "freeknife", "--key-stdin"]) == 1
    assert "unexpected FreeKnife response header" in capsys.readouterr().err
    assert ports[0].closed and ports[0].frames == 1


@pytest.mark.parametrize("prefix", ["00 09", "09 00"])
@pytest.mark.parametrize("stdin", [False, True])
def test_maker3_serial_status(ports, monkeypatch, capsys, prefix, stdin):
    exchange = fk._DummyPeer.exchange
    requests = []

    def respond(peer, request):
        assert peer.width == 2
        requests.append(request)
        peer.status_inner = bytes.fromhex(prefix + " 60 00 01 12 34 89 ab cd ef")
        return exchange(peer, request)

    monkeypatch.setattr(fk._DummyPeer, "exchange", respond)
    args = OPTIONS + ["--profile", "maker3"]
    if stdin:
        monkeypatch.setattr(sys, "stdin", io.StringIO(KEY.hex() + "\n"))
        args += ["--key-stdin", "--json"]
    else:
        monkeypatch.setattr(getpass, "getpass", lambda prompt: KEY.hex())
    assert cli.main(args) == 0
    output = capsys.readouterr()
    assert not output.err and KEY.hex() not in output.out
    if stdin:
        result = json.loads(output.out)
        assert result["simulated"] is False and result["sessionConfirmed"] is True
        fields = result["status"]
        assert fields["persistentValueCount"] == 0x1234
        assert fields["raw16"] == 0x1234 and fields["raw32"] == 0x89abcdef
        assert fields["notMoving"] == 0 and fields["materialLoaded"] == 1
    else:
        assert "Persistent-value count: 4660" in output.out
        assert "Maker 3 serial status" in output.out
        assert "Session confirmed by GetStatus" in output.out
        assert "Motion: moving" in output.out
        assert "Provisional" in output.out and "Raw flag bytes: 0x00 0x01" in output.out
        assert "0x1234 0x89ABCDEF" in output.out
    assert [packet[2] for packet in requests[:5]] == [0xe5, 0xcf, 0x0a, 0xa4, 0xc7]
    assert requests[5][:2] == bytes.fromhex("80 10")
    port, = ports
    assert port.closed and port.frames == 6 and not port.rx


@pytest.mark.parametrize("fault,reason", [
    ("short", "status length"), ("large", "response size"),
    ("incomplete", "incomplete serial response"), ("checksum", "checksum mismatch"),
])
def test_maker3_serial_rejects_invalid_status(ports, monkeypatch, capsys, fault, reason):
    exchange = fk._DummyPeer.exchange

    def respond(peer, packet):
        if peer.step != 4 or fault == "short":
            return exchange(peer, packet)
        if fault == "large":
            return bytes.fromhex("82 01")
        if fault == "incomplete":
            return exchange(peer, packet)[:-1]
        clear = bytes.fromhex("00 09 60 02 01 12 34 89 ab cd ef").ljust(16, bytes(1))
        assert sum(clear[:-1]) % 256 != clear[-1]
        enc = fk._cipher(peer.expected).encryptor()
        return bytes.fromhex("80 10") + enc.update(clear) + enc.finalize()

    monkeypatch.setattr(fk._DummyPeer, "exchange", respond)
    monkeypatch.setattr(sys, "stdin", io.StringIO(KEY.hex()))
    assert cli.main(OPTIONS + ["--profile", "maker3", "--key-stdin"]) == 1
    output = capsys.readouterr()
    assert not output.out and reason in output.err and KEY.hex() not in output.err
    port, = ports
    assert port.closed and port.frames == 6


def test_unknown_serial_profile_never_opens(ports):
    with pytest.raises(ValueError, match="unknown status profile"):
        fk.serial_status(MOCK_PORT, KEY, allow_clear_errors=True, profile="invalid")
    assert not ports


@pytest.mark.parametrize("command,reply,error", [
    (0x0a, "", "incomplete"),
    (0x0a, "00", "incomplete"),
    (0x0a, "00 02 00", "incomplete"),
    (0x0a, "02 01", "response size"),
    (0x0a, "80 01 00", "response header"),
    (0xa4, "00 00", "response size"),
    (0x0a, "00 01", "incomplete"),
    (0xa4, "00 05 a5 01 02 03 04", "count response"),
    (0xa4, "00 04 a4 01 02 03", "count response"),
    (0xa4, "00 05 a4 01", "incomplete"),
    (0xa4, "02 01", "response size"),
])
def test_setup_stops_on_error(ports, monkeypatch, capsys, command, reply, error):
    seen = []
    exchange = fk._DummyPeer.exchange

    def respond(peer, packet):
        seen.append(packet[2])
        if packet[2] == command:
            return bytes.fromhex(reply)
        return exchange(peer, packet)

    monkeypatch.setattr(fk._DummyPeer, "exchange", respond)
    monkeypatch.setattr(sys, "stdin", io.StringIO(KEY.hex()))
    assert cli.main(OPTIONS + ["--profile", "maker3", "--key-stdin"]) == 1
    output = capsys.readouterr()
    assert error in output.err and not output.out
    assert seen == [0xe5, 0xcf, 0x0a] + ([0xa4] if command == 0xa4 else [])
    assert ports[0].closed


@pytest.mark.parametrize("count", [0, 0x01020304])
def test_count_from_serial(ports, monkeypatch, count):
    exchange = fk._DummyPeer.exchange

    def respond(peer, packet):
        peer.status_inner = bytes.fromhex("00 09 60 02 01 00 00 00 00 00 00")
        if packet == bytes.fromhex("00 01 a4"):
            return bytes.fromhex("00 05 a4") + count.to_bytes(4, "little")
        return exchange(peer, packet)

    monkeypatch.setattr(fk._DummyPeer, "exchange", respond)
    fields = fk.serial_status(MOCK_PORT, KEY, profile="maker3", allow_clear_errors=True)
    assert fields["persistentValueCount"] == count
    assert fields["raw16"] == 0
    assert ports[0].frames == 6 and ports[0].closed


@pytest.mark.parametrize("body", [
    b"", b"\x00", b"\x01", b"\x00\x00", b"\x0a", bytes(512),
    bytes.fromhex("01 00 00 00 00 3d 00"),
])
def test_clear_error_consumes_complete_frame(ports, monkeypatch, body):
    exchange = fk._DummyPeer.exchange
    seen = []

    def respond(peer, request):
        seen.append(request[2])
        peer.status_inner = bytes.fromhex("00 09 60 02 01 00 00 00 00 00 00")
        reply = exchange(peer, request)
        if request == bytes.fromhex("00 01 0a"):
            return len(body).to_bytes(2, "big") + body
        return reply

    monkeypatch.setattr(fk._DummyPeer, "exchange", respond)
    fields = fk.serial_status(MOCK_PORT, KEY, profile="maker3", allow_clear_errors=True)
    assert seen[:5] == [0xe5, 0xcf, 0x0a, 0xa4, 0xc7]
    assert fields["persistentValueCount"] == 0x1234
    assert fields["materialLoaded"] == 1
    port, = ports
    assert port.frames == 6 and port.closed and not port.rx


def test_empty_clear_reply_is_not_enabled_for_freeknife(ports, monkeypatch):
    exchange = fk._DummyPeer.exchange

    def respond(peer, request):
        if request == bytes.fromhex("00 01 0a"):
            return bytes(2)
        return exchange(peer, request)

    monkeypatch.setattr(fk._DummyPeer, "exchange", respond)
    with pytest.raises(ValueError, match="response size"):
        fk.serial_status(MOCK_PORT, KEY, profile="freeknife", two_byte_length=True, allow_clear_errors=True)
    assert ports[0].frames == 3 and ports[0].closed


def _serial_failure(ports, monkeypatch, capsys, credential, change_reply):
    """Use SerialTransport and simulate silence after any unexpected status write."""
    original = fk._DummyPeer.exchange
    observed = []

    def exchange(peer, request):
        if peer.step == 4:
            observed.append("status")
            return b""  # no mock-only exception or success comparison
        opcode = request[2]
        observed.append(opcode)
        reply = original(peer, request)
        return change_reply(reply) if opcode == 0xc7 else reply

    def forbidden(*args, **kwargs):
        pytest.fail("serial client used the simulator's expected-key comparison")

    monkeypatch.setattr(fk, "compare_digest", forbidden)
    monkeypatch.setattr(fk._DummyPeer, "exchange", exchange)
    monkeypatch.setattr(sys, "stdin", io.StringIO(credential.hex() + "\n"))
    code = cli.main(OPTIONS + ["--key-stdin", "--profile", "maker3", "--json"])
    out = capsys.readouterr()
    assert code == 1 and not out.out
    for secret in (KEY, credential, b"x" * 32):
        assert secret.hex() not in out.err and repr(secret) not in out.err
    assert out.err.startswith("Serial status failed: ")
    port, = ports
    assert port.closed and not port.tx and port.frames == len(observed)
    assert observed[:5] == [0xe5, 0xcf, 0x0a, 0xa4, 0xc7]
    assert observed[5:] in ([], ["status"])
    return len(observed), out.err.strip()


@pytest.mark.parametrize("wrong", [bytes(32), KEY[::-1], b"z" * 32, bytes([255]) * 32])
def test_wrong_serial_credentials(ports, monkeypatch, capsys, wrong):
    frames, error = _serial_failure(ports, monkeypatch, capsys, wrong, lambda data: data)
    assert frames == 5 and "NewAES failed: invalid session response" in error


@pytest.mark.parametrize("reply,reason", [
    (b"", "incomplete serial response"),
    (bytes(1), "incomplete serial response"),
    (bytes(2), "response size"),
    (bytes.fromhex("80 30") + bytes(48), "response header"),
    (bytes.fromhex("02 01"), "response size"),
    (bytes.fromhex("00 30") + bytes(47), "incomplete serial response"),
    (bytes.fromhex("00 10") + bytes(16), "NewAES response size"),
    (bytes.fromhex("00 21") + bytes(33), "NewAES response size"),
])
def test_malformed_newaes(ports, monkeypatch, capsys, reply, reason):
    frames, error = _serial_failure(ports, monkeypatch, capsys, KEY, lambda _: reply)
    assert frames == 5 and reason in error
    stage = "NewAES timeout" if "incomplete" in reason else "NewAES failed"
    assert stage in error and "GetStatus" not in error


def test_complete_but_inconsistent_session(ports, monkeypatch, capsys):
    # Simulate a device reporting a different synthetic session from the active one.
    other = fk._DummyPeer(KEY, 2, b"y" * 32)
    frames, error = _serial_failure(
        ports, monkeypatch, capsys, KEY, lambda data: data[:2] + other.response
    )
    assert frames == 6 and "GetStatus timeout: incomplete serial response" in error
    assert "Session unconfirmed" in error and "NewAES" not in error


def test_newaes_incomplete_session_in_complete_frame(ports, monkeypatch, capsys):
    def shortened(packet):
        # Truncate the normal mock fixture but keep the serial framing consistent.
        return (32).to_bytes(2, "big") + packet[2:34]

    frames, error = _serial_failure(ports, monkeypatch, capsys, KEY, shortened)
    assert frames == 5 and "NewAES failed: invalid session response" in error


@pytest.mark.parametrize("fault,expected", [
    ("silence", fk.GetStatusTimeout),
    ("malformed", fk.GetStatusFailure),
])
@pytest.mark.parametrize("prior_success", [False, True])
def test_confirmation_requires_valid_status(ports, monkeypatch, fault, expected, prior_success):
    exchange = fk._DummyPeer.exchange
    sends = []

    def respond(peer, request):
        if peer.step == 4:
            sends.append(request)
            if len(sends) > int(prior_success):
                return b"" if fault == "silence" else bytes.fromhex("80 01 ff")
            peer.status_inner = bytes.fromhex("00 09 60 02 01 00 00 00 00 00 00")
        return exchange(peer, request)

    monkeypatch.setattr(fk._DummyPeer, "exchange", respond)
    with fk.SerialTransport(MOCK_PORT) as stream:
        client = Client(stream, fk.Maker3ResponseProfile())
        assert client.state is SessionState.DISCONNECTED and not client.confirmed
        client.connect(KEY)
        assert client.state is SessionState.PENDING_STATUS and not client.confirmed
        assert ports[0].frames == 5
        if prior_success:
            assert client.status()["materialLoaded"] == 1
            assert client.state is SessionState.CONFIRMED and client.confirmed
        with pytest.raises(expected, match="GetStatus"):
            client.status()
        assert client.state is SessionState.FAILED and not client.confirmed
        with pytest.raises(RuntimeError, match="unavailable"):
            client.status()
        assert len(sends) == int(prior_success) + 1
    assert ports[0].closed


@pytest.mark.parametrize("reply,expected", [
    (b"", fk.NewAESTimeout),
    (bytes.fromhex("00 01 ff"), fk.NewAESFailure),
])
def test_newaes_failure_never_confirms(ports, monkeypatch, reply, expected):
    exchange = fk._DummyPeer.exchange

    def respond(peer, request):
        if request[2] == 0xc7:
            return reply
        return exchange(peer, request)

    monkeypatch.setattr(fk._DummyPeer, "exchange", respond)
    with fk.SerialTransport(MOCK_PORT) as stream:
        client = Client(stream, fk.Maker3ResponseProfile())
        with pytest.raises(expected, match="NewAES"):
            client.connect(KEY)
        assert client.state is SessionState.FAILED and not client.confirmed
        with pytest.raises(RuntimeError, match="unavailable"):
            client.status()
        assert ports[0].frames == 5
    assert ports[0].closed


def _maker_cli(monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO(KEY.hex()))
    code = cli.main(OPTIONS + ["--key-stdin", "--profile", "maker3", "--json"])
    output = capsys.readouterr()
    assert KEY.hex() not in output.out + output.err
    return code, output


@pytest.mark.parametrize("long_form", [False, True])
@pytest.mark.parametrize("state", [0x57, 0x59, 0x68, 0x86, 0xff])
def test_serial_alert_gate(ports, monkeypatch, capsys, long_form, state):
    original = fk._DummyPeer.exchange
    seen = []

    def respond(peer, request):
        seen.append(request[2])
        peer.status_inner = bytes.fromhex("00 09 60 02 01 12 34 89 ab cd ef")
        reply = original(peer, request)
        if len(seen) == 1:
            body = bytes([0xe5, state]) + bytes(60) if long_form else bytes([0x65, state])
            return len(body).to_bytes(2, "big") + body
        return reply

    monkeypatch.setattr(fk._DummyPeer, "exchange", respond)
    code, output = _maker_cli(monkeypatch, capsys)
    if state in (0x68, 0x86):
        assert code == 0 and json.loads(output.out)["sessionConfirmed"]
        assert seen[:5] == [0xe5, 0xcf, 0x0a, 0xa4, 0xc7]
        assert len(seen) == 6
    else:
        assert code == 1 and not output.out and "BluetoothAlert failed" in output.err
        assert seen == [0xe5]
    assert len(ports) == 1 and ports[0].closed


@pytest.mark.parametrize("body", [b"", bytes(1), b"\xe5\x68", b"\x65\x68\x00",
                                  b"\xff\x68", b"\x65\x68" + bytes(60)])
def test_malformed_alert_never_advances(ports, monkeypatch, capsys, body):
    monkeypatch.setattr(fk._DummyPeer, "exchange",
                        lambda peer, request: len(body).to_bytes(2, "big") + body)
    code, output = _maker_cli(monkeypatch, capsys)
    assert code == 1 and not output.out and "BluetoothAlert" in output.err
    assert ports[0].closed and ports[0].frames == 1


@pytest.mark.parametrize("frame,stage", list(enumerate(
    ["BluetoothAlert", "ResetAES", "ClearError", "GetPersistentValueCount",
     "NewAES", "GetStatus"], start=1)))
def test_connection_deadline_across_stages(ports, monkeypatch, capsys, frame, stage):
    from maker3 import transport

    clock = [0.0]
    monkeypatch.setattr(transport, "monotonic", lambda: clock[0])
    read = serial.Serial.read

    def slow_read(port, size):
        if port.frames == frame:
            clock[0] += 12.1
        return read(port, size)

    monkeypatch.setattr(serial.Serial, "read", slow_read)
    code, output = _maker_cli(monkeypatch, capsys)
    assert code == 1 and not output.out
    assert f"{stage} timeout" in output.err and "overall serial deadline" in output.err
    assert ports[0].closed and ports[0].frames == frame


def test_slow_drip_caps_timeouts(ports, monkeypatch, capsys):
    from maker3 import transport

    clock = [0.0]
    monkeypatch.setattr(transport, "monotonic", lambda: clock[0])
    read = serial.Serial.read
    write = serial.Serial.write
    limits = []

    def slow_read(port, size):
        limits.append(port.timeout)
        clock[0] += 0.25
        return read(port, size)

    def slow_write(port, data):
        limits.append(port.write_timeout)
        clock[0] += 0.25
        return write(port, data)

    monkeypatch.setattr(serial.Serial, "read", slow_read)
    monkeypatch.setattr(serial.Serial, "write", slow_write)
    code, output = _maker_cli(monkeypatch, capsys)
    assert code == 1 and not output.out and "overall serial deadline" in output.err
    assert clock[0] == 12 and limits[-1] == 0.25 and max(limits) == 2
    assert ports[0].closed and ports[0].frames < 6


def test_late_open_never_writes(ports, monkeypatch, capsys):
    from maker3 import transport

    monkeypatch.setattr(transport, "monotonic", lambda: 13 if ports else 0)
    code, output = _maker_cli(monkeypatch, capsys)
    assert code == 1 and "Serial open timeout" in output.err
    assert ports[0].closed and ports[0].frames == 0 and not ports[0].tx


def test_explicit_profile_before_prompt(ports, monkeypatch, capsys):
    monkeypatch.setattr(getpass, "getpass", lambda _: pytest.fail("premature prompt"))
    assert cli.main(OPTIONS) == 2
    assert "--profile" in capsys.readouterr().err
    with pytest.raises(TypeError, match="profile"):
        fk.serial_status(MOCK_PORT, KEY, allow_clear_errors=True)
    assert not ports


def test_serial_write_timeout(ports, monkeypatch, capsys):
    def fail(port, data):
        raise serial.SerialTimeoutException("write timed out")

    monkeypatch.setattr(serial.Serial, "write", fail)
    code, output = _maker_cli(monkeypatch, capsys)
    assert code == 1 and "BluetoothAlert timeout" in output.err
    assert ports[0].closed and ports[0].frames == 0


@pytest.mark.parametrize("path", [
    "/dev/cu.Other-TEST", "/dev/cu.Maker3-", "/dev/cu.Maker3-TEST/../other",
    "/dev/tty.usbserial", "/dev/null", "cu.Maker3-TEST", "/dev/cu.Maker3-TEST\n",
])
def test_unrelated_port_rejected_before_prompt(ports, monkeypatch, path, capsys):
    monkeypatch.setattr(getpass, "getpass", lambda _: pytest.fail("prompted"))
    monkeypatch.setattr(transport, "lstat", lambda _: pytest.fail("inspected invalid path"))
    args = ["status", "--freeknife-port", path, "--profile", "maker3", "--allow-clear-errors"]
    assert cli.main(args) == 1
    assert "Bluetooth port" in capsys.readouterr().err
    with pytest.raises(ValueError, match="Bluetooth port"):
        fk.serial_status(path, KEY, profile="maker3", allow_clear_errors=True)
    assert not ports


@pytest.mark.parametrize("mode", [0o100600, 0o120777, 0o040755, None])
def test_unusable_node_rejected(ports, monkeypatch, mode, capsys):
    def inspect(path):
        if mode is None:
            raise FileNotFoundError
        return SimpleNamespace(st_mode=mode)

    monkeypatch.setattr(transport, "lstat", inspect)
    monkeypatch.setattr(getpass, "getpass", lambda _: pytest.fail("prompted"))
    assert cli.main(OPTIONS + ["--profile", "maker3"]) == 1
    assert "Maker 3 port" in capsys.readouterr().err
    assert not ports


def test_port_replaced_during_prompt(ports, monkeypatch, capsys):
    changed = SimpleNamespace(**{**vars(NODE), "st_ino": 999})
    sequence = iter([NODE, changed])
    monkeypatch.setattr(transport, "lstat", lambda _: next(sequence))
    code, out = _maker_cli(monkeypatch, capsys)
    assert code == 1 and "changed during credential entry" in out.err
    assert not ports


def test_port_replaced_during_open(ports, monkeypatch, capsys):
    changed = SimpleNamespace(**{**vars(NODE), "st_rdev": 999})
    monkeypatch.setattr(transport, "fstat", lambda _: changed)
    code, out = _maker_cli(monkeypatch, capsys)
    assert code == 1 and "changed during open" in out.err
    assert ports[0].closed and not ports[0].tx and ports[0].frames == 0


def test_tty_name_and_non_mac_scope(ports, monkeypatch):
    assert transport.maker3_port_identity("/dev/tty.Maker3-TEST") == (1, 123, 456)
    monkeypatch.setattr(transport, "platform", "linux")
    assert transport.maker3_port_identity("/dev/rfcomm0") is None
    assert not ports


def test_serial_contention_no_fallback(ports, monkeypatch, capsys):
    attempts = []

    def busy(*args, **kwargs):
        attempts.append(kwargs["exclusive"])
        raise serial.SerialException("could not exclusively lock port")

    monkeypatch.setattr(serial, "Serial", busy)
    code, output = _maker_cli(monkeypatch, capsys)
    assert code == 1 and not output.out and "exclusively lock" in output.err
    assert attempts == [True if os.name == "posix" else None] and not ports


@pytest.mark.parametrize("reply,success", [
    (b"\x00\x00", True), (b"\x00\x02\xde\xad", True),
    (b"", False), (b"\x00", False), (b"\x00\x02\xde", False),
    (b"\x80\x00", False), (b"\x02\x01", False),
])
def test_reset_frame_and_diagnostics(ports, monkeypatch, capsys, reply, success):
    from datetime import datetime
    import re

    original = fk._DummyPeer.exchange

    def respond(peer, request):
        peer.status_inner = bytes.fromhex("00 09 60 82 41 12 34 89 ab cd ef")
        result = original(peer, request)
        return reply if peer.step == 2 else result

    monkeypatch.setattr(fk._DummyPeer, "exchange", respond)
    monkeypatch.setattr(sys, "stdin", io.StringIO(KEY.hex()))
    code = cli.main(OPTIONS + ["--key-stdin", "--profile", "maker3", "--json", "--diagnostics"])
    output = capsys.readouterr()
    assert KEY.hex() not in output.err + output.out
    assert ports[0].closed and ports[0].frames == (6 if success else 2)
    stages = []
    for line in output.err.splitlines():
        if line.startswith("Serial status failed:"):
            assert not success and "ResetAES" in line
            continue
        stamp, stage, counts = line.split(" ", 2)
        assert datetime.fromisoformat(stamp).tzinfo
        assert re.fullmatch(r"tx=\d+ rx=\d+ (ok|failed|timeout)", counts)
        stages.append(stage)
        if stage == "ResetAES":
            assert counts.startswith(f"tx=6 rx={len(reply)} ")
            assert counts.endswith("ok") == success
    expected = ["Open", "VerifyPort", "BluetoothAlert", "ResetAES"]
    if success:
        assert code == 0
        result = json.loads(output.out)
        assert result["sessionConfirmed"] and result["flagInterpretation"] == "provisional"
        fields = result["status"]
        assert (fields["rawFlagByte1"], fields["rawFlagByte2"]) == (0x82, 0x41)
        expected += ["ClearError", "GetPersistentValueCount", "NewAES", "GetStatus"]
    else:
        assert code == 1 and not output.out
    assert stages == expected + ["Close"]


@pytest.mark.parametrize("case,expected", [
    ("prompt", 0), ("pipe", 0), ("timeout", 1), ("leaky_error", 1),
    ("invalid", 1), ("no_consent", 2), ("interrupt", 130),
])
def test_private_capture(case, expected, ports, monkeypatch, capsys, tmp_path):
    from maker3 import capture

    monkeypatch.setenv("HOME", str(tmp_path))
    args = ["--port", MOCK_PORT]
    if case != "no_consent":
        args.append("--allow-clear-errors")
    if case == "pipe":
        args.append("--key-stdin")
        monkeypatch.setattr(sys, "stdin", io.StringIO(KEY.hex() + "\n"))

    def prompt(_):
        assert case not in ("pipe", "no_consent")
        if case == "interrupt":
            raise KeyboardInterrupt
        return KEY.hex() + ("!" if case == "invalid" else "")

    monkeypatch.setattr(getpass, "getpass", prompt)
    original = fk._DummyPeer.exchange

    def exchange(peer, request):
        peer.status_inner = bytes.fromhex("00 09 60 02 01 12 34 89 ab cd ef")
        if peer.step == 4:
            if case == "timeout":
                return b""
            if case == "leaky_error":
                print(KEY.hex(), file=sys.stderr)
                raise OSError(KEY.hex().upper())
        return original(peer, request)

    monkeypatch.setattr(fk._DummyPeer, "exchange", exchange)
    assert capture.main(args) == expected
    output = capsys.readouterr()
    folder, = (tmp_path / "Maker3Diagnostics").iterdir()
    assert str(folder) in output.err and not output.out
    assert folder.stat().st_mode & 0o777 == 0o700
    files = {path.name: path.read_text() for path in folder.iterdir()}
    assert set(files) == {"diagnostics.log", "status.json", "exit-code.txt"}
    assert all(path.stat().st_mode & 0o777 == 0o600 for path in folder.iterdir())
    assert KEY.hex() not in (output.err + "".join(files.values())).lower()
    assert files["exit-code.txt"] == f"{expected}\n"
    result = json.loads(files["status.json"])
    log = files["diagnostics.log"]
    if expected == 0:
        assert result["sessionConfirmed"] and result["status"]["rawFlagByte1"] == 2
        assert "GetStatus tx=18 rx=18 ok" in log and ports[0].frames == 6
    else:
        assert result is None
    if case in ("timeout", "leaky_error"):
        assert "GetStatus " in log and ("timeout" if case == "timeout" else "failed") in log
    if case in ("invalid", "no_consent", "interrupt"):
        assert not ports
    else:
        assert len(ports) == 1 and ports[0].closed and "Close " in log


def test_capture_storage_failure_before_prompt(ports, monkeypatch, tmp_path):
    from maker3 import capture

    monkeypatch.setenv("HOME", str(tmp_path))
    (tmp_path / "Maker3Diagnostics").touch()
    monkeypatch.setattr(getpass, "getpass", lambda _: pytest.fail("unexpected prompt"))
    assert capture.main(["--port", MOCK_PORT, "--allow-clear-errors"]) == 1
    assert not ports


def test_capture_preserves_nonstandard_exit_and_isolates_runs(monkeypatch, tmp_path):
    from maker3 import capture

    monkeypatch.setenv("HOME", str(tmp_path))

    def fail(args):
        print(KEY.hex())
        print(KEY.hex(), file=sys.stderr)
        return 42

    monkeypatch.setattr(cli, "main", fail)
    for _ in range(2):
        assert capture.main(["--port", MOCK_PORT, "--allow-clear-errors"]) == 42
    folders = list((tmp_path / "Maker3Diagnostics").iterdir())
    assert len(folders) == 2
    for folder in folders:
        assert (folder / "exit-code.txt").read_text() == "42\n"
        assert all(KEY.hex() not in f.read_text() for f in folder.iterdir())
