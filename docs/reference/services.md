# Services

Each service is reached as an attribute of a client — `client.devices`, `client.blueprints`, and so
on. The async twins carry the same methods and signatures; only `await` and `async for` differ.

## Devices

```{eval-rst}
.. autoclass:: irusdk.services.devices.DevicesAPI
   :members:

.. autoclass:: irusdk.services.devices.AsyncDevicesAPI
   :members:
```

## Blueprints

```{eval-rst}
.. autoclass:: irusdk.services.blueprints.BlueprintsAPI
   :members:

.. autoclass:: irusdk.services.blueprints.AsyncBlueprintsAPI
   :members:
```

## Users

```{eval-rst}
.. autoclass:: irusdk.services.users.UsersAPI
   :members:

.. autoclass:: irusdk.services.users.AsyncUsersAPI
   :members:
```

## Tags

```{eval-rst}
.. autoclass:: irusdk.services.tags.TagsAPI
   :members:

.. autoclass:: irusdk.services.tags.AsyncTagsAPI
   :members:
```

## Custom scripts

```{eval-rst}
.. autoclass:: irusdk.services.custom_scripts.CustomScriptsAPI
   :members:

.. autoclass:: irusdk.services.custom_scripts.AsyncCustomScriptsAPI
   :members:
```

## Custom profiles

```{eval-rst}
.. autoclass:: irusdk.services.custom_profiles.CustomProfilesAPI
   :members:

.. autoclass:: irusdk.services.custom_profiles.AsyncCustomProfilesAPI
   :members:
```

## Windows custom scripts

On Iru's v2 API, in preview.

```{eval-rst}
.. autoclass:: irusdk.services.windows_custom_scripts.WindowsCustomScriptsAPI
   :members:

.. autoclass:: irusdk.services.windows_custom_scripts.AsyncWindowsCustomScriptsAPI
   :members:
```

## Custom declarations

On Iru's v2 API, in preview.

```{eval-rst}
.. autoclass:: irusdk.services.custom_declarations.CustomDeclarationsAPI
   :members:

.. autoclass:: irusdk.services.custom_declarations.AsyncCustomDeclarationsAPI
   :members:
```

## Uploads

On Iru's v2 API, in preview.

```{eval-rst}
.. autoclass:: irusdk.services.uploads.UploadsAPI
   :members:

.. autoclass:: irusdk.services.uploads.AsyncUploadsAPI
   :members:
```

## Self Service

```{eval-rst}
.. autoclass:: irusdk.services.self_service.SelfServiceAPI
   :members:

.. autoclass:: irusdk.services.self_service.AsyncSelfServiceAPI
   :members:
```
