# pypurelinkmatrix

Asyncio Python client for PureLink HDMI matrix switchers, talking to the device's
built-in web interface (the same HTTP endpoints its web page uses).

Tested with the **PureTools PT-MA-HD44M** (4x4 4K HDMI matrix). Other models from the same
family probably speak the same protocol, but I have not been able to test them.

It is the library behind the [PureLink Matrix integration for Home Assistant](https://github.com/MatteoGheza/homeassistant_purelink_matrix).

## What it can do

- Route inputs to outputs, save and recall the 8 presets
- Rename inputs, outputs and presets
- Toggle HDMI and de-embedded audio per output
- Set the EDID profile per input, copy EDIDs into the user slots
- Read the whole device state in one request: routing, audio, EDID, names, network settings
- Network (DHCP/static IP) and system commands (reboot, factory reset, change password)
- A small simulator of the device, handy for development without the hardware

## Installation

```bash
pip install pypurelinkmatrix
```

Python 3.9 or newer. The only runtime dependency is `aiohttp`.

## Usage

The client does not create its own HTTP session: pass it an `aiohttp.ClientSession`
(in Home Assistant, the shared one).

```python
import asyncio

import aiohttp

from pypurelinkmatrix import PureLinkClient


async def main() -> None:
    async with aiohttp.ClientSession() as session:
        client = PureLinkClient(
            session,
            host="192.168.1.100",  # use "host:port" if the web UI is not on port 80
            username="admin",
            password="admin",
        )
        await client.async_login()

        status = await client.status.async_get_full_status()
        print(status["video_routing"])  # {'1': 2, '2': 2, '3': 1, '4': 4}  output -> input
        print(status["port_names"]["inputs"])

        await client.video.async_switch_matrix(output_port=1, input_port=3)
        await client.video.async_recall_preset(2)


asyncio.run(main())
```

Ports and presets are numbered from 1, like on the device's web page. Where it makes sense,
`0` means "all" (e.g. `async_switch_matrix(output_port=0, input_port=2)`).

Every call raises a subclass of `PureLinkError` on failure:

| Exception                 | When                                                   |
|---------------------------|--------------------------------------------------------|
| `PureLinkConnectionError` | The device can't be reached or closed the connection   |
| `AuthenticationError`     | The device rejected the username/password              |
| `ValidationError`         | Invalid host or credentials format (checked locally)   |
| `DeviceError`             | A command or a status read failed                      |

Invalid port or preset numbers raise `ValueError` before anything is sent.

The full list of methods is in [API_REFERENCE.md](API_REFERENCE.md), and there are runnable
scripts in [examples/](examples/).

### How status reads work

The device returns its state as four binary blocks (network, runtime, EDID names, custom
names). The client remembers a CRC of each block and sends it with the next request, so the
device only resends what changed: a status poll is usually a few hundred bytes.

If a response is empty, truncated or not binary (it happens, for example right after the
device boots or when the session expires), it is discarded, the client logs in again and
retries once. If that fails too, `async_get_full_status()` raises `DeviceError`. It never
returns made-up default values.

The protocol notes are in [PROTOCOL_RESEARCH.md](PROTOCOL_RESEARCH.md).

## Credentials

The device only accepts usernames and passwords of 1 to 15 letters, digits or underscores.
The client checks this before sending anything.

The device web UI uses plain HTTP and sends the credentials base64-encoded, which is not
encryption: keep the matrix on a trusted network.

## Simulator

```bash
pip install "pypurelinkmatrix[simulator]"
purelink-sim
```

Starts a fake matrix on port 8000 with a terminal UI showing its state. Point the client (or
Home Assistant) at `127.0.0.1:8000`, user `admin`, password `admin`.

## Development

```bash
uv sync --group dev --extra simulator
uv run pytest
uv run ruff check src tests examples
uv run black --check src tests examples
uv run mypy src/pypurelinkmatrix
```

To check the parser against a real device, `examples/dump_raw_status.py` prints the raw
status blocks next to what the library makes of them (it only reads, it changes nothing).
Copy `.env.example` to `.env` and fill in your device's address and credentials first.

Releases are published to PyPI by GitHub Actions when a GitHub release is created. The tag
must match the version in `pyproject.toml`.

## 🤖 AI Assistance Disclosure

Parts of this project were developed with the assistance of Artificial Intelligence. AI tools were utilized as an accelerator to:
* Co-author and refine segments of the core library code.
* Help parse and structure raw data payloads during the reverse-engineering of the original hardware protocol.
* Transform early functional prototypes into a structured, production-ready package architecture.
* Generate test suites (`pytest`) and draft structural documentation.

While AI assisted in speeding up the development workflow, all architectural decisions, hardware testing, protocol verification, and final code reviews were executed entirely by the author to ensure reliability and accuracy.

## License

GPL-3.0-only, see [LICENSE](LICENSE).

This project is not affiliated with or endorsed by PureLink. Product names are trademarks of
their respective owners.

## Special Thanks
Many thanks to:
- PureLink for hardware (and less for their documentation)
- [HTTP Toolkit](https://httptoolkit.com/) for making reverse engineering so much easier
- [Github Copilot](https://github.com/features/copilot) for helping me writing a prototype (and unit testing) faster
