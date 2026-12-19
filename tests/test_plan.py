import json
from pathlib import Path

import pytest

from maker3.cli import main


def test_square(capsys):
    svg = Path(__file__).resolve().parents[1] / "examples" / "square.svg"
    assert main(["plan", str(svg), "--units-per-inch", "96", "--x", "1", "--y", "1"]) == 0
    p = json.loads(capsys.readouterr().out)
    assert p["offline"] and p["tool"] == "pen" and p["units"] == "in"
    assert p["drawLength"] == 4
    assert p["moves"] == [["move", 1, 1], ["draw", 2, 1], ["draw", 2, 2],
                          ["draw", 1, 2], ["draw", 1, 1], ["lift"]]


def test_disconnected(tmp_path, capsys):
    svg = tmp_path / "test.svg"
    svg.write_text('<svg><g><path d="M0 13 H0 H1 M3 13 v1"/></g></svg>')
    assert main(["plan", str(svg), "--units-per-inch", "1", "--mat", "12x24"]) == 0
    p = json.loads(capsys.readouterr().out)
    assert p["drawLength"] == 2
    assert p["moves"][2:4] == [["lift"], ["move", 3, 13]]


@pytest.mark.parametrize("body,scale", [
    ('<path d="M0 0 L1 1"/>', 'nan'), ('<path d="M0 0 L1 1"/>', '0'),
    ('<path d="M0 0 L13 1"/>', '1'), ('<path d="M0 0 L1"/>', '1'),
    ('<path d="M0 0 B1 1"/>', '1'), ('<path d="M0 0 L1e400 1"/>', '1'),
    ('<path d="M0 0 Z"/>', '1'), ('<rect/>', '1'),
    ('<path transform="scale(2)" d="M0 0 L1 1"/>', '1'),
])
def test_rejected(tmp_path, capsys, body, scale):
    svg = tmp_path / "test.svg"
    svg.write_text(f"<svg>{body}</svg>")
    assert main(["plan", str(svg), "--units-per-inch", scale]) == 1
    assert not capsys.readouterr().out
