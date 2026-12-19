"""Command-line interface. Preview jobs or request status. No job transmission.

    maker3 preview file.svg [--mat 12x24] [--tool pen]

    maker3 status --offline [--two-byte-length] [--json]
"""

from __future__ import annotations

import argparse
import json
import sys
import xml.etree.ElementTree as ElementTree

from maker3.job import MAT_12X12, MAT_12X24, Job, Tool, job_from_polylines
from maker3.svg import parse_svg_paths

_MATS = {"12x12": MAT_12X12, "12x24": MAT_12X24}
_TOOLS = {"pen": Tool.PEN, "blade": Tool.FINE_POINT_BLADE}


def _read_svg_path_ds(svg_path: str) -> list[str]:
    tree = ElementTree.parse(svg_path)
    root = tree.getroot()
    ds: list[str] = []
    for element in root.iter():
        tag = element.tag.rsplit("}", 1)[-1]  # strip any XML namespace
        if tag == "path":
            d = element.get("d")
            if d:
                ds.append(d)
    return ds


def _preview(args: argparse.Namespace) -> int:
    ds = _read_svg_path_ds(args.svg)
    if not ds:
        print(f"no <path> elements found in {args.svg}", file=sys.stderr)
        return 1
    polylines = parse_svg_paths(ds)
    job = job_from_polylines(polylines, _TOOLS[args.tool], _MATS[args.mat])
    _print_job(job)
    return 0


def _print_job(job: Job) -> None:
    bounds = job.bounds()
    print(f"mat:       {job.mat.name} ({job.mat.width_in} x {job.mat.height_in} in)")
    print(f"tool:      {job.tool_paths[0].tool.value if job.tool_paths else '-'}")
    print(f"polylines: {sum(len(tp.polylines) for tp in job.tool_paths)}")
    print(f"segments:  {job.segment_count()}")
    if bounds is not None:
        lo, hi = bounds
        print(f"bounds:    ({lo.x:.3f}, {lo.y:.3f}) .. ({hi.x:.3f}, {hi.y:.3f}) in")
    print(f"fits mat:  {'yes' if job.fits_mat() else 'NO — content is off the mat'}")


def _needs_session(name: str) -> int:
    print(
        f"`{name}` requires motion support. Only status is implemented on serial.\n"
        f"See docs/STATUS.md. `preview` works without a machine.",
        file=sys.stderr,
    )
    return 2


def _status(args: argparse.Namespace) -> int:
    if args.offline and (args.port is not None or args.allow_clear_errors or args.key_stdin or args.diagnostics):
        print("Serial options cannot be combined with --offline.", file=sys.stderr)
        return 2
    if not args.offline and (not args.port or not args.profile or not args.allow_clear_errors):
        print("Choose --offline or specify --profile maker3|freeknife, --freeknife-port PORT and --allow-clear-errors. "
              "FreeKnife clears errors during setup. Maker 3 compatibility is unverified.",
              file=sys.stderr)
        return 2
    try:
        from .freeknife import offline_client, serial_status
    except ModuleNotFoundError as exc:
        if exc.name != "cryptography":
            raise
        print("Install the interop extra with pip install -e '.[interop]'", file=sys.stderr)
        return 2
    from secrets import token_bytes

    try:
        if args.offline:
            dummy = token_bytes(32)
            with offline_client(dummy, peer_credential=dummy, profile=args.profile or "freeknife",
                                two_byte_length=args.two_byte_length) as client:
                fields = client.status()
        else:
            import getpass
            import warnings
            from .transport import maker3_port_identity
            expected_port = maker3_port_identity(args.port) if args.profile == "maker3" else None
            if args.key_stdin:
                raw = sys.stdin.readline(128).strip()
            else:
                with warnings.catch_warnings():
                    warnings.simplefilter("error", getpass.GetPassWarning)
                    try:
                        raw = getpass.getpass("FreeKnife credential (64 hex digits): ").strip()
                    except getpass.GetPassWarning:
                        raise ValueError("No hidden prompt available. Use --key-stdin.") from None
            if len(raw) != 64 or any(c not in "0123456789abcdefABCDEF" for c in raw):
                raise ValueError("expected 64 hexadecimal digits")
            fields = serial_status(args.port, bytes.fromhex(raw),
                                   allow_clear_errors=args.allow_clear_errors, profile=args.profile,
                                   expected_port=expected_port, diagnostics=args.diagnostics,
                                   two_byte_length=args.two_byte_length)
    except (OSError, ValueError, RuntimeError, EOFError) as exc:
        print(f"{'Offline' if args.offline else 'Serial'} status failed: {exc}", file=sys.stderr)
        return 1
    if args.json:
        result = {"simulated": args.offline, "status": fields}
        if not args.offline:
            result["sessionConfirmed"] = True
        if args.profile == "maker3":
            result["flagInterpretation"] = "provisional"
        print(json.dumps(result))
    else:
        name = "Maker 3" if args.profile == "maker3" else "FreeKnife"
        print(f"Simulated {name} status (offline)" if args.offline else f"{name} serial status")
        if not args.offline:
            print("Session confirmed by GetStatus")
        if args.profile == "maker3":
            print(f"Raw flag bytes: 0x{fields['rawFlagByte1']:02X} 0x{fields['rawFlagByte2']:02X}")
            print("Provisional interpretations of motion and material flags")
        print("Motion:", "stopped" if fields["notMoving"] else "moving")
        print("Material:", "loaded" if fields["materialLoaded"] else "unloaded")
        if args.profile == "maker3":
            print("Persistent-value count:", fields["persistentValueCount"])
            print(f"Raw fields: 0x{fields['raw16']:04X} 0x{fields['raw32']:08X}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="maker3", description="Cricut Maker 3 host")
    sub = parser.add_subparsers(dest="command", required=True)

    preview = sub.add_parser("preview", help="parse an SVG into a job and print a summary")
    preview.add_argument("svg")
    preview.add_argument("--mat", choices=_MATS, default="12x12")
    preview.add_argument("--tool", choices=_TOOLS, default="pen")
    preview.set_defaults(func=_preview)

    from .plan import run_plan

    plan = sub.add_parser("plan", help="offline pen moves in mat inches (JSON)")
    plan.add_argument("svg")
    plan.add_argument("--mat", choices=_MATS, default="12x12")
    plan.add_argument("--units-per-inch", required=True, type=float)
    plan.add_argument("--x", type=float, default=0, help="origin offset in inches")
    plan.add_argument("--y", type=float, default=0, help="origin offset in inches")
    plan.set_defaults(func=lambda a: run_plan(a, _MATS[a.mat]))

    status = sub.add_parser("status", help="offline or experimental FreeKnife status", allow_abbrev=False)
    status.add_argument("--freeknife-port", dest="port", metavar="PORT",
                        help="explicit FreeKnife serial device (Maker 3 unverified)")
    status.add_argument("--allow-clear-errors", action="store_true",
                        help="acknowledge that the FreeKnife handshake clears device errors")
    status.add_argument("--key-stdin", action="store_true",
                        help="read one hex credential line from stdin instead of hidden prompt")
    status.add_argument("--offline", action="store_true", help="use a mock serial device")
    status.add_argument("--profile", choices=("freeknife", "maker3"),
                        help="required for serial (maker3 selects wide framing)")
    status.add_argument("--two-byte-length", action="store_true", help="use wide FreeKnife lengths")
    status.add_argument("--diagnostics", action="store_true",
                        help="write serial stage timestamps, byte counts and outcomes to stderr")
    status.add_argument("--json", action="store_true", help="include all decoded flags")
    status.set_defaults(func=_status)

    for name in ("draw", "cut"):
        stub = sub.add_parser(name, help="requires the machine session (not implemented)")
        stub.set_defaults(func=lambda _args, _name=name: _needs_session(_name))

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
