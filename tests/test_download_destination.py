import os

import httpx
import pytest

from json_api_forge import AsyncEditorControlPlaneClient, EditorControlPlaneClient


async def download(asynchronous, target, handler, **options):
    transport = httpx.MockTransport(handler)
    session = "jfe_session_" + "X" * 48
    if asynchronous:
        async with AsyncEditorControlPlaneClient("https://forge.test", transport=transport) as client:
            client.set_session_token(session)
            return await client.download_attachment("item", target, **options)
    with EditorControlPlaneClient("https://forge.test", transport=transport) as client:
        client.set_session_token(session)
        return client.download_attachment("item", target, **options)


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("linked", [False, True])
async def test_parent_changed_during_download(tmp_path, asynchronous, linked):
    parent = tmp_path / "chosen"
    parent.mkdir()
    original = tmp_path / "original"
    outside = tmp_path / "other"
    outside.mkdir()
    (parent / "item").write_bytes(b"previous")
    (outside / "item").write_bytes(b"other")

    def swap(request):
        parent.rename(original)
        if linked:
            try:
                parent.symlink_to(outside, target_is_directory=True)
            except OSError:
                pytest.skip("directory links unavailable")
        else:
            parent.mkdir()
        return httpx.Response(200, content=b"download")

    with pytest.raises(ValueError, match="parent changed"):
        await download(asynchronous, parent / "item", swap)
    assert (original / "item").read_bytes() == b"previous"
    assert (outside / "item").read_bytes() == b"other"
    assert sorted(p.name for p in parent.iterdir()) == (["item"] if linked else [])


@pytest.mark.skipif(os.name != "posix", reason="requires POSIX directory descriptors")
@pytest.mark.parametrize("asynchronous", [False, True])
async def test_parent_changed_before_commit_cleans_original_directory(tmp_path, monkeypatch, asynchronous):
    parent = tmp_path / "chosen"
    parent.mkdir()
    original = tmp_path / "original"
    target = parent / "item"
    target.write_bytes(b"previous")
    sync = os.fsync

    def swap(fd):
        sync(fd)
        if not original.exists():
            parent.rename(original)
            parent.mkdir()
            target.write_bytes(b"other")

    monkeypatch.setattr(os, "fsync", swap)
    with pytest.raises(ValueError, match="parent changed"):
        await download(asynchronous, target, lambda _: httpx.Response(200, content=b"download"))
    for directory, expected in [(original, b"previous"), (parent, b"other")]:
        assert list(directory.iterdir()) == [directory / "item"]
        assert (directory / "item").read_bytes() == expected
