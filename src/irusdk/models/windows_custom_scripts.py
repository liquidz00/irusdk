"""Models for Windows custom scripts (PowerShell), a ``/api/v2`` library item type.

:class:`ScriptSource` is the one input type in this package: it describes a script to send, and
checks the limits Iru would otherwise answer with a 422.
"""

from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from .base import Model
from .library import LibraryItemDetail

MAX_SCRIPT_BYTES = 512_000

# PowerShell appends this marker when it signs a script.
_SIGNATURE_MARKER = "# SIG # Begin signature block"


class ExecutionArchitecture(StrEnum):
    """Which PowerShell runs the scripts."""

    X64 = "x64"
    X86 = "x86"


class ScriptMode(StrEnum):
    """How a script was supplied."""

    TEXT = "text"
    SIGNED_FILE = "signed_file"


@dataclass(frozen=True)
class ScriptSource:
    """
    A PowerShell script to send on create or update.

    Build one with :meth:`text`, :meth:`unsigned_file` or :meth:`signed_file`. Where a service
    method takes a script, a plain ``str`` is shorthand for :meth:`text`.

    :ivar mode: ``text`` for an unsigned script, ``signed_file`` for a signed upload.
    :ivar script: The script text, for ``text`` mode only.
    :ivar file_id: The id of an upload of file type ``windows_custom_script``.
    :ivar arguments: Command-line arguments passed to the script.
    """

    mode: ScriptMode
    script: str | None = None
    file_id: str | None = None
    arguments: str | None = None

    @classmethod
    def text(cls, script: str, *, arguments: str | None = None) -> "ScriptSource":
        """
        An unsigned script sent inline.

        :param script: The script, as UTF-8 text. Iru stores it as sent and never returns it.
        :type script: str
        :param arguments: Command-line arguments passed to the script.
        :type arguments: str | None
        :raises ValueError: When the script is empty, over 512,000 bytes, or signed. A signed
            script must go through :meth:`signed_file`.
        :rtype: ScriptSource
        """
        if not script:
            raise ValueError("A script must not be empty")
        if len(script.encode()) > MAX_SCRIPT_BYTES:
            raise ValueError(f"A script must be at most {MAX_SCRIPT_BYTES:,} bytes")
        if _SIGNATURE_MARKER in script:
            raise ValueError(
                "This script carries a PowerShell signature block; upload it and use "
                "ScriptSource.signed_file instead"
            )
        return cls(mode=ScriptMode.TEXT, script=script, arguments=arguments)

    @classmethod
    def unsigned_file(cls, file_id: str, *, arguments: str | None = None) -> "ScriptSource":
        """
        An unsigned ``.ps1`` already sent through ``client.uploads``.

        :param file_id: The upload's id.
        :type file_id: str
        :param arguments: Command-line arguments passed to the script.
        :type arguments: str | None
        :rtype: ScriptSource
        """
        return cls(mode=ScriptMode.TEXT, file_id=file_id, arguments=arguments)

    @classmethod
    def signed_file(cls, file_id: str, *, arguments: str | None = None) -> "ScriptSource":
        """
        A signed ``.ps1`` already sent through ``client.uploads``.

        :param file_id: The upload's id. The file must contain a PowerShell signature block.
        :type file_id: str
        :param arguments: Command-line arguments passed to the script.
        :type arguments: str | None
        :rtype: ScriptSource
        """
        return cls(mode=ScriptMode.SIGNED_FILE, file_id=file_id, arguments=arguments)

    def to_payload(self) -> dict[str, Any]:
        """
        Render the script as the API expects it.

        :rtype: dict[str, Any]
        """
        payload: dict[str, Any] = {"mode": str(self.mode), "arguments": self.arguments}
        if self.script is not None:
            payload["script"] = self.script
        if self.file_id is not None:
            payload["file_id"] = self.file_id
        return payload


class StoredScript(Model):
    """
    A script as Iru returns it. The text itself is never returned.

    To read a script back, pass ``file_id`` to ``client.uploads.get`` and fetch its
    ``download_url``.

    :ivar mode: ``text`` or ``signed_file``. Typed as a string so a new mode is carried through;
        compare against :class:`ScriptMode`.
    :ivar file_id: The upload holding the stored ``.ps1``, inline scripts included.
    :ivar arguments: Command-line arguments passed to the script.
    """

    mode: str | None = None
    file_id: str | None = None
    arguments: str | None = None


class WindowsCustomScriptConfiguration(Model):
    """
    The scripts a Windows custom script runs, and which PowerShell runs them.

    :ivar execution_architecture: ``x64`` or ``x86``; compare against
        :class:`ExecutionArchitecture`.
    :ivar audit_script: Checks the device. Exit code 0 passes; anything else runs the
        remediation script, when there is one.
    :ivar remediation_script: Runs when the audit fails. ``None`` when there is none.
    """

    execution_architecture: str | None = None
    audit_script: StoredScript | None = None
    remediation_script: StoredScript | None = None


class WindowsCustomScript(LibraryItemDetail):
    """
    A Windows custom script, as returned by ``/api/v2/library-items``.

    :ivar configuration: The scripts and the architecture they run under.
    """

    configuration: WindowsCustomScriptConfiguration | None = None
