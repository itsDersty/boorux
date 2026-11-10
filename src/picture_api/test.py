"""List and download posts from safebooru."""

import asyncio
from pathlib import Path

from httpx import AsyncClient

from picture_api.clients import SafebooruClient
from picture_api.core.enums import Rating
from picture_api.core.models import CommentQuery, PostQuery

download_path = Path.cwd() / ".temp" / "test_imgs_001"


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
        safebooru = SafebooruClient(httpx_client)
        posts = await safebooru.list_posts(
            PostQuery(
                limit=5, tags=["hakurei_reimu", "solo", "blush"], rating=Rating.GENERAL
            )
        )

        for i, post in enumerate(posts):
            tags = ", ".join(post.tags[:3])
            name = f"{post.id} ({tags})"
            print(f"Post #{i} - ({tags}) {post.file_url} ")
            await download(httpx_client, post.file_url, name)


async def comments():
    async with AsyncClient() as httpx_client:
        safebooru = SafebooruClient(httpx_client)
        comments = await safebooru.list_comments(CommentQuery(post_id=1))

        for i, comment in enumerate(comments):
            print(f"{comment.body} - id{comment.id} - by {comment.creator}")


async def main():
    match int(input("type a number (1=posts; 2=comments): ")):
        case 1:
            await posts()
        case 2:
            await comments()


if __name__ == "__main__":
    asyncio.run(main())
