"""Models for custom declarations, a ``/api/v2`` library item type.

Iru's type slug for these is ``custom_settings``. Each item carries Apple Declarative Device
Management declarations verbatim, so their keys are Apple's PascalCase (``Type``, ``Identifier``,
``Payload``) rather than API field names.
"""

from enum import StrEnum
from typing import Any

from .base import Model
from .library import LibraryItemDetail

MAX_DECLARATIONS = 100


class DeclarationChannel(StrEnum):
    """The DDM channel a declaration is sent on. Only Mac and Shared iPad have a user channel."""

    DEVICE = "device"
    USER = "user"


class CustomDeclarationsConfiguration(Model):
    """
    The declarations a custom declarations item delivers.

    :ivar declarations: Apple declarations as stored, each a dict with ``Type``, ``Identifier``
        and ``Payload``, and optionally ``Title`` (assets only) and ``Channel``. Iru fills in an
        ``Identifier`` it assigned. Credential-bearing asset URLs come back as ``****`` to a
        token that cannot edit library items.
    :ivar channels: Read-only. The channel each declaration goes out on, keyed by
        ``Identifier`` then platform (``mac``, ``iphone``, ``ipad``, ``shared_ipad``, ...);
        values are ``device``, ``user`` or ``none``.
    """

    declarations: list[dict[str, Any]] | None = None
    channels: dict[str, dict[str, str]] | None = None


class CustomDeclarations(LibraryItemDetail):
    """
    A custom declarations library item, as returned by ``/api/v2/library-items``.

    One item holds up to 100 declarations, hence the plural, which is also Iru's own name.

    :ivar configuration: The declarations and the channels they are sent on.
    :ivar schema_check: Iru's findings from checking the declarations against Apple's current
        release and beta schemas, recomputed on every read. Returned by ``get`` only, and
        ``None`` for auditors. Left as a dict while its shape settles during the v2 preview.
    """

    configuration: CustomDeclarationsConfiguration | None = None
    schema_check: dict[str, Any] | None = None
