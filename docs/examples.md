# Examples

Practical examples covering common workflows with **BooruX**.

---

## 1. Searching Posts Across Different Engines

Each client exposes the same `posts.list` interface while returning engine-specific models with extra metadata.

```python
import asyncio
from boorux import Danbooru, Konachan, Rating, Safebooru


async def main() -> None:
    # Danbooru: categorized tags, fav_count, and media variants
    async with Danbooru() as danbooru:
        posts = await danbooru.posts.list(
            tags=["hakurei_reimu"],
            rating=Rating.GENERAL,
            order="score",
            limit=3,
        )
        for post in posts:
            print(
                f"[Danbooru #{post.id}] score={post.score}, artists={post.tags_artist}"
            )

    # Konachan (Moebooru): high-res JPEG URLs and file sizes
    async with Konachan() as konachan:
        posts = await konachan.posts.list(
            tags=["forest"],
            rating=Rating.GENERAL,
            order="random",
            limit=3,
        )
        for post in posts:
            print(
                f"[Konachan #{post.id}] original={post.file_url}, jpeg={post.jpeg_url}"
            )

    # Safebooru (Gelbooru): SFW board with unified Rating and uploader_name
    async with Safebooru() as safebooru:
        posts = await safebooru.posts.list(
            tags=["vocaloid"],
            order="score_desc",
            limit=3,
        )
        for post in posts:
            print(
                f"[Safebooru #{post.id}] uploader={post.uploader_name}, url={post.file_url}"
            )


asyncio.run(main())
```

---

## 2. Pagination (`before_id` Cursor vs Page Numbers)

### Cursor Pagination on Danbooru

For deep traversal on Danbooru, cursor pagination (`before_id` / `after_id`) avoids page drift when new posts are uploaded.

```python
import asyncio

from boorux.core.models.danbooru import DanbooruPost
from boorux import Danbooru, Rating


async def fetch_recent_posts(target_count: int = 50) -> list[DanbooruPost]:
    collected: list[DanbooruPost] = []

    async with Danbooru() as client:
        batch = await client.posts.list(
            tags=["forest"],
            rating=Rating.GENERAL,
            limit=25,
        )
        while batch and len(collected) < target_count:
            collected.extend(batch)
            if len(collected) >= target_count:
                break
            last_id = batch[-1].id
            batch = await client.posts.list(
                tags=["forest"],
                rating=Rating.GENERAL,
                limit=25,
                before_id=last_id,
            )

    return collected[:target_count]


async def main() -> None:
    posts = await fetch_recent_posts(50)
    print(f"Collected {len(posts)} posts")


asyncio.run(main())
```

### Standard Page Pagination (Moebooru & Safebooru)

```python
import asyncio
from boorux import Safebooru


async def main() -> None:
    async with Safebooru() as client:
        for page in range(1, 4):
            posts = await client.posts.list(tags=["touhou"], limit=10, page=page)
            if not posts:
                break
            print(f"Page {page}: fetched {len(posts)} posts (first ID: {posts[0].id})")


asyncio.run(main())
```

---

## 3. Working with Pools

Danbooru and Moebooru expose post pools differently:
- **Moebooru** (`Konachan`, `Yandere`, `Sakugabooru`) returns embedded `MoebooruPoolPost` objects inside `pools.get()` alongside the computed `post_ids` property.
- **Danbooru** returns `post_ids` inside `DanbooruPool`, which you can use directly or fetch via the `pool:<id>` metatag.

```python
import asyncio
from boorux import Danbooru, Konachan


async def main() -> None:
    # Moebooru: posts are returned directly in pools.get()
    async with Konachan() as konachan:
        pools = await konachan.pools.list(name_contains="touhou")
        if pools:
            detail = await konachan.pools.get(pools[0].id, page=1)
            print(f"Konachan pool '{detail.name}': {len(detail.posts)} posts loaded")
            print("Post IDs:", detail.post_ids[:5])

    # Danbooru: filter pools and fetch posts using the pool:<id> metatag
    async with Danbooru() as danbooru:
        pools = await danbooru.pools.list(
            name_contains="yuyuko", category="series", limit=1
        )
        if pools:
            pool = await danbooru.pools.get(pools[0].id)
            print(f"Danbooru pool '{pool.name}' has {pool.post_count} posts")
            posts = await danbooru.posts.list(tags=[f"pool:{pool.id}"], limit=10)
            print("First post URL:", posts[0].file_url if posts else None)


asyncio.run(main())
```

---

## 4. Searching Tags & Reading Comments

```python
import asyncio
from boorux import Danbooru, Konachan, Safebooru, TagCategory


async def main() -> None:
    # Danbooru: wildcard searches require '*'
    async with Danbooru() as danbooru:
        tags = await danbooru.tags.list(
            name_matches="*reimu*",
            category=TagCategory.CHARACTER,
            hide_empty=True,
            order="count",
            limit=5,
        )
        for tag in tags:
            print(f"{tag.name} ({tag.post_count} posts)")

        comments = await danbooru.comments.list(post_id=1, limit=5)
        for comment in comments:
            print(
                f"Comment #{comment.id} by user #{comment.creator_id}: {comment.body[:60]}"
            )

    # Konachan: substring tag matching works with or without '*'
    async with Konachan() as konachan:
        tags = await konachan.tags.list(name_matches="reimu", order="count", limit=5)
        print("Konachan top tag:", tags[0].name if tags else "none")

    # Safebooru: comments.list returns GelbooruComment with creator_name
    async with Safebooru() as safebooru:
        comments = await safebooru.comments.list(post_id=1)
        for comment in comments[:3]:
            print(f"Safebooru comment by {comment.creator_name}: {comment.body[:60]}")


asyncio.run(main())
```

---

## 5. Writing Generic Code with Capability Protocols

Use `@runtime_checkable` protocols (`SupportsPosts`, `SupportsComments`, `SupportsTags`, `SupportsPools`) to write reusable helpers that work across any compatible client.

```python
import asyncio
from boorux import (
    Danbooru,
    Safebooru,
    SupportsComments,
    SupportsPools,
    SupportsPosts,
    Yandere,
)


async def summarize_tag(client: SupportsPosts, tag: str) -> None:
    posts = await client.posts.list(tags=[tag], limit=1)
    if not posts:
        print(f"No posts found for '{tag}'")
        return

    post = posts[0]
    print(f"Latest post #{post.id} [{post.rating}]: {post.file_url}")

    if isinstance(client, SupportsComments):
        comments = await client.comments.list(post_id=post.id)
        print(f"  Comments found: {len(comments)}")

    if isinstance(client, SupportsPools):
        pools = await client.pools.list(limit=1)
        print(f"  Pools supported (sample: {pools[0].name if pools else 'none'})")
    else:
        print("  Pools are not supported by this board.")


async def main() -> None:
    async with Danbooru() as danbooru, Yandere() as yandere, Safebooru() as safebooru:
        for board in (danbooru, yandere, safebooru):
            await summarize_tag(board, "forest")


asyncio.run(main())
```

---

## 6. Custom `httpx.AsyncClient`, Mirrors & Error Handling

Inject a custom `httpx.AsyncClient` for proxies, custom timeouts, custom `User-Agent` headers, or Cloudflare-compatible transports. External clients are never closed automatically by BooruX.

```python
import asyncio
import httpx
from boorux import (
    APIError,
    AuthenticationError,
    BooruXError,
    CloudflareChallengeError,
    Danbooru,
    Konachan,
    NotFoundError,
    RateLimitError,
)


async def main() -> None:
    custom_http = httpx.AsyncClient(
        http2=True,
        headers={"User-Agent": "MyResearchBot/1.0 (user #12345)"},
        timeout=httpx.Timeout(20.0),
        follow_redirects=True,
        # proxy="http://127.0.0.1:8080",
    )

    try:
        async with Danbooru(httpx_client=custom_http) as client:
            try:
                post = await client.posts.get(999_999_999)
                print(post.file_url)
            except NotFoundError:
                print("Post was not found.")
            except RateLimitError as exc:
                print(f"Rate limited ({exc.status_code}) on {exc.url}")
            except CloudflareChallengeError as exc:
                print(f"Cloudflare challenge triggered on {exc.url}")
            except AuthenticationError as exc:
                print(f"Unauthorized/Forbidden ({exc.status_code}) on {exc.url}")
            except APIError as exc:
                print(f"Unexpected API error ({exc.status_code}) on {exc.url}")
            except BooruXError as exc:
                print(f"BooruX error: {exc}")
            except httpx.RequestError as exc:
                print(f"Network or timeout failure: {exc}")

        # Switch Konachan to its SFW mirror
        async with Konachan(
            base_url="https://konachan.net", httpx_client=custom_http
        ) as sfw:
            posts = await sfw.posts.list(tags=["forest"], limit=3)
            print(f"Mirror returned {len(posts)} posts")
    finally:
        await custom_http.aclose()


asyncio.run(main())
```

---

## 7. Streaming Media Downloads

Because BooruX exposes the underlying `httpx_client` on every engine instance, you can stream large PNGs or videos directly to disk without loading the whole file into memory.

```python
import asyncio
from pathlib import Path
from urllib.parse import urlsplit

from boorux import Konachan, Rating


async def download_post(
    client: Konachan, post_id: int, output_dir: Path
) -> Path | None:
    post = await client.posts.get(post_id)
    if post.file_url is None:
        return None

    output_dir.mkdir(parents=True, exist_ok=True)
    ext = Path(urlsplit(post.file_url).path).suffix or f".{post.file_ext}"
    destination = output_dir / f"{post.id}{ext}"

    async with client.httpx_client.stream("GET", post.file_url) as response:
        response.raise_for_status()
        with destination.open("wb") as file:
            async for chunk in response.aiter_bytes():
                file.write(chunk)

    return destination


async def main() -> None:
    async with Konachan(base_url="https://konachan.net") as client:
        posts = await client.posts.list(tags=["forest"], rating=Rating.GENERAL, limit=2)
        for post in posts:
            saved = await download_post(client, post.id, Path("downloads"))
            print(f"Saved: {saved}")


asyncio.run(main())
```