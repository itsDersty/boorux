"""Danbooru API demo."""

import asyncio
from pathlib import Path

from httpx import AsyncClient

from picture_api import Danbooru

download_path = Path.cwd() / ".temp" / "danbooru_imgs_002"


async def _download(client: AsyncClient, url: str, name: str, ext: str):
    response = await client.get(url)

    file = download_path / f"{name}.{ext}"
    file.write_bytes(response.content)


async def posts(danbooru: Danbooru):
    """Download some posts to download_path."""
    download_path.mkdir(parents=True, exist_ok=True)

    posts = await danbooru.post_list(limit=10, tags=["hakurei_reimu", "solo"])
    # reimu pics, why not?

    for i, post in enumerate(posts):
        tags = ", ".join(post.tags[:3])
        name = f"{post.id}"
        print(f"Post #{i} - ({tags}) {post.file_url} ")
        await _download(danbooru.httpx_client, post.file_url, name, post.file_ext)


async def comments(danbooru: Danbooru):
    """Print some comments."""
    comments = await danbooru.comment_list(post_id=1)  # first post always have comments

    for i, comment in enumerate(comments):
        print(f"{comment.body} - id{comment.id} - by {comment.creator}")


async def tags(danbooru: Danbooru):
    """Print some tags."""
    tags = await danbooru.tag_list(limit=5)  # idk why it returns random tags

    for i, tag in enumerate(tags):
        print(f"{tag.name} - id{tag.id} - count {tag.count}")


async def pools(danbooru: Danbooru):
    """Print some pools."""
    raise NotImplementedError("Danbooru client doesn't have pool function for now. ;(")
    pools = await danbooru.pool_list()  # why it's always kinky shit

    for i, pool in enumerate(pools):
        print(f"{pool.name} - id{pool.id} - {pool.description[:64]}")


async def single_pool(danbooru: Danbooru):
    """Print some pool's data."""
    raise NotImplementedError("Danbooru client doesn't have pool function for now. ;(")
    pool = await danbooru.pool_get(id=556)
    # it's the last pool that i got from list api, so don't mind it
    print(pool)


async def main():
    async with Danbooru() as danbooru:
        try:
            choice = int(
                input(
                    """\
Danbooru API Demo.

Available functionionality:
1. Download posts (post_list)
2. Show comments (comment_list)
3. Show tags (tag_list)
4. WIP - Show pools (pool_list)
5. WIP - Show pool's data (pool_get)

To choose the option, type a number.
To exit the script, CTRL+C or random input.
> """
                )
            )
        except ValueError:
            return

        match choice:
            case 1:
                await posts(danbooru)
            case 2:
                await comments(danbooru)
            case 3:
                await tags(danbooru)
            case 4:
                await pools(danbooru)
            case 5:
                await single_pool(danbooru)
            case _:
                return


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
