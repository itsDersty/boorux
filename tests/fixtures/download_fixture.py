import asyncio
import json
from pathlib import Path
from xml.etree import ElementTree as ET

from boorux import Danbooru

SAVE_FOLDER = Path(__file__).resolve().parent
SAVE_FOLDER.mkdir(exist_ok=True, parents=True)

URL = "https://safebooru.org/index.php?page=dapi&s=tag&q=index&name=hakurei_reimu"
FIXTURE_NAME = "gelbooru_tag.xml"
FILE_TYPE = "xml"

file = SAVE_FOLDER / FIXTURE_NAME


def pretty_xml(content: bytes) -> str:
    root = ET.fromstring(content)
    ET.indent(root, space="    ")
    return ET.tostring(root, encoding="unicode")


async def main() -> None:
    print("Start", URL)  # ruff: ignore[print]
    async with Danbooru() as d:  # lets use client's httpx_client for headers
        resp = await d.httpx_client.get(URL)
        resp.raise_for_status()

        if FILE_TYPE == "json":
            formatted_json = json.dumps(resp.json(), indent=4, ensure_ascii=False)
            file.write_text(formatted_json, encoding="utf-8")
        elif FILE_TYPE == "xml":
            file.write_text(pretty_xml(resp.content))

        print("Finished. Check", str(file))  # ruff: ignore[print]


asyncio.run(main())
