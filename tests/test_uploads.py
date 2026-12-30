"""The v2 upload service: reserve, post to object storage, wait for the upload to settle."""

import httpx
import pytest
import respx

from conftest import BASE_URL, ClientAdapter
from irusdk import PayloadTransferError

UPLOADS = f"{BASE_URL}/api/v2/uploads"
STORE = "https://iru-uploads.s3.amazonaws.com/"
UPLOAD_ID = "33333333-3333-3333-3333-333333333333"


def _reservation(strategy: str = "s3_presigned_post") -> dict:
    upload = {"strategy": strategy, "method": "POST", "url": STORE, "fields": {"key": "abc"}}
    if strategy == "s3_multipart":
        upload = {"strategy": strategy, "method": "PUT", "part_count": 2, "part_urls": []}
    return {
        "data": {
            "id": UPLOAD_ID,
            "state": "pending",
            "expires_at": "2026-12-31T00:00:00Z",
            "upload": upload,
        }
    }


def _upload(state: str) -> dict:
    return {
        "data": {
            "id": UPLOAD_ID,
            "state": state,
            "file_type": "windows_custom_script",
            "filename": "audit.ps1",
            "sha256": None if state == "pending" else "e3b0c442",
            "size_bytes": None if state == "pending" else 14,
        }
    }


@respx.mock
def test_upload_file_posts_to_the_store_and_waits(any_client: ClientAdapter, tmp_path) -> None:
    script = tmp_path / "audit.ps1"
    script.write_text("Write-Output 1")
    reserve = respx.post(UPLOADS).mock(return_value=httpx.Response(201, json=_reservation()))
    store = respx.post(STORE).mock(return_value=httpx.Response(204))
    states = iter([_upload("pending"), _upload("uploaded")])
    respx.get(f"{UPLOADS}/{UPLOAD_ID}").mock(
        side_effect=lambda _: httpx.Response(200, json=next(states))
    )

    upload = any_client.call(
        any_client.client.uploads.upload_file, script, file_type="windows_custom_script"
    )

    assert upload.state == "uploaded"
    assert upload.sha256 == "e3b0c442"
    assert reserve.calls.last.request.read() == (
        b'{"file_type":"windows_custom_script","filename":"audit.ps1","file_size":14}'
    )
    sent = store.calls.last.request
    assert "authorization" not in sent.headers
    body = sent.read()
    assert body.index(b'name="key"') < body.index(b'name="file"')


@respx.mock
def test_upload_file_refuses_multipart(any_client: ClientAdapter, tmp_path) -> None:
    script = tmp_path / "huge.ps1"
    script.write_text("x")
    respx.post(UPLOADS).mock(return_value=httpx.Response(201, json=_reservation("s3_multipart")))

    with pytest.raises(PayloadTransferError, match="presigned-post"):
        any_client.call(
            any_client.client.uploads.upload_file, script, file_type="custom_app_installer"
        )


@respx.mock
def test_store_rejection_is_a_transfer_error(any_client: ClientAdapter, tmp_path) -> None:
    script = tmp_path / "audit.ps1"
    script.write_text("x")
    respx.post(UPLOADS).mock(return_value=httpx.Response(201, json=_reservation()))
    respx.post(STORE).mock(return_value=httpx.Response(403, text="<Error>Expired</Error>"))

    with pytest.raises(PayloadTransferError, match="HTTP 403"):
        any_client.call(
            any_client.client.uploads.upload_file, script, file_type="windows_custom_script"
        )
