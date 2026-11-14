"""Konachan API demo."""

import asyncio
from pathlib import Path

from httpx import AsyncClient

from picture_api.clients import KonachanClient

download_path = Path.cwd() / ".temp" / "test_imgs_004"


async def _download(client: AsyncClient, url: str, name: str):
    response = await client.get(url)
    ext: str = (
        response.headers.get("Content-Type", "unknown/unknown")
        .split("/")[1]
        .split(";")[0]
        # some hack to get file extension from "image/jpeg; encoding: UTF-8"
    )

    file = download_path / f"{name}.{ext}"
    file.write_bytes(response.content)


async def posts(konachan: KonachanClient, httpx_client: AsyncClient):
    """Download some posts to download_path."""
    download_path.mkdir(parents=True, exist_ok=True)

    konachan.base_url = "https://konachan.net"  # TODO: i had cloudflare issue when using .com domain. this library should somehow process cloudflare verification - raising an error or even avoid it if allowed?
    posts = await konachan.post_list(limit=10, tags=["hakurei_reimu"])
    # reimu pics, why not?

    for i, post in enumerate(posts):
        tags = ", ".join(post.tags[:3])
        name = f"{post.id} ({tags})"
        print(f"Post #{i} - ({tags}) {post.file_url} ")
        await _download(httpx_client, post.file_url, name)


async def comments(konachan: KonachanClient):
    """Print some comments."""
    comments = await konachan.comment_list(post_id=1)  # first post always have comments

    for i, comment in enumerate(comments):
        print(f"{comment.body} - id{comment.id} - by {comment.creator}")


async def tags(konachan: KonachanClient):
    """Print some tags."""
    tags = await konachan.tag_list(limit=5)  # idk why it returns random tags

    for i, tag in enumerate(tags):
        print(f"{tag.name} - id{tag.id} - count {tag.count}")


async def pools(konachan: KonachanClient):
    """Print some pools."""
    pools = await konachan.pool_list()  # why it's always kinky shit

    for i, pool in enumerate(pools):
        print(f"{pool.name} - id{pool.id} - {pool.description[:64]}")


async def single_pool(konachan: KonachanClient):
    """Print some pool's data."""
    pool = await konachan.pool_get(id=556)
    # it's the last pool that i got from list api, so don't mind it
    print(pool)


async def main():
    async with AsyncClient() as httpx_client:
        konachan = KonachanClient(httpx_client=httpx_client)

        try:
            choice = int(
                input(
                    """\
Konachan API Demo.

Available functionionality:
1. Download posts (post_list)
2. Show comments (comment_list)
3. Show tags (tag_list)
4. Show pools (pool_list)
5. Show pool's data (pool_get)

To choose the option, type a number.
To exit the script, CTRL+C or random input.
> """
                )
            )
        except ValueError:
            return

        match choice:
            case 1:
                await posts(konachan, httpx_client)
            case 2:
                await comments(konachan)
            case 3:
                await tags(konachan)
            case 4:
                await pools(konachan)
            case 5:
                await single_pool(konachan)
            case _:
                return


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
