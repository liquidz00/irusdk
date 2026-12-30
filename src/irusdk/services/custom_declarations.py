"""Custom declaration operations, over ``/api/v2/library-items``."""

from typing import Any, AsyncIterator, Iterator, Mapping, Sequence

from .._endpoints import custom_declarations as endpoints
from .._endpoints import library_items
from .._transport.async_transport import AsyncTransport
from .._transport.sync_transport import SyncTransport
from ..models.custom_declarations import CustomDeclarations
from . import copy_doc


class CustomDeclarationsAPI:
    """
    Custom declaration operations on a blocking client.

    Each item delivers up to 100 Apple Declarative Device Management declarations, written as
    Apple defines them: ``{"Type": ..., "Identifier": ..., "Payload": {...}}``. Iru's type slug
    for these is ``custom_settings``. They live on Iru's v2 API, which is in preview.

    :param transport: The client's transport.
    :type transport: SyncTransport
    """

    def __init__(self, transport: SyncTransport) -> None:
        self._transport = transport

    def list(
        self,
        *,
        page_size: int = library_items.DEFAULT_PAGE_SIZE,
        blueprint_id: str | None = None,
        is_active: bool | None = None,
        search: str | None = None,
    ) -> Iterator[CustomDeclarations]:
        """
        Iterate every custom declarations item, paginating transparently.

        Records include their ``configuration``, but not ``device_status_counts`` or
        ``schema_check``; :meth:`get` returns both.

        :param page_size: Records per request. Iru caps this at 100.
        :type page_size: int
        :param blueprint_id: Only items assigned to this blueprint.
        :type blueprint_id: str | None
        :param is_active: Only active, or only inactive, items.
        :type is_active: bool | None
        :param search: Case-insensitive match on the name, 2 to 200 characters.
        :type search: str | None
        :rtype: Iterator[CustomDeclarations]
        """
        return self._transport.iterate(
            endpoints.list_custom_declarations(
                page_size=page_size, blueprint_id=blueprint_id, is_active=is_active, search=search
            )
        )

    def get(self, item_id: str) -> CustomDeclarations:
        """
        Retrieve one custom declarations item, with Iru's check against Apple's schemas.

        :param item_id: The library item's identifier.
        :type item_id: str
        :rtype: CustomDeclarations
        """
        return self._transport.send(endpoints.get_custom_declarations(item_id))

    def create(
        self,
        *,
        name: str,
        declarations: Sequence[Mapping[str, Any]],
        install_on_device_families: Sequence[str],
        is_active: bool = False,
        item_id: str | None = None,
    ) -> CustomDeclarations:
        """
        Create a custom declarations item.

        :param name: The display name, at most 256 characters.
        :type name: str
        :param declarations: Apple declarations, each with at least ``Type`` and ``Payload``.
            At most 100, and 128 KB in all. Iru assigns an ``Identifier`` where one is missing
            and ignores any ``ServerToken``.
        :type declarations: Sequence[Mapping[str, Any]]
        :param install_on_device_families: Any of ``mac``, ``iphone``, ``ipad``, ``tv`` and
            ``vision``. Each family gets its own copy of every declaration.
        :type install_on_device_families: Sequence[str]
        :param is_active: Whether the item is active. Defaults off, unlike the API, so nothing
            deploys until it is switched on deliberately.
        :type is_active: bool
        :param item_id: A UUID to create the item under, which makes a retried create safe:
            the repeat answers 409 rather than making a second item. Iru assigns one when
            omitted.
        :type item_id: str | None
        :raises ValueError: When the declarations or device families break a limit Iru
            enforces.
        :rtype: CustomDeclarations
        """
        return self._transport.send(
            endpoints.create_custom_declarations(
                name=name,
                declarations=declarations,
                install_on_device_families=install_on_device_families,
                is_active=is_active,
                item_id=item_id,
            )
        )

    def update(
        self,
        item_id: str,
        *,
        name: str | None = None,
        declarations: Sequence[Mapping[str, Any]] | None = None,
        install_on_device_families: Sequence[str] | None = None,
        is_active: bool | None = None,
    ) -> CustomDeclarations:
        """
        Update a custom declarations item. Only the fields supplied are sent.

        ``declarations`` replaces the whole stored list; there is no per-declaration patch. To
        change one, :meth:`get` the item, edit its list, and send all of it back.

        :param item_id: The library item's identifier.
        :type item_id: str
        :param name: A new display name.
        :type name: str | None
        :param declarations: The complete replacement list.
        :type declarations: Sequence[Mapping[str, Any]] | None
        :param install_on_device_families: The complete replacement list of families.
        :type install_on_device_families: Sequence[str] | None
        :param is_active: Whether the item is active.
        :type is_active: bool | None
        :raises ValueError: When the declarations or device families break a limit Iru
            enforces.
        :rtype: CustomDeclarations
        """
        return self._transport.send(
            endpoints.update_custom_declarations(
                item_id,
                name=name,
                declarations=declarations,
                install_on_device_families=install_on_device_families,
                is_active=is_active,
            )
        )

    def duplicate(
        self, item_id: str, *, name: str | None = None, new_item_id: str | None = None
    ) -> CustomDeclarations:
        """
        Copy a custom declarations item. The copy is assigned to no blueprint.

        :param item_id: The library item to copy.
        :type item_id: str
        :param name: The copy's name. Iru appends " (Copy)" to the source's when omitted.
        :type name: str | None
        :param new_item_id: A UUID for the copy. Iru assigns one when omitted.
        :type new_item_id: str | None
        :rtype: CustomDeclarations
        """
        return self._transport.send(
            endpoints.duplicate_custom_declarations(item_id, name=name, new_item_id=new_item_id)
        )

    def delete(self, item_id: str) -> None:
        """
        Delete a custom declarations item.

        :param item_id: The library item's identifier.
        :type item_id: str
        """
        self._transport.send(library_items.delete_item(item_id))


class AsyncCustomDeclarationsAPI:
    """
    Custom declaration operations on an asyncio client.

    :param transport: The client's transport.
    :type transport: AsyncTransport
    """

    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    @copy_doc(CustomDeclarationsAPI.list)
    def list(
        self,
        *,
        page_size: int = library_items.DEFAULT_PAGE_SIZE,
        blueprint_id: str | None = None,
        is_active: bool | None = None,
        search: str | None = None,
    ) -> AsyncIterator[CustomDeclarations]:
        return self._transport.iterate(
            endpoints.list_custom_declarations(
                page_size=page_size, blueprint_id=blueprint_id, is_active=is_active, search=search
            )
        )

    @copy_doc(CustomDeclarationsAPI.get)
    async def get(self, item_id: str) -> CustomDeclarations:
        return await self._transport.send(endpoints.get_custom_declarations(item_id))

    @copy_doc(CustomDeclarationsAPI.create)
    async def create(
        self,
        *,
        name: str,
        declarations: Sequence[Mapping[str, Any]],
        install_on_device_families: Sequence[str],
        is_active: bool = False,
        item_id: str | None = None,
    ) -> CustomDeclarations:
        return await self._transport.send(
            endpoints.create_custom_declarations(
                name=name,
                declarations=declarations,
                install_on_device_families=install_on_device_families,
                is_active=is_active,
                item_id=item_id,
            )
        )

    @copy_doc(CustomDeclarationsAPI.update)
    async def update(
        self,
        item_id: str,
        *,
        name: str | None = None,
        declarations: Sequence[Mapping[str, Any]] | None = None,
        install_on_device_families: Sequence[str] | None = None,
        is_active: bool | None = None,
    ) -> CustomDeclarations:
        return await self._transport.send(
            endpoints.update_custom_declarations(
                item_id,
                name=name,
                declarations=declarations,
                install_on_device_families=install_on_device_families,
                is_active=is_active,
            )
        )

    @copy_doc(CustomDeclarationsAPI.duplicate)
    async def duplicate(
        self, item_id: str, *, name: str | None = None, new_item_id: str | None = None
    ) -> CustomDeclarations:
        return await self._transport.send(
            endpoints.duplicate_custom_declarations(item_id, name=name, new_item_id=new_item_id)
        )

    @copy_doc(CustomDeclarationsAPI.delete)
    async def delete(self, item_id: str) -> None:
        await self._transport.send(library_items.delete_item(item_id))
