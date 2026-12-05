# API reference

All methods are coroutines. Ports and presets are numbered from 1; where noted, `0` means
"all". Commands return `True` when the device accepted them and raise `DeviceError` when the
request fails. Out-of-range numbers raise `ValueError` before anything is sent.

- [PureLinkClient](#purelinkclient)
- [Status: `client.status`](#status-clientstatus)
- [Video and presets: `client.video`](#video-and-presets-clientvideo)
- [Audio: `client.audio`](#audio-clientaudio)
- [EDID: `client.edid`](#edid-clientedid)
- [Network: `client.network`](#network-clientnetwork)
- [System: `client.system`](#system-clientsystem)
- [Exceptions](#exceptions)
- [Logging](#logging)

## PureLinkClient

```python
PureLinkClient(
    websession: aiohttp.ClientSession,
    host: str,
    username: str = "",
    password: str = "",
    use_https: bool = False,
    verify_ssl: bool = True,
)
```

- `host`: IP or hostname, with `:port` if the web UI is not on port 80.
- `username`, `password`: 1-15 letters, digits or underscores. Checked in the constructor
  (`ValidationError`).

`await client.async_login()` logs in and returns `True`. Raises `AuthenticationError` for
wrong credentials and `PureLinkConnectionError` if the device is unreachable. Every other
call logs in by itself when needed, so calling it first is only useful to check the
credentials.

`client.state` is a local record of the commands sent through this client (routing, audio,
EDID). It is **not** read from the device: use `client.status` for that.

## Status: `client.status`

### `async_get_full_status() -> dict`

Reads everything with one request. Raises `DeviceError` if the device doesn't answer with
valid data (after one retry with a fresh login).

```python
{
    "video_routing": {"1": 2, "2": 2, "3": 1, "4": 4},  # output -> input
    "audio_state": {"1": {"hdmi": True, "de_embed": False}, ...},
    "edid_config": {"1": {"type": 0, "index": 0, "name": "Default1"}, ...},
    "port_names": {
        "inputs": {"1": "Camera", "2": "PC", "3": "Input3", "4": "Input4"},
        "outputs": {"1": "Projector", ...},
        "presets": {"1": "Meeting", ...},  # "1" to "8"
    },
    "network": {
        "dhcp": True,
        "ip": "192.168.1.100",
        "netmask": "255.255.255.0",
        "gateway": "192.168.1.1",
        "dns": "192.168.1.1",
        "mac": "46:58:4E:00:00:01",
    },
}
```

Names not set on the device come back as the device's defaults.

### Single-value getters

`async_get_video_routing()`, `async_get_audio_output_state()`,
`async_get_edid_configuration()`, `async_get_port_names()` return the matching part of the
dict above. Unlike `async_get_full_status()`, on failure they log a warning and return
default values instead of raising. They are kept for backwards compatibility; prefer
`async_get_full_status()`.

## Video and presets: `client.video`

| Method | Notes |
|---|---|
| `async_switch_matrix(output_port, input_port)` | `output_port` 1-4 or 0 for all, `input_port` 1-4 |
| `async_save_preset(preset_num)` | Saves the current routing to preset 1-8 |
| `async_recall_preset(preset_num)` | Recalls preset 1-8 |
| `async_rename_input(input_num, name)` | Input 1-4 |
| `async_rename_output(output_num, name)` | Output 1-4 |
| `async_rename_preset(preset_num, name)` | Preset 1-8 |

Names follow the same rule as credentials: 1-15 letters, digits or underscores.

## Audio: `client.audio`

| Method | Notes |
|---|---|
| `async_set_hdmi_output(output, enabled)` | Audio embedded in the HDMI output. `output` 1-4 or 0 for all |
| `async_set_de_embed_output(output, enabled)` | De-embedded audio output. `output` 1-4 or 0 for all |

## EDID: `client.edid`

| Method | Notes |
|---|---|
| `async_set_input_edid(input_num, edid_source)` | `input_num` 1-4 or 0 for all, `edid_source` 1-17 (table below) |
| `async_set_user_edid(source_profile, destination)` | Copies profile `source_profile` (1-17) to user slot 1-4, or 0 for all |
| `async_rename_input_port(input_num, name)` | Same as `video.async_rename_input`, sent to the EDID endpoint |

EDID sources:

| # | Profile |
|---|---|
| 1 | Default1: 4K60 444 LPCM 2.0, HDR:HLG |
| 2 | Default2: 4K60 420 LPCM 2.0 |
| 3 | Default3: 4K30 444 LPCM 2.0 |
| 4 | Default4: 1080P60 444 LPCM 2.0 |
| 5 | Default5: 4K60 444 DTS 5.1, HDR:HLG |
| 6 | Default6: 4K60 420 DTS 5.1 |
| 7 | Default7: 4K30 444 DTS 5.1 |
| 8 | Default8: 1080P60 444 DTS 5.1 |
| 9-12 | User1-User4 |
| 13-16 | EDID read from the display on Output1-Output4 |
| 17 | Temp |

## Network: `client.network`

| Method | Notes |
|---|---|
| `async_configure_static_ip(ip_address, subnet_mask, gateway)` | Sets a static address |
| `async_enable_dhcp()` / `async_disable_dhcp()` | |

The client keeps talking to the `host` it was created with: after changing the device's
address, create a new client.

## System: `client.system`

| Method | Notes |
|---|---|
| `async_reboot()` | The device drops off the network for a while |
| `async_factory_reset_common()` | Resets routing, audio, EDID and network settings. Keeps presets, names and user EDIDs |
| `async_factory_reset_all()` | Resets everything, presets and names included |
| `async_change_password(username, password)` | Changes (or creates) a user |

## Exceptions

```
PureLinkError
├── PureLinkConnectionError   device unreachable, connection closed
├── AuthenticationError       wrong username or password
├── ValidationError           bad host/credentials format, checked locally
└── DeviceError               a command or status read failed
```

All are in `pypurelinkmatrix.exceptions` and exported from `pypurelinkmatrix`.

## Logging

The library logs under the `pypurelinkmatrix` logger. Failed requests and retries are logged
at `DEBUG` level only, since the exception already carries the error, so a device that is
switched off doesn't flood the logs.

```python
import logging

logging.getLogger("pypurelinkmatrix").setLevel(logging.DEBUG)
```
