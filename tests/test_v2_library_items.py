"""The v2 library item services, Windows custom scripts and custom declarations.

Both ride the shared ``/api/v2/library-items`` builders, so the paging and envelope tests here
cover the v2 plumbing once for every typed service built on it.
"""

import json

import httpx
import pytest
import respx

from conftest import BASE_URL, ClientAdapter
from irusdk import APIResponseError
from irusdk._endpoints import custom_declarations, windows_custom_scripts
from irusdk.models import ScriptSource

ITEMS = f"{BASE_URL}/api/v2/library-items"

SIGNED = "Write-Output 'hi'\n# SIG # Begin signature block\n# MIIx...\n# SIG # End signature block"


def _script_item(index: int, **overrides: object) -> dict:
    """A Windows custom script record shaped like the spec's detail schema."""
    record = {
        "id": f"00000000-0000-0000-0000-00000000000{index}",
        "type": "windows_custom_script",
        "name": f"PowerShell {index}",
        "is_active": True,
        "install_on_device_families": ["windows"],
        "created_at": "2026-12-01T12:00:00Z",
        "updated_at": "2026-12-02T12:00:00Z",
        "configuration": {
            "execution_architecture": "x64",
            "audit_script": {"mode": "text", "file_id": f"file-{index}", "arguments": None},
            "remediation_script": None,
        },
    }
    record.update(overrides)
    return record


def _declarations_item(**overrides: object) -> dict:
    record = {
        "id": "11111111-1111-1111-1111-111111111111",
        "type": "custom_settings",
        "name": "Passcode",
        "is_active": False,
        "install_on_device_families": ["mac"],
        "configuration": {
            "declarations": [
                {
                    "Type": "com.apple.configuration.passcode.settings",
                    "Identifier": "passcode",
                    "Payload": {"MinimumLength": 12},
                }
            ],
            "channels": {"passcode": {"mac": "device"}},
        },
        "schema_check": None,
        "device_status_counts": {"pass": 3, "error": 0},
    }
    record.update(overrides)
    return record


def _body(route: respx.Route) -> dict:
    return json.loads(route.calls.last.request.content)


@respx.mock
def test_list_follows_the_link_header(any_client: ClientAdapter) -> None:
    def respond(request: httpx.Request) -> httpx.Response:
        if request.url.params.get("cursor") == "page-2":
            return httpx.Response(
                200, json={"data": [_script_item(3)]}, headers={"X-Total-Count": "3"}
            )
        return httpx.Response(
            200,
            json={"data": [_script_item(1), _script_item(2)]},
            headers={
                "X-Total-Count": "3",
                "Link": f'<{ITEMS}?type=windows_custom_script&cursor=page-2>; rel="next"',
            },
        )

    route = respx.get(ITEMS).mock(side_effect=respond)

    scripts = any_client.collect(any_client.client.windows_custom_scripts.list)

    assert [s.name for s in scripts] == ["PowerShell 1", "PowerShell 2", "PowerShell 3"]
    first, second = (call.request.url.params for call in route.calls)
    assert first["type"] == "windows_custom_script"
    assert first["fields"] == "configuration"
    assert second["cursor"] == "page-2"
    assert second["type"] == "windows_custom_script"


@respx.mock
def test_list_sends_filters_and_caps_the_page_size(any_client: ClientAdapter) -> None:
    route = respx.get(ITEMS).mock(return_value=httpx.Response(200, json={"data": []}))

    any_client.collect(
        any_client.client.custom_declarations.list,
        page_size=500,
        blueprint_id="bp-1",
        is_active=False,
        search="pass",
    )

    params = route.calls.last.request.url.params
    assert params["type"] == "custom_settings"
    assert params["limit"] == "100"
    assert params["blueprint_id"] == "bp-1"
    assert params["is_active"] == "false"
    assert params["search"] == "pass"


@respx.mock
def test_get_unwraps_the_data_envelope(any_client: ClientAdapter) -> None:
    item_id = _script_item(1)["id"]
    respx.get(f"{ITEMS}/{item_id}").mock(
        return_value=httpx.Response(200, json={"data": _script_item(1)})
    )

    script = any_client.call(any_client.client.windows_custom_scripts.get, item_id)

    assert script.configuration.audit_script.file_id == "file-1"
    assert script.configuration.remediation_script is None
    assert script.unknown_fields == {}


@respx.mock
def test_create_sends_an_inline_script(any_client: ClientAdapter) -> None:
    route = respx.post(ITEMS).mock(return_value=httpx.Response(201, json={"data": _script_item(1)}))

    any_client.call(
        any_client.client.windows_custom_scripts.create,
        name="Check BitLocker",
        audit_script="exit 0",
        remediation_script=ScriptSource.text("Enable-BitLocker C:", arguments="-Verbose"),
        item_id="22222222-2222-2222-2222-222222222222",
    )

    assert _body(route) == {
        "id": "22222222-2222-2222-2222-222222222222",
        "type": "windows_custom_script",
        "name": "Check BitLocker",
        "is_active": False,
        "install_on_device_families": ["windows"],
        "configuration": {
            "execution_architecture": "x64",
            "audit_script": {"mode": "text", "arguments": None, "script": "exit 0"},
            "remediation_script": {
                "mode": "text",
                "arguments": "-Verbose",
                "script": "Enable-BitLocker C:",
            },
        },
    }


@respx.mock
def test_create_sends_a_signed_upload(any_client: ClientAdapter) -> None:
    route = respx.post(ITEMS).mock(return_value=httpx.Response(201, json={"data": _script_item(1)}))

    any_client.call(
        any_client.client.windows_custom_scripts.create,
        name="Signed",
        audit_script=ScriptSource.signed_file("upload-1"),
        execution_architecture="x86",
    )

    configuration = _body(route)["configuration"]
    assert configuration["audit_script"] == {
        "mode": "signed_file",
        "arguments": None,
        "file_id": "upload-1",
    }
    assert configuration["execution_architecture"] == "x86"


@respx.mock
def test_update_can_clear_the_remediation_script(any_client: ClientAdapter) -> None:
    item_id = _script_item(1)["id"]
    route = respx.patch(f"{ITEMS}/{item_id}").mock(
        return_value=httpx.Response(200, json={"data": _script_item(1)})
    )

    any_client.call(
        any_client.client.windows_custom_scripts.update,
        item_id,
        is_active=True,
        clear_remediation_script=True,
    )

    assert _body(route) == {
        "type": "windows_custom_script",
        "is_active": True,
        "configuration": {"remediation_script": None},
    }


@respx.mock
def test_duplicate_and_delete(any_client: ClientAdapter) -> None:
    item_id = _script_item(1)["id"]
    duplicate = respx.post(f"{ITEMS}/{item_id}/duplicate").mock(
        return_value=httpx.Response(201, json={"data": _script_item(2)})
    )
    delete = respx.delete(f"{ITEMS}/{item_id}").mock(return_value=httpx.Response(204))

    copy = any_client.call(any_client.client.windows_custom_scripts.duplicate, item_id, name="Copy")
    result = any_client.call(any_client.client.windows_custom_scripts.delete, item_id)

    assert copy.name == "PowerShell 2"
    assert _body(duplicate) == {"name": "Copy"}
    assert delete.called
    assert result is None


@respx.mock
def test_problem_details_reach_the_exception(any_client: ClientAdapter) -> None:
    respx.post(ITEMS).mock(
        return_value=httpx.Response(
            422,
            headers={"Content-Type": "application/problem+json"},
            json={
                "errors": [
                    {
                        "type": "https://api-docs.iru.com/problems/invalid-field",
                        "title": "Invalid field",
                        "status": 422,
                        "detail": "Must be at most 256 characters",
                        "pointer": "/name",
                    }
                ]
            },
        )
    )

    with pytest.raises(APIResponseError) as caught:
        any_client.call(
            any_client.client.custom_declarations.create,
            name="x" * 300,
            declarations=[{"Type": "com.apple.configuration.passcode.settings", "Payload": {}}],
            install_on_device_families=["mac"],
        )

    assert caught.value.detail == "Must be at most 256 characters (at /name)"


@respx.mock
def test_declarations_create_and_read(any_client: ClientAdapter) -> None:
    route = respx.post(ITEMS).mock(
        return_value=httpx.Response(201, json={"data": _declarations_item()})
    )
    declaration = {
        "Type": "com.apple.configuration.passcode.settings",
        "Payload": {"MinimumLength": 12},
    }

    item = any_client.call(
        any_client.client.custom_declarations.create,
        name="Passcode",
        declarations=[declaration],
        install_on_device_families=["mac", "ipad"],
    )

    assert _body(route) == {
        "type": "custom_settings",
        "name": "Passcode",
        "is_active": False,
        "install_on_device_families": ["mac", "ipad"],
        "configuration": {"declarations": [declaration]},
    }
    assert item.configuration.channels == {"passcode": {"mac": "device"}}
    assert item.device_status_counts["pass"] == 3


def test_script_source_refuses_what_iru_would() -> None:
    with pytest.raises(ValueError, match="signature block"):
        ScriptSource.text(SIGNED)
    with pytest.raises(ValueError, match="512,000"):
        ScriptSource.text("#" * 512_001)
    with pytest.raises(ValueError, match="empty"):
        ScriptSource.text("")


def test_update_refuses_a_remediation_script_and_a_clear() -> None:
    with pytest.raises(ValueError, match="not both"):
        windows_custom_scripts.update_windows_custom_script(
            "id", remediation_script="exit 0", clear_remediation_script=True
        )


@pytest.mark.parametrize(
    ("kwargs", "message"),
    [
        ({"declarations": []}, "At least one declaration"),
        ({"declarations": [{"Type": "x", "Payload": {}}] * 101}, "at most 100"),
        ({"declarations": [{"Type": "x"}]}, "missing Payload"),
        ({"declarations": {"Type": "x", "Payload": {}}}, "not a single one"),
        ({"install_on_device_families": ["windows"]}, "got windows"),
        ({"install_on_device_families": "mac"}, "takes a list"),
    ],
)
def test_declarations_refuse_what_iru_would(kwargs: dict, message: str) -> None:
    arguments = {
        "name": "Passcode",
        "declarations": [{"Type": "x", "Payload": {}}],
        "install_on_device_families": ["mac"],
        **kwargs,
    }
    with pytest.raises(ValueError, match=message):
        custom_declarations.create_custom_declarations(**arguments)
