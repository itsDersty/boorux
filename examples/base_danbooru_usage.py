import asyncio

from boorux import Danbooru
from boorux.core.enums import Rating


async def main():
    async with Danbooru() as d:
        print(
            [
                x.model_dump()
                for x in (
                    await d.post_list(
                        tags=["chen", "solo"], rating=Rating.GENERAL, limit=15
                    )
                )
            ]
        )


asyncio.run(main())
