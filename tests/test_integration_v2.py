"""Live checks of the v2 services against a real Iru tenant.

Skipped unless ``IRU_SUBDOMAIN`` and ``IRU_API_TOKEN`` are set; run with ``make test-integration``.
Everything created here is inactive, assigned to no blueprint, and named with a ``irusdk-test-``
prefix. Nothing is deleted: the run ends by listing what it made, for removal in the console.
"""

import os
import uuid
from pathlib import Path

import httpx
import pytest

from irusdk import APIResponseError, IruClient
from irusdk.models import ScriptSource

PREFIX = "irusdk-test-"
AUDIT = "if (Test-Path 'C:\\Windows') { exit 0 }\nexit 1"
PASSCODE = {
    "Type": "com.apple.configuration.passcode.settings",
    "Identifier": "irusdk-test-passcode",
    "Payload": {"MinimumLength": 12},
}

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not (os.environ.get("IRU_SUBDOMAIN") and os.environ.get("IRU_API_TOKEN")),
        reason="IRU_SUBDOMAIN and IRU_API_TOKEN are not set",
    ),
]


@pytest.fixture(scope="module")
def client() -> IruClient:
    with IruClient(
        os.environ["IRU_SUBDOMAIN"],
        os.environ["IRU_API_TOKEN"],
        region=os.environ.get("IRU_REGION", "us"),
    ) as live:
        yield live


@pytest.fixture(scope="module")
def leftovers(pytestconfig: pytest.Config) -> list[str]:
    """Every item the module made, reported at the end since the test token cannot delete."""
    ids: list[str] = []
    yield ids
    reporter = pytestconfig.pluginmanager.get_plugin("terminalreporter")
    if ids and reporter:
        reporter.write_line(f"\nCreated {len(ids)} library items to delete in the console:")
        for item_id in ids:
            reporter.write_line(f"  {item_id}")


@pytest.fixture
def created(leftovers: list[str]) -> list[str]:
    return leftovers


def _name(label: str) -> str:
    return f"{PREFIX}{label}-{uuid.uuid4().hex[:8]}"


def test_windows_script_round_trip(client: IruClient, created: list[str]) -> None:
    item_id = str(uuid.uuid4())
    created.append(item_id)
    name = _name("ps")

    script = client.windows_custom_scripts.create(
        name=name,
        audit_script=AUDIT,
        remediation_script=ScriptSource.text("Write-Output 'fixed'", arguments="-Verbose"),
        item_id=item_id,
    )
    assert script.id == item_id
    assert script.is_active is False
    assert script.configuration.audit_script.file_id

    fetched = client.windows_custom_scripts.get(item_id)
    assert fetched.name == name
    assert fetched.device_status_counts is not None
    assert fetched.configuration.remediation_script.arguments == "-Verbose"

    stored = client.uploads.get(fetched.configuration.audit_script.file_id)
    assert stored.download_url, "the stored script should be downloadable"
    assert httpx.get(stored.download_url).text == AUDIT

    updated = client.windows_custom_scripts.update(item_id, clear_remediation_script=True)
    assert updated.configuration.remediation_script is None


def test_list_walks_cursor_pages(client: IruClient, created: list[str]) -> None:
    base = client.windows_custom_scripts.create(name=_name("page"), audit_script="exit 0")
    created.append(base.id)
    copy = client.windows_custom_scripts.duplicate(base.id)
    created.append(copy.id)

    found = list(client.windows_custom_scripts.list(page_size=1, search=base.name))

    assert {item.id for item in found} >= {base.id, copy.id}
    assert all(item.type == "windows_custom_script" for item in found)


def test_unsigned_script_via_upload(client: IruClient, created: list[str], tmp_path: Path) -> None:
    file = tmp_path / "audit.ps1"
    file.write_text("exit 0")

    upload = client.uploads.upload_file(file, file_type="windows_custom_script")
    assert upload.state == "uploaded"

    script = client.windows_custom_scripts.create(
        name=_name("upload"), audit_script=ScriptSource.unsigned_file(upload.id or "")
    )
    created.append(script.id)
    assert script.configuration.audit_script.mode == "text"


def test_custom_declarations_round_trip(client: IruClient, created: list[str]) -> None:
    item = client.custom_declarations.create(
        name=_name("ddm"), declarations=[PASSCODE], install_on_device_families=["mac"]
    )
    created.append(item.id)
    assert item.configuration.declarations[0]["Identifier"] == PASSCODE["Identifier"]

    fetched = client.custom_declarations.get(item.id)
    assert PASSCODE["Identifier"] in (fetched.configuration.channels or {})

    longer = {**PASSCODE, "Payload": {"MinimumLength": 14}}
    updated = client.custom_declarations.update(item.id, declarations=[longer])
    assert updated.configuration.declarations[0]["Payload"]["MinimumLength"] == 14


def test_validation_errors_name_the_field(client: IruClient) -> None:
    with pytest.raises(APIResponseError) as caught:
        client.custom_declarations.create(
            name="x" * 300, declarations=[PASSCODE], install_on_device_families=["mac"]
        )

    assert caught.value.status_code == 422
    assert "/name" in (caught.value.detail or "")
