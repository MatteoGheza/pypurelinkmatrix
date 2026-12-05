# Changelog

## 0.1.3

Fixes found while running the Home Assistant integration against a real PT-MA-HD44M, checked
against captures of the device's own web page.

### Fixed

- `async_get_full_status()` no longer returns default values (all outputs on input 1, names
  `Input_1`...) when a request fails: it raises `DeviceError`. Before, any timeout or expired
  session made the routing and the names silently "reset".
- Status is read with one request instead of four.
- Empty, truncated or non-binary responses are discarded without touching the cached data.
  The client logs in again and retries once. The device does sometimes answer with an
  empty body.
- The client logs in again after the session expires (it used to stay "authenticated"
  forever).
- Input and output names were shifted by one slot: input 1 showed input 2's name, and
  input 4 / output 4 never got theirs.
- CRCs are sent as unpadded hex, like the device's web page. A CRC starting with `0` never
  matched before, so the device resent that block on every poll.
- Simulator: routing is encoded 0-based like the real device, and CRCs are compared as
  numbers.

### Added

- `network` in `async_get_full_status()`: DHCP flag, IP, netmask, gateway, DNS and MAC.
- `py.typed` marker: the package ships its type hints.
- `examples/dump_raw_status.py` to compare the raw status blocks with the parsed values.

### Changed

- `requests` and `python-dotenv` are no longer runtime dependencies (they were never used by
  the library; `python-dotenv` is only needed by the examples).
- Connection errors and retries are logged at `DEBUG` instead of `ERROR`/`WARNING`: the
  exception is still raised.

## 0.1.2 and earlier

See the [git history](https://github.com/MatteoGheza/pypurelinkmatrix/commits/master).
