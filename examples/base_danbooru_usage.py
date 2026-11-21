import asyncio

from boorux import Danbooru


async def main() -> None:
    async with Danbooru() as d:
        print([
            x.file_url
            for x in (
                await d.post_list(tags=["chssaqdasden"], limit=15, order="random")
            )
        ])


asyncio.run(main())
