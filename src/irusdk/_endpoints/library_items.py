"""Shared ``/api/v2/library-items`` endpoint builders.

v2 folds every library item type into one resource, told apart by ``type``, and wraps each body
in ``{"data": ...}``. The typed endpoint modules are thin layers over these. Iru has said the
``/v2`` prefix may change when v2 leaves preview, so it is spelled once, here.
"""

from typing import Any, TypeVar

from .._core.pagination import LinkPagination
from .._core.spec import PagedSpec, RequestSpec, drop_none

T = TypeVar("T")

API_V2 = "/api/v2"
LIBRARY_ITEMS = f"{API_V2}/library-items"

DEFAULT_PAGE_SIZE = 100

# Iru caps a page at 100 once `fields` asks for configuration, whatever `limit` says.
MAX_CONFIGURATION_PAGE_SIZE = 100

DATA = "data"
ENVELOPE = LinkPagination(results_key=DATA)


def list_items(
    item_type: str,
    model: type[T],
    *,
    page_size: int = DEFAULT_PAGE_SIZE,
    blueprint_id: str | None = None,
    is_active: bool | None = None,
    search: str | None = None,
) -> PagedSpec[T]:
    """Build the spec for listing one type of library item, configuration included."""
    params = drop_none(
        type=item_type,
        fields="configuration",
        blueprint_id=blueprint_id,
        is_active=None if is_active is None else str(is_active).lower(),
        search=search,
    )
    return PagedSpec(
        base=RequestSpec(method="GET", path=LIBRARY_ITEMS, params=params, model=model),
        strategy=ENVELOPE,
        page_size=min(page_size, MAX_CONFIGURATION_PAGE_SIZE),
    )


def get_item(item_id: str, model: type[T]) -> RequestSpec[T]:
    """Build the spec for retrieving one library item."""
    return RequestSpec(method="GET", path=f"{LIBRARY_ITEMS}/{item_id}", model=model, unwrap=DATA)


def create_item(payload: dict[str, Any], model: type[T]) -> RequestSpec[T]:
    """Build the spec for creating a library item; ``payload`` carries its ``type``."""
    return RequestSpec(method="POST", path=LIBRARY_ITEMS, json=payload, model=model, unwrap=DATA)


def update_item(item_id: str, payload: dict[str, Any], model: type[T]) -> RequestSpec[T]:
    """Build the spec for patching a library item. Only the fields in ``payload`` change."""
    return RequestSpec(
        method="PATCH",
        path=f"{LIBRARY_ITEMS}/{item_id}",
        json=payload,
        model=model,
        unwrap=DATA,
    )


def delete_item(item_id: str) -> RequestSpec[None]:
    """Build the spec for deleting a library item."""
    return RequestSpec(method="DELETE", path=f"{LIBRARY_ITEMS}/{item_id}")


def duplicate_item(
    item_id: str,
    model: type[T],
    *,
    name: str | None = None,
    new_item_id: str | None = None,
) -> RequestSpec[T]:
    """Build the spec for copying a library item. The copy is assigned to no blueprint."""
    return RequestSpec(
        method="POST",
        path=f"{LIBRARY_ITEMS}/{item_id}/duplicate",
        json=drop_none(id=new_item_id, name=name),
        model=model,
        unwrap=DATA,
    )
