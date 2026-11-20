"""Konachan API demo."""

import asyncio
import contextlib
from pathlib import Path

from httpx import AsyncClient

from boorux import Konachan

download_path = Path.cwd() / ".temp" / "test_imgs_005"


async def _download(client: AsyncClient, url: str | None, name: str) -> None:
    if url is None:
        print("URL is None, skipping", name, "...")
        return
    response = await client.get(url)
    ext: str = (
        response.headers
        .get("Content-Type", "unknown/unknown")
        .split("/")[1]
        .split(";")[0]
        # some hack to get file extension from "image/jpeg; encoding: UTF-8"
    )

    file = download_path / f"{name}.{ext}"
    file.write_bytes(response.content)


async def posts(konachan: Konachan) -> None:
    """Download some posts to download_path."""
    download_path.mkdir(parents=True, exist_ok=True)

    posts = await konachan.post_list(limit=10, tags=["hakurei_reimu"])
    # reimu pics, why not?

    for i, post in enumerate(posts):
        tags = ", ".join(post.tags[:3])
        name = f"{post.id} ({tags})"
        print(f"Post #{i} - ({tags}) {post.file_url} ")
        await _download(konachan.httpx_client, post.file_url, name)


async def posts_display(konachan: Konachan) -> None:
    """Display some posts."""
    # same as posts() but without downloading. Helpful for api check
    posts = await konachan.post_list(limit=30, tags=["hakurei_reimu"])
    # reimu pics, why not?

    for post in posts:
        tags = ", ".join(post.tags)
        print(f"""\
Post #{post.id}
Rating: {post.rating.upper()}
Tags:({tags})
Date: {post.updated_at}
URL: {post.file_url}
{"-" * 30}""")


async def post_display(konachan: Konachan) -> None:
    post = await konachan.post_get(12345)
    tags = ", ".join(post.tags)
    print(f"""\
Post #{post.id}
Rating: {post.rating.upper()}
Tags:({tags})
Date: {post.updated_at}
URL: {post.file_url}""")


async def comments(konachan: Konachan) -> None:
    """Print some comments."""
    comments = await konachan.comment_list(post_id=1)  # first post always have comments

    for comment in comments:
        print(f"{comment.body} - id{comment.id} - by {comment.creator_name}")


async def comment(konachan: Konachan) -> None:
    """Print some comments."""
    comment = await konachan.comment_get(221)
    print(f"{comment.body} - id{comment.id} - by {comment.creator_name}")


async def tags(konachan: Konachan) -> None:
    """Print some tags."""
    tags = await konachan.tag_list(limit=5)  # idk why it returns random tags

    for tag in tags:
        print(f"{tag.name} - id{tag.id} - count {tag.post_count}")


async def tag(konachan: Konachan) -> None:
    """Print some tags."""
    tag = await konachan.tag_get(29)  # idk why it returns random tags
    print(f"{tag.name} - id{tag.id} - count {tag.post_count}")


async def pools(konachan: Konachan) -> None:
    """Print some pools."""
    pools = await konachan.pool_list()  # why it's always kinky shit

    for pool in pools:
        print(f"{pool.name} - id{pool.id} - {pool.description[:64]}")


async def single_pool(konachan: Konachan) -> None:
    """Print some pool's data."""
    pool = await konachan.pool_get(556)
    # it's the last pool that i got from list api, so don't mind it
    print(pool)


def switch_base_url(konachan: Konachan, base_url: str) -> None:
    """Switch base URL."""
    print(f"Switching base URL: {konachan.base_url} -> {base_url}")
    konachan.base_url = base_url


def print_help() -> None:
    print("""\
Konachan API Demo.

Available functionionality:
1. Download posts (post_list)
11. Display posts (post_list)
12. Display one post (post_get)
2. Show comments (comment_list)
21. Show comment (comment_get)
3. Show tags (tag_list)
31. Show tag (tag_get)
4. Show pools (pool_list)
5. Show pool's data (pool_get)

help: show this text
exit: leave this script
com: switch base URL to https://konachan.com (primary domain)
net: switch base URL to https://konachan.net (SFW mirror)

To choose the option, type a function name.
To exit the script, CTRL+C or 'exit' command""")


async def main() -> None:  # ruff: ignore[complex-structure, too-many-branches]
    print_help()

    async with Konachan() as konachan:
        while True:
            try:
                choice = input("> ")  # ruff: ignore[blocking-input-in-async-function]
            except ValueError:
                return

            match choice:
                case "1":
                    await posts(konachan)
                case "11":
                    await posts_display(konachan)
                case "12":
                    await post_display(konachan)
                case "2":
                    await comments(konachan)
                case "21":
                    await comment(konachan)
                case "3":
                    await tags(konachan)
                case "31":
                    await tag(konachan)
                case "4":
                    await pools(konachan)
                case "5":
                    await single_pool(konachan)
                case "help":
                    print_help()
                case "exit":
                    return
                case "com":
                    switch_base_url(konachan, "https://konachan.com")
                case "net":
                    switch_base_url(konachan, "https://konachan.net")
                case _:
                    print("Incorrect command.")
                    continue


if __name__ == "__main__":
    with contextlib.suppress(KeyboardInterrupt):
        asyncio.run(main())
