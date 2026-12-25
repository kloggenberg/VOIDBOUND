"""Verify launch modes without opening a window."""

import runpy
from pathlib import Path
from unittest.mock import patch

import pytest


@pytest.mark.parametrize("args", [[], ["--showcase"], ["--arena"]])
def test_launch_mode(args: list[str]) -> None:
    """Start the approved bay unless the original arena is explicitly selected."""
    launcher = Path(__file__).resolve().parents[1] / "main.py"
    with (
        patch("sys.argv", [str(launcher), *args]),
        patch("voidbound.showcase.bay.explore") as bay,
        patch("voidbound.core.game.run") as arena,
    ):
        runpy.run_path(str(launcher), run_name="__main__")
    if "--arena" in args:
        arena.assert_called_once_with()
        bay.assert_not_called()
    else:
        bay.assert_called_once_with()
        arena.assert_not_called()
