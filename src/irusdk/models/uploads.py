"""Models for ``/api/v2/uploads``, which stages files that library items then reference."""

from enum import StrEnum
from typing import Any

from .base import Model


class UploadState(StrEnum):
    """Where an upload is in its lifecycle."""

    PENDING = "pending"
    UPLOADED = "uploaded"
    ATTACHED = "attached"
    DETACHED = "detached"


class UploadStrategy(StrEnum):
    """How the bytes of an upload are sent."""

    S3_PRESIGNED_POST = "s3_presigned_post"
    S3_MULTIPART = "s3_multipart"


class UploadInstructions(Model):
    """
    How to send an upload's bytes. Which fields are set depends on ``strategy``.

    :ivar strategy: One of :class:`UploadStrategy`. An unknown value should be treated as an
        error, per Iru.
    :ivar method: ``POST`` for a presigned post, ``PUT`` for each multipart part.
    :ivar url: Presigned post only: where to send the form.
    :ivar fields: Presigned post only: form fields to send ahead of the ``file`` part.
    :ivar expires_at: When the presigned URL stops working.
    :ivar upload_id: Multipart only: already embedded in each part URL.
    :ivar part_count: Multipart only: how many parts to send.
    :ivar part_size: Multipart only: bytes per part, except the last.
    :ivar part_urls: Multipart only: one entry per part still missing. ``None`` once complete.
    :ivar completed: Multipart only: whether ``complete`` has succeeded.
    """

    strategy: str | None = None
    method: str | None = None
    url: str | None = None
    fields: dict[str, str] | None = None
    expires_at: str | None = None
    upload_id: str | None = None
    part_count: int | None = None
    part_size: int | None = None
    part_urls: list[dict[str, Any]] | None = None
    completed: bool | None = None


class Upload(Model):
    """
    An upload, as returned by ``/api/v2/uploads``.

    :ivar id: The upload's identifier: the ``file_id`` a library item field takes.
    :ivar state: One of :class:`UploadState`.
    :ivar file_type: The file type the upload was created for, such as
        ``"windows_custom_script"``.
    :ivar filename: The filename sent on create.
    :ivar size_bytes: The stored size. ``None`` until the upload is ``uploaded``.
    :ivar sha256: The content hash, preferred over ``md5`` when present. Either may be ``None``.
    :ivar md5: The content hash when ``sha256`` is absent.
    :ivar download_url: A short-lived download link, once the bytes are stored. ``None`` for
        auditors on Windows scripts, whose contents can carry credentials.
    :ivar download_url_expires_at: When ``download_url`` stops working.
    :ivar attached_library_item_id: The library item using the upload, while ``attached``.
    :ivar expires_at: When an upload never attached to anything is deleted.
    :ivar created_at: When the upload was created.
    :ivar upload: How to send the bytes; see :class:`UploadInstructions`.
    """

    id: str | None = None
    state: str | None = None
    file_type: str | None = None
    filename: str | None = None
    size_bytes: int | None = None
    sha256: str | None = None
    md5: str | None = None
    download_url: str | None = None
    download_url_expires_at: str | None = None
    attached_library_item_id: str | None = None
    expires_at: str | None = None
    created_at: str | None = None
    upload: UploadInstructions | None = None
