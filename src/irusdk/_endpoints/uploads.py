"""Upload endpoint definitions, over ``/api/v2/uploads``."""

from .._core.spec import RequestSpec, drop_none
from ..models.uploads import Upload
from .library_items import API_V2, DATA

_UPLOADS = f"{API_V2}/uploads"


def create_upload(
    *, file_type: str, filename: str, file_size: int, upload_id: str | None = None
) -> RequestSpec[Upload]:
    """Build the spec for reserving an upload."""
    payload = drop_none(id=upload_id, file_type=file_type, filename=filename, file_size=file_size)
    return RequestSpec(method="POST", path=_UPLOADS, json=payload, model=Upload, unwrap=DATA)


def get_upload(upload_id: str) -> RequestSpec[Upload]:
    """Build the spec for reading an upload's state."""
    return RequestSpec(method="GET", path=f"{_UPLOADS}/{upload_id}", model=Upload, unwrap=DATA)


def complete_upload(upload_id: str) -> RequestSpec[Upload]:
    """Build the spec for finishing a multipart upload."""
    return RequestSpec(
        method="POST", path=f"{_UPLOADS}/{upload_id}/complete", model=Upload, unwrap=DATA
    )
