"""변환 보조 함수 단위 테스트."""
from pathlib import Path

import pytest

from app.main import normalize_float_string
from app.services.shapefile import _safe_member_path, try_parse_float
from app.services.tiler import TilerOptions, build_mago_command


@pytest.mark.parametrize("raw, expected", [("12.5", 12.5), (" 3 ", 3.0), ("", None), (None, None), ("abc", None)])
def test_try_parse_float(raw, expected):
    assert try_parse_float(raw) == expected


def test_normalize_float_string():
    assert normalize_float_string("10.0", "skirt") == "10"
    with pytest.raises(ValueError):
        normalize_float_string("ten", "skirt")


def test_zip_member_path_blocks_traversal(tmp_path: Path):
    assert _safe_member_path(tmp_path, "a/b.shp") == (tmp_path / "a/b.shp").resolve()
    with pytest.raises(ValueError):
        _safe_member_path(tmp_path, "../evil.shp")


def test_build_mago_command(tmp_path: Path):
    opts = TilerOptions(coordinate_code="5186", height_column="height", skirt_height="10")
    cmd = build_mago_command(tmp_path / "in", tmp_path / "out", opts, terrain_path=tmp_path / "dem.tif")
    assert cmd[0] == "java" and "-jar" in cmd
    assert cmd[cmd.index("-c") + 1] == "5186"
    assert "-cc" in cmd
    assert cmd[cmd.index("-te") + 1].endswith("dem.tif")
