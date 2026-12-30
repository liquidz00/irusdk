"""Windows custom script (PowerShell) endpoint definitions, over ``/api/v2/library-items``."""

from typing import Any

from .._core.spec import PagedSpec, RequestSpec, drop_none
from ..models.windows_custom_scripts import ExecutionArchitecture, ScriptSource, WindowsCustomScript
from . import library_items

ITEM_TYPE = "windows_custom_script"


def _script(value: str | ScriptSource) -> dict[str, Any]:
    """Render a script argument; a bare string is an inline, unsigned script."""
    source = ScriptSource.text(value) if isinstance(value, str) else value
    return source.to_payload()


def list_windows_custom_scripts(
    *,
    page_size: int = library_items.DEFAULT_PAGE_SIZE,
    blueprint_id: str | None = None,
    is_active: bool | None = None,
    search: str | None = None,
) -> PagedSpec[WindowsCustomScript]:
    """Build the spec for the paginated Windows custom script list."""
    return library_items.list_items(
        ITEM_TYPE,
        WindowsCustomScript,
        page_size=page_size,
        blueprint_id=blueprint_id,
        is_active=is_active,
        search=search,
    )


def get_windows_custom_script(item_id: str) -> RequestSpec[WindowsCustomScript]:
    """Build the spec for retrieving one Windows custom script."""
    return library_items.get_item(item_id, WindowsCustomScript)


def create_windows_custom_script(
    *,
    name: str,
    audit_script: str | ScriptSource,
    remediation_script: str | ScriptSource | None = None,
    execution_architecture: str = ExecutionArchitecture.X64,
    is_active: bool = False,
    item_id: str | None = None,
) -> RequestSpec[WindowsCustomScript]:
    """Build the spec for creating a Windows custom script."""
    payload: dict[str, Any] = {
        "type": ITEM_TYPE,
        "name": name,
        "is_active": is_active,
        "install_on_device_families": ["windows"],
        "configuration": {
            "execution_architecture": str(execution_architecture),
            "audit_script": _script(audit_script),
            "remediation_script": (
                None if remediation_script is None else _script(remediation_script)
            ),
        },
    }
    if item_id is not None:
        payload["id"] = item_id
    return library_items.create_item(payload, WindowsCustomScript)


def update_windows_custom_script(
    item_id: str,
    *,
    name: str | None = None,
    audit_script: str | ScriptSource | None = None,
    remediation_script: str | ScriptSource | None = None,
    clear_remediation_script: bool = False,
    execution_architecture: str | None = None,
    is_active: bool | None = None,
) -> RequestSpec[WindowsCustomScript]:
    """Build the spec for updating a Windows custom script. Only the fields supplied are sent."""
    if clear_remediation_script and remediation_script is not None:
        raise ValueError("Pass remediation_script or clear_remediation_script, not both")

    configuration = drop_none(
        execution_architecture=(
            None if execution_architecture is None else str(execution_architecture)
        ),
        audit_script=None if audit_script is None else _script(audit_script),
        remediation_script=None if remediation_script is None else _script(remediation_script),
    )
    if clear_remediation_script:
        configuration["remediation_script"] = None

    payload = drop_none(type=ITEM_TYPE, name=name, is_active=is_active)
    if configuration:
        payload["configuration"] = configuration
    return library_items.update_item(item_id, payload, WindowsCustomScript)


def duplicate_windows_custom_script(
    item_id: str, *, name: str | None = None, new_item_id: str | None = None
) -> RequestSpec[WindowsCustomScript]:
    """Build the spec for copying a Windows custom script."""
    return library_items.duplicate_item(
        item_id, WindowsCustomScript, name=name, new_item_id=new_item_id
    )
