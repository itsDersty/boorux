"""Safebooru API demo."""

import asyncio
import contextlib
from pathlib import Path

from httpx import AsyncClient

from boorux import Safebooru

download_path = Path.cwd() / ".temp" / "safebooru_imgs_001"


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


async def posts(safebooru: Safebooru) -> None:
    """Download some posts to download_path."""
    download_path.mkdir(parents=True, exist_ok=True)

    posts = await safebooru.post_list(limit=10, tags=["hakurei_reimu"])
    # reimu pics, why not?

    for i, post in enumerate(posts):
        tags = ", ".join(post.tags[:3])
        name = f"{post.id} ({tags})"
        print(f"Post #{i} - ({tags}) {post.file_url} ")
        await _download(safebooru.httpx_client, post.file_url, name)


async def posts_display(safebooru: Safebooru) -> None:
    """Display some posts."""
    # same as posts() but without downloading. Helpful for api check
    posts = await safebooru.post_list(limit=30, tags=["hakurei_reimu", "solo"])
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


async def post_display(safebooru: Safebooru) -> None:
    """Display some posts."""
    # same as posts() but without downloading. Helpful for api check
    post = await safebooru.post_get(12345)
    # reimu pics, why not?
    tags = ", ".join(post.tags)
    print(f"""\
Post #{post.id}
Rating: {post.rating.upper()}
Tags:({tags})
Date: {post.updated_at}
URL: {post.file_url}
{"-" * 30}""")


async def comments(safebooru: Safebooru) -> None:
    """Print some comments."""
    comments = await safebooru.comment_list(
        post_id=1
    )  # first post always have comments

    for comment in comments:
        print(f"{comment.body} - id{comment.id} - by {comment.creator_name}")


async def tags(safebooru: Safebooru) -> None:
    """Print some tags."""
    tags = await safebooru.tag_list(limit=5)  # idk why it returns random tags

    for tag in tags:
        print(f"{tag.name} - id{tag.id} - count {tag.post_count}")


async def tag(safebooru: Safebooru) -> None:
    """Print some tags."""
    tag = await safebooru.tag_get(29)  # idk why it returns random tags
    print(f"{tag.name} - id{tag.id} - count {tag.post_count}")


async def main() -> None:
    async with Safebooru() as safebooru:
        try:
            choice = int(
                input(  # ruff: ignore[blocking-input-in-async-function]
                    """\
Safebooru API Demo.

Available functionionality:
1. Download posts (post_list)
11. Display posts (post_list)
12. Display one post (post_get)
2. Show comments (comment_list)
3. Show tags (tag_list)
31. Show one tag (tag_get)

To choose the option, type a number.
To exit the script, CTRL+C or random input.
> """
                )
            )
        except ValueError:
            return

        match choice:
            case 1:
                await posts(safebooru)
            case 11:
                await posts_display(safebooru)
            case 12:
                await post_display(safebooru)
            case 2:
                await comments(safebooru)
            case 3:
                await tags(safebooru)
            case 31:
                await tag(safebooru)
            case _:
                return


if __name__ == "__main__":
    with contextlib.suppress(KeyboardInterrupt):
        asyncio.run(main())
