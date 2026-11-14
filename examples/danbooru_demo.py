import asyncio

from picture_api import Danbooru


async def main():
    async with Danbooru() as d:
        resp = await d.post_list(tags=["kirisame_marisa", "solo"], limit=10)
        print(resp)


asyncio.run(main())
