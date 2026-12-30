"""Windows custom script (PowerShell) operations, over ``/api/v2/library-items``."""

from typing import AsyncIterator, Iterator

from .._endpoints import library_items
from .._endpoints import windows_custom_scripts as endpoints
from .._transport.async_transport import AsyncTransport
from .._transport.sync_transport import SyncTransport
from ..models.windows_custom_scripts import ExecutionArchitecture, ScriptSource, WindowsCustomScript
from . import copy_doc


class WindowsCustomScriptsAPI:
    """
    Windows custom script operations on a blocking client.

    Each item runs a PowerShell audit script on Windows devices, and a remediation script when
    the audit exits non-zero. These live on Iru's v2 API, which is in preview.

    Iru stores scripts write-only: reads return each script's ``file_id``, never its text. Read a
    script back through ``client.uploads.get(file_id).download_url``.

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
    ) -> Iterator[WindowsCustomScript]:
        """
        Iterate every Windows custom script, paginating transparently.

        Records include their ``configuration`` but not ``device_status_counts``; :meth:`get`
        returns both.

        :param page_size: Records per request. Iru caps this at 100.
        :type page_size: int
        :param blueprint_id: Only scripts assigned to this blueprint.
        :type blueprint_id: str | None
        :param is_active: Only active, or only inactive, scripts.
        :type is_active: bool | None
        :param search: Case-insensitive match on the name, 2 to 200 characters.
        :type search: str | None
        :rtype: Iterator[WindowsCustomScript]
        """
        return self._transport.iterate(
            endpoints.list_windows_custom_scripts(
                page_size=page_size, blueprint_id=blueprint_id, is_active=is_active, search=search
            )
        )

    def get(self, item_id: str) -> WindowsCustomScript:
        """
        Retrieve one Windows custom script.

        :param item_id: The library item's identifier.
        :type item_id: str
        :rtype: WindowsCustomScript
        """
        return self._transport.send(endpoints.get_windows_custom_script(item_id))

    def create(
        self,
        *,
        name: str,
        audit_script: str | ScriptSource,
        remediation_script: str | ScriptSource | None = None,
        execution_architecture: str = ExecutionArchitecture.X64,
        is_active: bool = False,
        item_id: str | None = None,
    ) -> WindowsCustomScript:
        """
        Create a Windows custom script.

        A ``str`` script is sent inline and unsigned. For a signed script, upload the ``.ps1``
        with ``client.uploads.upload_file(path, file_type="windows_custom_script")`` and pass
        ``ScriptSource.signed_file(upload.id)``.

        :param name: The display name, at most 256 characters.
        :type name: str
        :param audit_script: Checks the device; exit code 0 passes.
        :type audit_script: str | ScriptSource
        :param remediation_script: Runs when the audit fails.
        :type remediation_script: str | ScriptSource | None
        :param execution_architecture: One of
            :class:`~irusdk.models.windows_custom_scripts.ExecutionArchitecture`.
        :type execution_architecture: str
        :param is_active: Whether the item is active. Defaults off, unlike the API, so nothing
            deploys until it is switched on deliberately.
        :type is_active: bool
        :param item_id: A UUID to create the item under, which makes a retried create safe:
            the repeat answers 409 rather than making a second item. Iru assigns one when
            omitted.
        :type item_id: str | None
        :raises ValueError: When an inline script is empty, too large, or signed.
        :rtype: WindowsCustomScript
        """
        return self._transport.send(
            endpoints.create_windows_custom_script(
                name=name,
                audit_script=audit_script,
                remediation_script=remediation_script,
                execution_architecture=execution_architecture,
                is_active=is_active,
                item_id=item_id,
            )
        )

    def update(
        self,
        item_id: str,
        *,
        name: str | None = None,
        audit_script: str | ScriptSource | None = None,
        remediation_script: str | ScriptSource | None = None,
        clear_remediation_script: bool = False,
        execution_architecture: str | None = None,
        is_active: bool | None = None,
    ) -> WindowsCustomScript:
        """
        Update a Windows custom script. Only the fields supplied are sent.

        A script supplied here replaces the stored one outright, arguments included.

        :param item_id: The library item's identifier.
        :type item_id: str
        :param name: A new display name.
        :type name: str | None
        :param audit_script: A replacement audit script.
        :type audit_script: str | ScriptSource | None
        :param remediation_script: A replacement remediation script.
        :type remediation_script: str | ScriptSource | None
        :param clear_remediation_script: Remove the remediation script. ``None`` above means
            "leave it alone", so removal needs saying explicitly.
        :type clear_remediation_script: bool
        :param execution_architecture: One of
            :class:`~irusdk.models.windows_custom_scripts.ExecutionArchitecture`.
        :type execution_architecture: str | None
        :param is_active: Whether the item is active.
        :type is_active: bool | None
        :raises ValueError: When both ``remediation_script`` and ``clear_remediation_script``
            are given, or an inline script is unusable.
        :rtype: WindowsCustomScript
        """
        return self._transport.send(
            endpoints.update_windows_custom_script(
                item_id,
                name=name,
                audit_script=audit_script,
                remediation_script=remediation_script,
                clear_remediation_script=clear_remediation_script,
                execution_architecture=execution_architecture,
                is_active=is_active,
            )
        )

    def duplicate(
        self, item_id: str, *, name: str | None = None, new_item_id: str | None = None
    ) -> WindowsCustomScript:
        """
        Copy a Windows custom script. The copy is assigned to no blueprint.

        :param item_id: The library item to copy.
        :type item_id: str
        :param name: The copy's name. Iru appends " (Copy)" to the source's when omitted.
        :type name: str | None
        :param new_item_id: A UUID for the copy. Iru assigns one when omitted.
        :type new_item_id: str | None
        :rtype: WindowsCustomScript
        """
        return self._transport.send(
            endpoints.duplicate_windows_custom_script(item_id, name=name, new_item_id=new_item_id)
        )

    def delete(self, item_id: str) -> None:
        """
        Delete a Windows custom script.

        :param item_id: The library item's identifier.
        :type item_id: str
        """
        self._transport.send(library_items.delete_item(item_id))


class AsyncWindowsCustomScriptsAPI:
    """
    Windows custom script operations on an asyncio client.

    :param transport: The client's transport.
    :type transport: AsyncTransport
    """

    def __init__(self, transport: AsyncTransport) -> None:
        self._transport = transport

    @copy_doc(WindowsCustomScriptsAPI.list)
    def list(
        self,
        *,
        page_size: int = library_items.DEFAULT_PAGE_SIZE,
        blueprint_id: str | None = None,
        is_active: bool | None = None,
        search: str | None = None,
    ) -> AsyncIterator[WindowsCustomScript]:
        return self._transport.iterate(
            endpoints.list_windows_custom_scripts(
                page_size=page_size, blueprint_id=blueprint_id, is_active=is_active, search=search
            )
        )

    @copy_doc(WindowsCustomScriptsAPI.get)
    async def get(self, item_id: str) -> WindowsCustomScript:
        return await self._transport.send(endpoints.get_windows_custom_script(item_id))

    @copy_doc(WindowsCustomScriptsAPI.create)
    async def create(
        self,
        *,
        name: str,
        audit_script: str | ScriptSource,
        remediation_script: str | ScriptSource | None = None,
        execution_architecture: str = ExecutionArchitecture.X64,
        is_active: bool = False,
        item_id: str | None = None,
    ) -> WindowsCustomScript:
        return await self._transport.send(
            endpoints.create_windows_custom_script(
                name=name,
                audit_script=audit_script,
                remediation_script=remediation_script,
                execution_architecture=execution_architecture,
                is_active=is_active,
                item_id=item_id,
            )
        )

    @copy_doc(WindowsCustomScriptsAPI.update)
    async def update(
        self,
        item_id: str,
        *,
        name: str | None = None,
        audit_script: str | ScriptSource | None = None,
        remediation_script: str | ScriptSource | None = None,
        clear_remediation_script: bool = False,
        execution_architecture: str | None = None,
        is_active: bool | None = None,
    ) -> WindowsCustomScript:
        return await self._transport.send(
            endpoints.update_windows_custom_script(
                item_id,
                name=name,
                audit_script=audit_script,
                remediation_script=remediation_script,
                clear_remediation_script=clear_remediation_script,
                execution_architecture=execution_architecture,
                is_active=is_active,
            )
        )

    @copy_doc(WindowsCustomScriptsAPI.duplicate)
    async def duplicate(
        self, item_id: str, *, name: str | None = None, new_item_id: str | None = None
    ) -> WindowsCustomScript:
        return await self._transport.send(
            endpoints.duplicate_windows_custom_script(item_id, name=name, new_item_id=new_item_id)
        )

    @copy_doc(WindowsCustomScriptsAPI.delete)
    async def delete(self, item_id: str) -> None:
        await self._transport.send(library_items.delete_item(item_id))
