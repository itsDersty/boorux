"""List and download posts from konachan."""

import asyncio
from pathlib import Path

from httpx import AsyncClient

from picture_api.clients import KonachanClient
from picture_api.core.enums import Rating
from picture_api.core.models import (
    CommentQuery,
    PoolDetailQuery,
    PoolQuery,
    PostQuery,
    TagQuery,
)

download_path = Path.cwd() / ".temp" / "test_imgs_003"


async def download(client: AsyncClient, url: str, name: str):
    response = await client.get(url)
    ext: str = (
        response.headers.get("Content-Type", "some/unknown").split("/")[1].split(";")[0]
    )

    file = download_path / f"{name}.{ext}"
    file.touch(exist_ok=True)
    file.write_bytes(response.content)


async def posts():
    download_path.mkdir(parents=True, exist_ok=True)

    async with AsyncClient() as httpx_client:
        konachan = KonachanClient(httpx_client=httpx_client)
        posts = await konachan.post_list(
            PostQuery(limit=5, tags=["hakurei_reimu"], rating=Rating.GENERAL)
        )

        for i, post in enumerate(posts):
            tags = ", ".join(post.tags[:3])
            name = f"{post.id} ({tags})"
            print(f"Post #{i} - ({tags}) {post.file_url} ")
            await download(httpx_client, post.file_url, name)


async def comments():
    async with AsyncClient() as httpx_client:
        konachan = KonachanClient(httpx_client=httpx_client)
        comments = await konachan.comment_list(CommentQuery(post_id=1))

        for i, comment in enumerate(comments):
            print(f"{comment.body} - id{comment.id} - by {comment.creator}")


async def tags():
    async with AsyncClient() as httpx_client:
        konachan = KonachanClient(httpx_client=httpx_client)
        tags = await konachan.tag_list(TagQuery(limit=5))

        for i, tag in enumerate(tags):
            print(f"{tag.name} - id{tag.id} - count {tag.count}")


async def pools():
    async with AsyncClient() as httpx_client:
        konachan = KonachanClient(httpx_client=httpx_client)
        pools = await konachan.pool_list(PoolQuery())

        for i, pool in enumerate(pools):
            print(f"{pool.name} - id{pool.id} - {pool.description[:64]}")


async def single_pool():
    async with AsyncClient() as httpx_client:
        konachan = KonachanClient(httpx_client=httpx_client)
        pool = await konachan.pool_get(
            PoolDetailQuery(id=556)
        )  # it's the last pool that i got from list api, so don't mind it
        print(pool)


async def main():
    match int(
        input("type a number (1=posts; 2=comments; 3=tags; 4=pools; 5=single_pool): ")
    ):
        case 1:
            await posts()
        case 2:
            await comments()
        case 3:
            await tags()
        case 4:
            await pools()
        case 5:
            await single_pool()


if __name__ == "__main__":
    asyncio.run(main())
