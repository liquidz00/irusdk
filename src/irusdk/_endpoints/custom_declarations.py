"""Custom declaration endpoint definitions, over ``/api/v2/library-items``."""

from typing import Any, Mapping, Sequence

from .._core.spec import PagedSpec, RequestSpec, drop_none
from ..models.custom_declarations import MAX_DECLARATIONS, CustomDeclarations
from . import library_items

# Iru's slug for what its UI calls Custom Declarations.
ITEM_TYPE = "custom_settings"

_APPLE_FAMILIES = frozenset({"mac", "iphone", "ipad", "tv", "vision"})


def _declarations(declarations: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """
    Check the declarations against the limits Iru enforces, and copy them for sending.

    :raises ValueError: When there are none, more than 100, or one lacks ``Type`` or
        ``Payload``.
    :rtype: list[dict[str, Any]]
    """
    if isinstance(declarations, Mapping):
        raise ValueError("declarations takes a list of declarations, not a single one")
    if not declarations:
        raise ValueError("At least one declaration is required")
    if len(declarations) > MAX_DECLARATIONS:
        raise ValueError(f"An item holds at most {MAX_DECLARATIONS} declarations")
    for index, declaration in enumerate(declarations):
        if missing := {"Type", "Payload"} - set(declaration):
            raise ValueError(f"Declaration {index} is missing {', '.join(sorted(missing))}")
    return [dict(declaration) for declaration in declarations]


def _families(families: Sequence[str]) -> list[str]:
    """
    Check the device families against those Iru accepts for declarations.

    :raises ValueError: When the list is empty, a bare string, or names a non-Apple family.
    :rtype: list[str]
    """
    if isinstance(families, str):
        raise ValueError("install_on_device_families takes a list, such as ['mac']")
    values = [str(family) for family in families]
    if not values:
        raise ValueError("At least one device family is required")
    if unsupported := set(values) - _APPLE_FAMILIES:
        raise ValueError(
            f"Custom declarations install on {', '.join(sorted(_APPLE_FAMILIES))} only; "
            f"got {', '.join(sorted(unsupported))}"
        )
    return values


def list_custom_declarations(
    *,
    page_size: int = library_items.DEFAULT_PAGE_SIZE,
    blueprint_id: str | None = None,
    is_active: bool | None = None,
    search: str | None = None,
) -> PagedSpec[CustomDeclarations]:
    """Build the spec for the paginated custom declarations list."""
    return library_items.list_items(
        ITEM_TYPE,
        CustomDeclarations,
        page_size=page_size,
        blueprint_id=blueprint_id,
        is_active=is_active,
        search=search,
    )


def get_custom_declarations(item_id: str) -> RequestSpec[CustomDeclarations]:
    """Build the spec for retrieving one custom declarations item."""
    return library_items.get_item(item_id, CustomDeclarations)


def create_custom_declarations(
    *,
    name: str,
    declarations: Sequence[Mapping[str, Any]],
    install_on_device_families: Sequence[str],
    is_active: bool = False,
    item_id: str | None = None,
) -> RequestSpec[CustomDeclarations]:
    """Build the spec for creating a custom declarations item."""
    payload: dict[str, Any] = {
        "type": ITEM_TYPE,
        "name": name,
        "is_active": is_active,
        "install_on_device_families": _families(install_on_device_families),
        "configuration": {"declarations": _declarations(declarations)},
    }
    if item_id is not None:
        payload["id"] = item_id
    return library_items.create_item(payload, CustomDeclarations)


def update_custom_declarations(
    item_id: str,
    *,
    name: str | None = None,
    declarations: Sequence[Mapping[str, Any]] | None = None,
    install_on_device_families: Sequence[str] | None = None,
    is_active: bool | None = None,
) -> RequestSpec[CustomDeclarations]:
    """Build the spec for updating a custom declarations item. Only the fields supplied are sent."""
    payload = drop_none(type=ITEM_TYPE, name=name, is_active=is_active)
    if install_on_device_families is not None:
        payload["install_on_device_families"] = _families(install_on_device_families)
    if declarations is not None:
        payload["configuration"] = {"declarations": _declarations(declarations)}
    return library_items.update_item(item_id, payload, CustomDeclarations)


def duplicate_custom_declarations(
    item_id: str, *, name: str | None = None, new_item_id: str | None = None
) -> RequestSpec[CustomDeclarations]:
    """Build the spec for copying a custom declarations item."""
    return library_items.duplicate_item(
        item_id, CustomDeclarations, name=name, new_item_id=new_item_id
    )
