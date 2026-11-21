import asyncio

from boorux import Danbooru
from boorux.core.enums import Rating


async def main() -> None:
    async with Danbooru() as d:
        print([
            x.file_url
            for x in (
                await d.post_list(
                    tags=["chen", "solo"],
                    rating=Rating.GENERAL,
                    limit=15,
                    md5="ab4b9e7d752af4b53a5cf6f3622949f8",
                )
            )
        ])


asyncio.run(main())
