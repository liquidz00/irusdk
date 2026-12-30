"""Pydantic models for Iru API responses.

Every field is optional and unknown fields are preserved. Iru adds fields between releases, and a
model that rejected them would break the SDK on the vendor's schedule rather than ours.

Every model is re-exported here, so ``from irusdk.models import Device`` works without knowing
which submodule it lives in. The base classes and shared field types are in :mod:`.base`.

.. warning::
    These models describe responses; they are not input validation. Do not rely on them to
    guarantee a field is present.
"""

from .base import BlankAsNone, Model, UpstreamModel
from .blueprints import Blueprint, EnrollmentCode
from .common import BlueprintRef, UserRef
from .custom_apps import CustomApp, CustomAppUpload, InstallEnforcement, InstallType
from .custom_declarations import (
    CustomDeclarations,
    CustomDeclarationsConfiguration,
    DeclarationChannel,
)
from .custom_profiles import CustomProfile
from .custom_scripts import CustomScript, ExecutionFrequency
from .devices import Device
from .library import DeviceFamily, LibraryItem, LibraryItemDetail
from .self_service import SelfServiceCategory
from .tags import Tag
from .uploads import Upload, UploadInstructions, UploadState, UploadStrategy
from .users import User, UserIntegration
from .windows_custom_scripts import (
    ExecutionArchitecture,
    ScriptMode,
    ScriptSource,
    StoredScript,
    WindowsCustomScript,
    WindowsCustomScriptConfiguration,
)

__all__ = [
    "BlankAsNone",
    "Blueprint",
    "BlueprintRef",
    "CustomApp",
    "CustomAppUpload",
    "CustomDeclarations",
    "CustomDeclarationsConfiguration",
    "CustomProfile",
    "CustomScript",
    "DeclarationChannel",
    "Device",
    "DeviceFamily",
    "EnrollmentCode",
    "ExecutionArchitecture",
    "ExecutionFrequency",
    "InstallEnforcement",
    "InstallType",
    "LibraryItem",
    "LibraryItemDetail",
    "Model",
    "ScriptMode",
    "ScriptSource",
    "SelfServiceCategory",
    "StoredScript",
    "Tag",
    "Upload",
    "UploadInstructions",
    "UploadState",
    "UploadStrategy",
    "UpstreamModel",
    "User",
    "UserIntegration",
    "UserRef",
    "WindowsCustomScript",
    "WindowsCustomScriptConfiguration",
]
