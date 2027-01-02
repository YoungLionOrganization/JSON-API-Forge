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


@pytest.mark.parametrize("asynchronous", [False, True])
@pytest.mark.parametrize("after_commit", [False, True])
async def test_download_distinguishes_file_and_directory_sync_failure(tmp_path, monkeypatch, asynchronous, after_commit):
    import stat

    import json_api_forge as sdk
    from json_api_forge import control_plane

    if after_commit and not control_plane._DIRECTORY_FDS:
        pytest.skip("no directory sync on this platform")
    target = tmp_path / "document"
    target.write_bytes(b"previous")
    sync = os.fsync

    def fail(fd):
        if stat.S_ISDIR(os.fstat(fd).st_mode) == after_commit:
            raise OSError("simulated sync failure")
        sync(fd)

    monkeypatch.setattr(os, "fsync", fail)
    with pytest.raises(OSError) as error:
        await download(asynchronous, target, lambda _: httpx.Response(200, content=b"new"))
    assert list(tmp_path.iterdir()) == [target]
    if after_commit:
        assert isinstance(error.value, sdk.ForgeAttachmentDurabilityError)
        assert error.value.committed is True and error.value.destination == target.resolve()
        assert isinstance(error.value.__cause__, OSError)
        assert str(tmp_path) not in str(error.value)
        assert target.read_bytes() == b"new"
    else:
        assert not getattr(error.value, "committed", False)
        assert target.read_bytes() == b"previous"


@pytest.mark.parametrize("asynchronous", [False, True])
async def test_no_overwrite_preserves_existing_and_newly_created_files(tmp_path, asynchronous):
    target = tmp_path / "report"
    target.write_bytes(b"old")

    def no_io(request):
        pytest.fail("existing destination should be detected before the download")

    for invalid in (None, 1, "false"):
        with pytest.raises(TypeError, match="overwrite"):
            await download(asynchronous, target, no_io, overwrite=invalid)
    with pytest.raises(ValueError, match="directory"):
        await download(asynchronous, tmp_path, no_io, overwrite=True)
    with pytest.raises(FileExistsError):
        await download(asynchronous, target, no_io, overwrite=False)
    assert target.read_bytes() == b"old"

    def respond(request):
        return httpx.Response(200, content=b"download")

    await download(asynchronous, target, respond, overwrite=True)
    assert target.read_bytes() == b"download"
    target.unlink()

    def create_during_request(request):
        target.write_bytes(b"concurrent")
        return respond(request)

    with pytest.raises(FileExistsError):
        await download(asynchronous, target, create_during_request, overwrite=False)
    assert target.read_bytes() == b"concurrent"
    target.unlink()
    result = await download(asynchronous, target, respond, overwrite=False)
    assert result.data.read_bytes() == b"download"
    assert list(tmp_path.iterdir()) == [target]
