"""Upload operations, over ``/api/v2/uploads``."""

import asyncio
import time
from pathlib import Path
from typing import Any

import httpx

from .._core.errors import PayloadTransferError
from .._endpoints import uploads as endpoints
from .._transport._common import build_storage_kwargs
from .._transport.async_transport import AsyncTransport
from .._transport.sync_transport import SyncTransport
from ..models.uploads import Upload, UploadState, UploadStrategy
from . import copy_doc

# The store answers a successful presigned POST with an empty 204.
_UPLOAD_SUCCESS = 204

_OCTET_STREAM = "application/octet-stream"

# Iru may hold an upload at `pending` while it hashes the bytes; wait that out, briefly.
_PENDING_BUDGET = 60.0
_PENDING_BACKOFF_CAP = 5.0


def _presigned(reservation: Upload) -> tuple[str, dict[str, str]]:
    """
    Return the presigned POST's URL and form fields.

    :raises PayloadTransferError: When Iru chose multipart, which :meth:`UploadsAPI.upload_file`
        does not drive, or sent an unusable reservation.
    :rtype: tuple[str, dict[str, str]]
    """
    instructions = reservation.upload
    strategy = instructions.strategy if instructions else None
    if strategy != UploadStrategy.S3_PRESIGNED_POST:
        raise PayloadTransferError(
            "upload_file only sends presigned-post uploads; drive this one with create, the "
            "part URLs it returns, and complete",
            strategy=strategy,
            upload_id=reservation.id,
        )
    if not instructions or not instructions.url or not reservation.id:
        raise PayloadTransferError("The upload reservation carried no URL or id")
    return instructions.url, instructions.fields or {}


def _check_transfer(response: httpx.Response) -> None:
    """Raise with what the store said, unless it accepted the file."""
    if response.status_code != _UPLOAD_SUCCESS:
        raise PayloadTransferError(
            f"Object storage rejected the file (HTTP {response.status_code}): {response.text}"
        )


def _still_pending(upload: Upload, waited: float) -> bool:
    return upload.state == UploadState.PENDING and waited < _PENDING_BUDGET


class UploadsAPI:
    """
    Upload operations on a blocking client.

    An upload stages a file for a library item field that takes a ``file_id``, such as a signed
    PowerShell script. Most callers want :meth:`upload_file`; :meth:`create`, :meth:`get` and
    :meth:`complete` are there for the multipart flow it does not drive.

    :param transport: The client's transport.
    :type transport: SyncTransport
    """

    def __init__(self, transport: SyncTransport) -> None:
        self._transport = transport

    def create(
        self, *, file_type: str, filename: str, file_size: int, upload_id: str | None = None
    ) -> Upload:
        """
        Reserve an upload. The returned ``upload`` field says how to send the bytes.

        :param file_type: What the file is for, such as ``"windows_custom_script"``. The
            library item field that takes the file names the type it accepts.
        :type file_type: str
        :param filename: The filename to record. No path separators.
        :type filename: str
        :param file_size: The file's size in bytes.
        :type file_size: int
        :param upload_id: A UUID to use as the upload's id. Iru assigns one when omitted.
        :type upload_id: str | None
        :rtype: Upload
        """
        return self._transport.send(
            endpoints.create_upload(
                file_type=file_type, filename=filename, file_size=file_size, upload_id=upload_id
            )
        )

    def get(self, upload_id: str) -> Upload:
        """
        Read an upload's state. Once stored, it carries a short-lived ``download_url``.

        This is also how to read back a Windows script: Iru never returns the script text, only
        the ``file_id`` of the ``.ps1`` it stored.

        :param upload_id: The upload's id.
        :type upload_id: str
        :rtype: Upload
        """
        return self._transport.send(endpoints.get_upload(upload_id))

    def complete(self, upload_id: str) -> Upload:
        """
        Finish a multipart upload once every part has been sent.

        :param upload_id: The upload's id.
        :type upload_id: str
        :rtype: Upload
        """
        return self._transport.send(endpoints.complete_upload(upload_id))

    def upload_file(
        self,
        file: Path,
        *,
        file_type: str,
        filename: str | None = None,
        upload_id: str | None = None,
    ) -> Upload:
        """
        Send a file to Iru's object storage and return the upload, ready to attach.

        Reserves the upload, posts the bytes straight to the store, then reads the upload back,
        waiting up to a minute while Iru still reports it ``pending``. Pass the result's ``id``
        as the ``file_id`` of the field that takes it. An upload nothing attaches is deleted
        after 24 hours.

        Handles presigned-post uploads, which Iru uses for every file up to 5 GB.

        :param file: The file on disk.
        :type file: Path
        :param file_type: What the file is for, such as ``"windows_custom_script"``.
        :type file_type: str
        :param filename: The filename to record, when it should differ from the file's own.
        :type filename: str | None
        :param upload_id: A UUID to use as the upload's id. Iru assigns one when omitted.
        :type upload_id: str | None
        :raises PayloadTransferError: When the store refuses the file, or Iru asks for a
            multipart upload.
        :rtype: Upload
        """
        name = filename or file.name
        reservation = self.create(
            file_type=file_type,
            filename=name,
            file_size=file.stat().st_size,
            upload_id=upload_id,
        )
        url, fields = _presigned(reservation)
        with httpx.Client(**build_storage_kwargs(self._transport.config)) as storage:
            with file.open("rb") as body:
                response = storage.post(
                    url, data=fields, files={"file": (name, body, _OCTET_STREAM)}
                )
        _check_transfer(response)
        return self._settled(reservation.id or "")

    def _settled(self, upload_id: str) -> Upload:
        waited, attempt = 0.0, 0
        upload = self.get(upload_id)
        while _still_pending(upload, waited):
            delay = min(0.5 * 2**attempt, _PENDING_BACKOFF_CAP)
            time.sleep(delay)
            waited += delay
            attempt += 1
            upload = self.get(upload_id)
        return upload


class AsyncUploadsAPI:
    """
    Upload operations on an asyncio client.

    :param transport: The client's transport.
    :type transport: AsyncTransport
    """

    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    @copy_doc(UploadsAPI.create)
    async def create(
        self, *, file_type: str, filename: str, file_size: int, upload_id: str | None = None
    ) -> Upload:
        return await self._transport.send(
            endpoints.create_upload(
                file_type=file_type, filename=filename, file_size=file_size, upload_id=upload_id
            )
        )

    @copy_doc(UploadsAPI.get)
    async def get(self, upload_id: str) -> Upload:
        return await self._transport.send(endpoints.get_upload(upload_id))

    @copy_doc(UploadsAPI.complete)
    async def complete(self, upload_id: str) -> Upload:
        return await self._transport.send(endpoints.complete_upload(upload_id))

    @copy_doc(UploadsAPI.upload_file)
    async def upload_file(
        self,
        file: Path,
        *,
        file_type: str,
        filename: str | None = None,
        upload_id: str | None = None,
    ) -> Upload:
        name = filename or file.name
        reservation = await self.create(
            file_type=file_type,
            filename=name,
            file_size=file.stat().st_size,
            upload_id=upload_id,
        )
        url, fields = _presigned(reservation)
        storage_kwargs: dict[str, Any] = build_storage_kwargs(self._transport.config)
        async with httpx.AsyncClient(**storage_kwargs) as storage:
            with file.open("rb") as body:
                response = await storage.post(
                    url, data=fields, files={"file": (name, body, _OCTET_STREAM)}
                )
        _check_transfer(response)
        return await self._settled(reservation.id or "")

    async def _settled(self, upload_id: str) -> Upload:
        waited, attempt = 0.0, 0
        upload = await self.get(upload_id)
        while _still_pending(upload, waited):
            delay = min(0.5 * 2**attempt, _PENDING_BACKOFF_CAP)
            await asyncio.sleep(delay)
            waited += delay
            attempt += 1
            upload = await self.get(upload_id)
        return upload
