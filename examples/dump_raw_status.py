"""Diagnostic: dump the raw binary status blocks of a real device.

Prints the start of Block 1 (routing) and every 16-byte slot of Block 3
(custom names), so the byte layout can be checked against the parser.
Read-only: it only logs in and performs one status GET.
"""

import asyncio
import os
import sys
from pathlib import Path

import aiohttp
from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from pypurelinkmatrix import PureLinkClient  # noqa: E402

load_dotenv()

host = os.getenv("PURELINK_HOST", "127.0.0.1")
port = os.getenv("PURELINK_PORT", "80")
username = os.getenv("PURELINK_USERNAME", "admin")
password = os.getenv("PURELINK_PASSWORD", "password")
host_with_port = f"{host}:{port}" if port != "80" else host


async def main() -> None:
    async with aiohttp.ClientSession() as session:
        client = PureLinkClient(session, host=host_with_port, username=username, password=password)
        await client.async_login()
        status = client.status
        await status._async_fetch_binary()

        print("Block sizes:", status.data_size)

        block1 = status.data_blocks[1]
        print("\nBlock 1, first 24 bytes (routing = bytes 0-3, one per output):")
        print(" ".join(f"{b:02x}" for b in block1[:24]))

        block3 = status.data_blocks[3]
        print(f"\nBlock 3 ({len(block3)} bytes), 16-byte slots:")
        for slot in range(len(block3) // 16):
            raw = block3[slot * 16 : slot * 16 + 16]
            text = raw.split(b"\x00")[0].decode("utf-8", errors="replace")
            print(f"  slot {slot:2d} @ {slot * 16:3d}: {text!r:20}  {raw.hex(' ')}")

        print("\nParsed by the library:")
        print("  routing:", status._parse_video_routing())
        for kind, names in status._parse_port_names().items():
            print(f"  {kind}: {names}")


asyncio.run(main())
