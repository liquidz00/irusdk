# Models

:::{warning}
These models describe responses; they are not input validation. Every field is optional and unknown
fields are preserved, because Iru adds fields between releases and a model that rejected them would
break the SDK on the vendor's schedule rather than ours. Do not rely on a field being present.
:::

Every model is re-exported from `irusdk.models`, so the submodule layout is an implementation
detail:

```python
from irusdk.models import Blueprint, Device
```

Some models add fields derived from the wire data — {attr}`~irusdk.models.devices.Device.os_major`
for counting devices by OS release without comparing version strings, and
{attr}`~irusdk.models.blueprints.Blueprint.present_percent` for how much of a blueprint is
reporting in. Those appear in `model_dump()`; the few that depend on the current clock, such as
{attr}`~irusdk.models.devices.Device.days_since_check_in`, are plain properties and do not.

## Base classes

```{eval-rst}
.. autopydantic_model:: irusdk.models.Model

.. autoproperty:: irusdk.models.Model.unknown_fields

.. autopydantic_model:: irusdk.models.UpstreamModel
```

## Devices

```{eval-rst}
.. autopydantic_model:: irusdk.models.devices.Device

.. autoproperty:: irusdk.models.devices.Device.os_major

.. autoproperty:: irusdk.models.devices.Device.os_version_info

.. autoproperty:: irusdk.models.devices.Device.days_since_check_in
```

## Blueprints

```{eval-rst}
.. autopydantic_model:: irusdk.models.blueprints.Blueprint

.. autoproperty:: irusdk.models.blueprints.Blueprint.present_count

.. autoproperty:: irusdk.models.blueprints.Blueprint.present_percent

.. autopydantic_model:: irusdk.models.blueprints.EnrollmentCode
```

## Users

```{eval-rst}
.. autopydantic_model:: irusdk.models.users.User

.. autopydantic_model:: irusdk.models.users.UserIntegration
```

## Tags

```{eval-rst}
.. autopydantic_model:: irusdk.models.tags.Tag
```

## Library items

`LibraryItem` is the v1 summary, as an item appears on a blueprint or device.
`LibraryItemDetail` is what every v2 library item shares, whatever its type.

```{eval-rst}
.. autopydantic_model:: irusdk.models.library.LibraryItem

.. autopydantic_model:: irusdk.models.library.LibraryItemDetail

.. autoclass:: irusdk.models.library.DeviceFamily
   :members:
   :undoc-members:
```

## Custom scripts

```{eval-rst}
.. autopydantic_model:: irusdk.models.custom_scripts.CustomScript

.. autoclass:: irusdk.models.custom_scripts.ExecutionFrequency
   :members:
   :undoc-members:
```

## Custom profiles

```{eval-rst}
.. autopydantic_model:: irusdk.models.custom_profiles.CustomProfile
```

## Windows custom scripts

`ScriptSource` is the exception to the warning above: it is an input, and it does check the
limits Iru enforces.

```{eval-rst}
.. autoclass:: irusdk.models.windows_custom_scripts.ScriptSource
   :members:

.. autopydantic_model:: irusdk.models.windows_custom_scripts.WindowsCustomScript

.. autopydantic_model:: irusdk.models.windows_custom_scripts.WindowsCustomScriptConfiguration

.. autopydantic_model:: irusdk.models.windows_custom_scripts.StoredScript

.. autoclass:: irusdk.models.windows_custom_scripts.ExecutionArchitecture
   :members:
   :undoc-members:

.. autoclass:: irusdk.models.windows_custom_scripts.ScriptMode
   :members:
   :undoc-members:
```

## Custom declarations

```{eval-rst}
.. autopydantic_model:: irusdk.models.custom_declarations.CustomDeclarations

.. autopydantic_model:: irusdk.models.custom_declarations.CustomDeclarationsConfiguration

.. autoclass:: irusdk.models.custom_declarations.DeclarationChannel
   :members:
   :undoc-members:
```

## Uploads

```{eval-rst}
.. autopydantic_model:: irusdk.models.uploads.Upload

.. autopydantic_model:: irusdk.models.uploads.UploadInstructions

.. autoclass:: irusdk.models.uploads.UploadState
   :members:
   :undoc-members:

.. autoclass:: irusdk.models.uploads.UploadStrategy
   :members:
   :undoc-members:
```

## Self Service

```{eval-rst}
.. autopydantic_model:: irusdk.models.self_service.SelfServiceCategory
```

## Shared

```{eval-rst}
.. autopydantic_model:: irusdk.models.common.UserRef

.. autopydantic_model:: irusdk.models.common.BlueprintRef
```
