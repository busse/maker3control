# Status experiments and tests

The app rehearsal in [the release notes](../CHANGELOG.md) used Cricut Design Space. The separate Python status client has only been exercised with mocks. You do not need it for Starling House.

## In-memory tests

Install the dev extra as described in the README. Run `python -m maker3 status --offline --profile maker3 --json`. The client creates dummy inputs and consumes a synthetic status response. Expect `simulated` to be true. Motion and material labels are provisional. Raw flag bytes are returned in wire order. The separate legacy HMAC simulator does not implement NewAES.

The Python tests cover framing, setup failures, timeouts, terminal input, private diagnostic capture and cleanup with mocked serial. The JavaScript UI tests use a fake document. They do not launch Design Space.

### Optional upstream comparison

For comparison against [FreeKnife's upstream device module](https://github.com/OddPig/FreeKnife/blob/3dd2bc62041800d2300c32805bc48a63c5d8e1a2/src/main/UnofficialCricutDevice/index.js), set `FREEKNIFE_JS` to the absolute path of a separately obtained, trusted copy before running pytest. The harness checks SHA-256 against `9109ed8194d68084a6067bd6349bf054e8327bf83167cc28386e741d3f07ba4e`. It uses an in-memory serial substitute and synthetic replies. The repository includes no upstream module. A passing comparison is evidence about the reference client only.

## Serial limitations

The experimental serial path requires a compatible externally supplied credential. Its provisioning and scope are unknown. A live request can change machine state via ResetAES and ClearError before session confirmation. No live standalone run was performed. Do not use dummy credentials on hardware.

The macOS Maker 3 profile checks the port name and opened descriptor. This cannot establish physical identity. The serial lock is advisory. The client confirms the exchange only after a validated status reply. A timeout alone cannot diagnose the credential.

The optional capture wrapper stores stage counts, a filtered status result and an exit code under ~/Maker3Diagnostics. Keep local logs private. Do not publish credentials, raw device captures or account details. Report reproducible failures with synthetic inputs.
