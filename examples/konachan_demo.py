"""Konachan API demo."""

import asyncio
from pathlib import Path

from httpx import AsyncClient

from picture_api import Konachan

download_path = Path.cwd() / ".temp" / "test_imgs_005"


async def _download(client: AsyncClient, url: str | None, name: str):
    if url is None:
        print("URL is None, skipping", name, "...")
        return
    response = await client.get(url)
    ext: str = (
        response.headers.get("Content-Type", "unknown/unknown")
        .split("/")[1]
        .split(";")[0]
        # some hack to get file extension from "image/jpeg; encoding: UTF-8"
    )

    file = download_path / f"{name}.{ext}"
    file.write_bytes(response.content)


async def posts(konachan: Konachan):
    """Download some posts to download_path."""
    download_path.mkdir(parents=True, exist_ok=True)

    posts = await konachan.post_list(limit=10, tags=["hakurei_reimu"])
    # reimu pics, why not?

    for i, post in enumerate(posts):
        tags = ", ".join(post.tags[:3])
        name = f"{post.id} ({tags})"
        print(f"Post #{i} - ({tags}) {post.file_url} ")
        await _download(konachan.httpx_client, post.file_url, name)


async def posts_display(konachan: Konachan):
    """Display some posts."""
    # same as posts() but without downloading. Halpful for api check
    posts = await konachan.post_list(limit=30, tags=["hakurei_reimu"])
    # reimu pics, why not?

    for i, post in enumerate(posts):
        tags = ", ".join(post.tags)
        print(f"""\
Post #{post.id}
Rating: {post.rating.upper()}
Tags:({tags})
Date: {post.updated_at}
URL: {post.file_url} 
{"-" * 30}""")


async def comments(konachan: Konachan):
    """Print some comments."""
    comments = await konachan.comment_list(post_id=1)  # first post always have comments

    for i, comment in enumerate(comments):
        print(f"{comment.body} - id{comment.id} - by {comment.creator_name}")


async def tags(konachan: Konachan):
    """Print some tags."""
    tags = await konachan.tag_list(limit=5)  # idk why it returns random tags

    for i, tag in enumerate(tags):
        print(f"{tag.name} - id{tag.id} - count {tag.post_count}")


async def pools(konachan: Konachan):
    """Print some pools."""
    pools = await konachan.pool_list()  # why it's always kinky shit

    for i, pool in enumerate(pools):
        print(f"{pool.name} - id{pool.id} - {pool.description[:64]}")


async def single_pool(konachan: Konachan):
    """Print some pool's data."""
    pool = await konachan.pool_get(556)
    # it's the last pool that i got from list api, so don't mind it
    print(pool)


def switch_base_url(konachan: Konachan, base_url: str):
    """Switch base URL."""
    print(f"Switching base URL: {konachan.base_url} -> {base_url}")
    konachan.base_url = base_url


def print_help():
    print("""\
Konachan API Demo.

Available functionionality:
1. Download posts (post_list)
11. Display posts (post_list)
2. Show comments (comment_list)
3. Show tags (tag_list)
4. Show pools (pool_list)
5. Show pool's data (pool_get)

help: show this text
exit: leave this script
com: switch base URL to https://konachan.com (primary domain)
net: switch base URL to https://konachan.net (SFW mirror)

To choose the option, type a function name.
To exit the script, CTRL+C or 'exit' command""")


async def main():
    print_help()

    async with Konachan() as konachan:
        while True:
            try:
                choice = input("> ")
            except ValueError:
                return

            match choice:
                case "1":
                    await posts(konachan)
                case "11":
                    await posts_display(konachan)
                case "2":
                    await comments(konachan)
                case "3":
                    await tags(konachan)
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
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
