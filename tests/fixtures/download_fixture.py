import asyncio
import json
from pathlib import Path

from boorux import Danbooru

SAVE_FOLDER = Path(__file__).resolve().parent
SAVE_FOLDER.mkdir(exist_ok=True, parents=True)

URL = "https://danbooru.donmai.us/pools/29879.json"
FIXTURE_NAME = "danbooru_pool.json"

file = SAVE_FOLDER / FIXTURE_NAME


async def main() -> None:
    print("Start")  # ruff: ignore[print]
    async with Danbooru() as d:  # lets use client's httpx_client for headers
        resp = await d.httpx_client.get(URL)
        resp.raise_for_status()
        formatted_json = json.dumps(resp.json(), indent=4, ensure_ascii=False)
        file.write_text(formatted_json, encoding="utf-8")
        print("Finished. Check", str(file))  # ruff: ignore[print]


asyncio.run(main())
