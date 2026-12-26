"""Check display-ready artwork reuse and cache boundaries."""

from pathlib import Path
from unittest.mock import patch

import pygame
import pytest

from voidbound.rendering.assets import AssetManager


def test_image_variants_and_session_lifetime(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Reuse identical requests and separate sizes, transparency and sessions."""
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    pygame.display.init()
    try:
        pygame.display.set_mode((1, 1))
        source = pygame.Surface((8, 8), pygame.SRCALPHA)
        source.fill((100, 80, 60, 128))
        pygame.image.save(source, tmp_path / "tile.png")
        assets = AssetManager(tmp_path)
        with patch("pygame.image.load", wraps=pygame.image.load) as load:
            tile = assets.image("tile.png", size=(4, 4))
            assert assets.image("tile.png", size=(4, 4)) is tile
            load.assert_called_once_with(tmp_path / "tile.png")
        assert tile.get_size() == (4, 4)
        assert tile.get_at((0, 0)).a == 128
        opaque = assets.image("tile.png", size=(4, 4), alpha=False)
        assert opaque.get_at((0, 0)).a == 255
        assert assets.image("tile.png").get_size() == (8, 8)
        assert AssetManager(tmp_path).image("tile.png", size=(4, 4)) is not tile
    finally:
        pygame.display.quit()
