"""One Maker 3 status attempt with private, allowlisted diagnostics."""
import argparse
from contextlib import ExitStack, redirect_stderr, redirect_stdout
from datetime import datetime, timezone
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile

from . import cli


_STAGE = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{3}\+00:00 "
    r"(?:Open|VerifyPort|BluetoothAlert|ResetAES|ClearError|GetPersistentValueCount|"
    r"NewAES|GetStatus|Close) tx=[0-9]{1,6} rx=[0-9]{1,6} (?:ok|failed|timeout)"
)
_FIELDS = {
    "notMoving", "materialLoaded", "rawFlagByte1", "rawFlagByte2",
    "raw16", "raw32", "persistentValueCount",
    *(f"unknown{i}" for i in range(1, 14)),
}


def _safe_status(output: str) -> dict | None:
    try:
        result = json.loads(output)
    except ValueError:
        return None
    if (not isinstance(result, dict) or result.get("sessionConfirmed") is not True
            or result.get("simulated") is not False
            or result.get("flagInterpretation") != "provisional"):
        return None
    fields = result.get("status")
    if not isinstance(fields, dict):
        return None
    if any(type(fields.get(k)) is not int or not 0 <= fields[k] <= 255
           for k in ("rawFlagByte1", "rawFlagByte2")):
        return None
    return {
        "simulated": False, "sessionConfirmed": True, "flagInterpretation": "provisional",
        "status": {k: v for k, v in fields.items()
                   if k in _FIELDS and type(v) is int and 0 <= v <= 0xffffffff},
    }


def _private_file(path: Path):
    return open(path, "x", encoding="utf-8", opener=lambda p, flags: os.open(p, flags, 0o600))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m maker3.capture", allow_abbrev=False)
    parser.add_argument("--port", required=True)
    parser.add_argument("--allow-clear-errors", action="store_true",
                        help="acknowledge that setup can clear device errors")
    parser.add_argument("--key-stdin", action="store_true", help="use a protected pipe")
    args = parser.parse_args(argv)
    command = ["status", "--profile", "maker3", "--freeknife-port", args.port,
               "--diagnostics", "--json"]
    if args.allow_clear_errors:
        command.append("--allow-clear-errors")
    if args.key_stdin:
        command.append("--key-stdin")

    code = None
    try:
        root = Path.home() / "Maker3Diagnostics"
        root.mkdir(mode=0o700, exist_ok=True)
        if root.is_symlink() or not root.is_dir():
            raise OSError("invalid capture root")
        prefix = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ-")
        folder = Path(tempfile.mkdtemp(prefix=prefix, dir=root))
        print(f"Capture directory: {folder}", file=sys.stderr)
        with ExitStack() as stack:
            log, status, exit_file = [
                stack.enter_context(_private_file(folder / name))
                for name in ("diagnostics.log", "status.json", "exit-code.txt")
            ]
            out, err = io.StringIO(), io.StringIO()
            # Never persist arbitrary CLI text, exception messages or prompt input.
            with redirect_stdout(out), redirect_stderr(err):
                try:
                    code = cli.main(command)
                except KeyboardInterrupt:
                    code = 130
                except SystemExit as exc:
                    code = exc.code if isinstance(exc.code, int) else 1
                except Exception:
                    code = 1
            print(code, file=exit_file, flush=True)
            for line in err.getvalue().splitlines():
                if _STAGE.fullmatch(line):
                    print(line, file=log)
            if code:
                reason = {2: "Check arguments, consent and dependencies", 130: "Interrupted"}
                print(reason.get(code, "Status failed"), file=log)
            result = _safe_status(out.getvalue()) if code == 0 else None
            print(json.dumps(result), file=status)
            if code == 0 and result is None:
                print("Status output could not be validated", file=log)
    except OSError:
        print("Capture storage failed. Files may be incomplete.", file=sys.stderr)
        return 1 if code is None else code
    print(f"Status exit code: {code}", file=sys.stderr)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
