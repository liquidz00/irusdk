"""Models for library items as they appear from the fleet side.

This is the read-only summary shape used when reporting what is assigned to a blueprint or
installed on a device. The full, authorable models live beside their endpoints — see
:mod:`irusdk.models.custom_scripts`.
"""

from enum import StrEnum

from .base import Model


class LibraryItem(Model):
    """
    A library item as summarised on a blueprint or device.

    :ivar id: The item's identifier.
    :ivar name: The item's name.
    :ivar type: The item type, such as ``"Custom App"``. This is the v1 display name, not the
        v2 slug that :class:`LibraryItemDetail` carries.
    :ivar active: Whether the item is active.
    """

    id: str | None = None
    name: str | None = None
    type: str | None = None
    active: bool | None = None


class DeviceFamily(StrEnum):
    """A device family a ``/api/v2`` library item can install on."""

    MAC = "mac"
    IPHONE = "iphone"
    IPAD = "ipad"
    TV = "tv"
    VISION = "vision"
    WINDOWS = "windows"
    ANDROID = "android"


class LibraryItemDetail(Model):
    """
    The fields every ``/api/v2/library-items`` record shares, whatever its ``type``.

    The typed models — :class:`~irusdk.models.windows_custom_scripts.WindowsCustomScript` and
    :class:`~irusdk.models.custom_declarations.CustomDeclarations` — extend this with their own
    ``configuration``.

    :ivar id: The item's identifier. A client may choose it on create; otherwise Iru assigns one.
    :ivar name: The display name.
    :ivar type: The v2 type slug, such as ``"windows_custom_script"``.
    :ivar is_active: Whether the item is active and deployed to devices.
    :ivar install_on_device_families: The :class:`DeviceFamily` values the item targets.
    :ivar created_at: When the item was created.
    :ivar updated_at: When the item was last modified.
    :ivar device_status_counts: Devices per status (``pass``, ``error``, ``pending`` and so on).
        Returned by ``get``; absent from list rows. Iru may add statuses without notice.
    :ivar install_enforcement: How installation is enforced, on list rows only. ``None`` for
        types without that setting, which includes Windows custom scripts and custom
        declarations.
    """

    id: str | None = None
    name: str | None = None
    type: str | None = None
    is_active: bool | None = None
    install_on_device_families: list[str] | None = None
    created_at: str | None = None
    updated_at: str | None = None
    device_status_counts: dict[str, int] | None = None
    install_enforcement: str | None = None
