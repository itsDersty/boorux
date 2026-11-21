"""Danbooru API demo."""

import asyncio
import contextlib
from pathlib import Path

from httpx import AsyncClient

from boorux import Danbooru

download_path = Path.cwd() / ".temp" / "danbooru_imgs_002"


async def _download(client: AsyncClient, url: str | None, name: str, ext: str) -> None:
    if url is None:
        print("URL is None, skipping", name, "...")
        return
    response = await client.get(url)

    file = download_path / f"{name}.{ext}"
    file.write_bytes(response.content)


async def posts(danbooru: Danbooru) -> None:
    """Download some posts to download_path."""
    download_path.mkdir(parents=True, exist_ok=True)

    posts = await danbooru.post_list(limit=10, tags=["hakurei_reimu", "solo"])
    # reimu pics, why not?

    for i, post in enumerate(posts):
        tags = ", ".join(post.tags[:3])
        name = f"{post.id}"
        print(f"Post #{i} - ({tags}) {post.file_url} ")
        await _download(danbooru.httpx_client, post.file_url, name, post.file_ext)


async def posts_display(danbooru: Danbooru) -> None:
    """Display some posts."""
    # same as posts() but without downloading. Helpful for api check
    posts = await danbooru.post_list(limit=30, tags=["hakurei_reimu", "solo"])
    # reimu pics, why not?

    for post in posts:
        tags = ", ".join(post.tags)
        print(f"""\
Post #{post.id}
Rating: {post.rating.upper()}
Tags:({tags})
URL: {post.file_url}
{"-" * 30}""")


async def comments(danbooru: Danbooru) -> None:
    """Print some comments."""
    comments = await danbooru.comment_list(post_id=1)  # first post always have comments

    for comment in comments:
        print(f"{comment.body} - id{comment.id} - by id-{comment.creator_id}")


async def tags(danbooru: Danbooru) -> None:
    """Print some tags."""
    tags = await danbooru.tag_list(limit=5)

    for tag in tags:
        print(f"{tag.name} - id{tag.id} - count {tag.post_count}")


async def pools(danbooru: Danbooru) -> None:
    """Print some pools."""
    pools = await danbooru.pool_list(name_contains="yuyuko")

    for pool in pools:
        print(
            f"{pool.name} - id{pool.id} - {pool.description[:64]}"
        )  # description was eaten by yuyuko... om nom nom


async def single_pool(danbooru: Danbooru) -> None:
    """Print some pool's data."""
    pool = await danbooru.pool_get(4587)  # Very innocent and cute pool, i like it :D
    print(pool)


async def main() -> None:
    async with Danbooru() as danbooru:
        try:
            choice = int(
                input(  # ruff: ignore[blocking-input-in-async-function]
                    """\
Danbooru API Demo.

Available functionionality:
1. Download posts (post_list)
11. Display posts (post_list)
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
                await posts(danbooru)
            case 11:
                await posts_display(danbooru)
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
    with contextlib.suppress(KeyboardInterrupt):
        asyncio.run(main())
