from pathlib import Path

import pytest

from .. import cache
from ..schema import FFMpegFilter


def test_get_cache_path_does_not_create_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # get_cache_path() runs at import time; creating the directory there breaks
    # read-only installs (e.g. a root-owned virtualenv used by a non-root user).
    package_dir = tmp_path / "ffmpeg_core" / "common"
    package_dir.mkdir(parents=True)
    monkeypatch.setattr(cache, "__file__", str(package_dir / "cache.py"))

    assert cache.get_cache_path() == package_dir / "cache"
    assert not (package_dir / "cache").exists()


def test_get_cache_path_works_on_read_only_package_dir(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    package_dir = tmp_path / "ffmpeg_core" / "common"
    package_dir.mkdir(parents=True)
    monkeypatch.setattr(cache, "__file__", str(package_dir / "cache.py"))
    package_dir.chmod(0o555)
    try:
        assert cache.get_cache_path() == package_dir / "cache"
    finally:
        package_dir.chmod(0o755)


def test_load_without_cache_directory_raises_file_not_found(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(cache, "cache_path", tmp_path / "missing")
    monkeypatch.setattr(cache, "_iter_data_cache_paths", lambda: ())

    with pytest.raises(FileNotFoundError):
        cache.load(FFMpegFilter, "foo")


def test_save_creates_missing_cache_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    missing = tmp_path / "missing"
    monkeypatch.setattr(cache, "cache_path", missing)
    monkeypatch.setattr(cache, "_iter_data_cache_paths", lambda: ())

    ffmpeg_filter = FFMpegFilter(name="foo", description="bar")
    cache.save(ffmpeg_filter, ffmpeg_filter.name)

    assert (missing / "FFMpegFilter" / "foo.json").exists()
    assert cache.load(FFMpegFilter, "foo") == ffmpeg_filter
