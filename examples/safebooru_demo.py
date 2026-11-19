"""Safebooru API demo."""

import asyncio
from pathlib import Path

from httpx import AsyncClient

from picture_api import Safebooru

download_path = Path.cwd() / ".temp" / "safebooru_imgs_001"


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


async def posts(safebooru: Safebooru):
    """Download some posts to download_path."""
    download_path.mkdir(parents=True, exist_ok=True)

    posts = await safebooru.post_list(limit=10, tags=["hakurei_reimu"])
    # reimu pics, why not?

    for i, post in enumerate(posts):
        tags = ", ".join(post.tags[:3])
        name = f"{post.id} ({tags})"
        print(f"Post #{i} - ({tags}) {post.file_url} ")
        await _download(safebooru.httpx_client, post.file_url, name)


async def posts_display(safebooru: Safebooru):
    """Display some posts."""
    # same as posts() but without downloading. Halpful for api check
    posts = await safebooru.post_list(limit=30, tags=["hakurei_reimu", "solo"])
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


async def comments(safebooru: Safebooru):
    """Print some comments."""
    comments = await safebooru.comment_list(
        post_id=1
    )  # first post always have comments

    for i, comment in enumerate(comments):
        print(f"{comment.body} - id{comment.id} - by {comment.creator_name}")


async def tags(safebooru: Safebooru):
    """Print some tags."""
    tags = await safebooru.tag_list(limit=5)  # idk why it returns random tags

    for i, tag in enumerate(tags):
        print(f"{tag.name} - id{tag.id} - count {tag.post_count}")


async def main():
    async with Safebooru() as safebooru:
        try:
            choice = int(
                input(
                    """\
Safebooru API Demo.

Available functionionality:
1. Download posts (post_list)
11. Display posts (post_list)
2. Show comments (comment_list)
3. Show tags (tag_list)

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
            case 2:
                await comments(safebooru)
            case 3:
                await tags(safebooru)
            case _:
                return


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
