# BooruX

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Typed: PEP 561](https://img.shields.io/badge/typing-PEP%20561-blue)](https://peps.python.org/pep-0561/)
[![Code style: Ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)

Modern, async, strictly-typed Python 3.12+ API client for Booru imageboards (Danbooru, Moebooru, Gelbooru), powered by **HTTPX (HTTP/2)** and **Pydantic v2**.

---

## Features

- **3-Layer Architecture:** Clean separation between abstract core interfaces, engine implementations (`DanbooruEngine`, `MoebooruEngine`, `GelbooruEngine`), and site presets (`Danbooru`, `Konachan`, `Yandere`, `Sakugabooru`, `Safebooru`).
- **Unified & Specialized Models:** Consistent base schemas (`Post`, `Comment`, `Tag`, `Pool`) alongside full, engine-specific models (`DanbooruPost`, `MoebooruPost`, `GelbooruPost`, `DanbooruMediaAsset`) validated via Pydantic v2.
- **Typed Queries with Autocomplete:** Query parameters typed with `TypedDict` and `Unpack`, giving rich IDE autocompletion for filters, ordering literals, and date ranges without opaque kwargs dictionaries.
- **Runtime Capability Protocols:** Inspect and write polymorphic code against `@runtime_checkable` protocols: `SupportsPosts`, `SupportsComments`, `SupportsTags`, and `SupportsPools`.
- **Structured Exceptions:** Clear error hierarchy rooted in `BooruXError`, with specialized exceptions for `NotFoundError`, `RateLimitError` (HTTP 429), `CloudflareChallengeError`, and `AuthenticationError` (HTTP 401/403).
- **HTTP/2 Transport & Dependency Injection:** Connect to imageboards over HTTP/2 with connection pooling, or inject your own custom `httpx.AsyncClient` for proxies, custom headers, or test harnesses.

---

## Installation

Install using `pip`:

```bash
pip install boorux
```

Or with `uv`:

```bash
uv add boorux
```

---

## Quick Start

### Basic Usage

Fetch recent posts using an asynchronous context manager:

```python
import asyncio
from boorux import Danbooru


async def main() -> None:
    async with Danbooru() as client:
        posts = await client.post_list(tags=["hakurei_reimu", "solo"], limit=5)
        for post in posts:
            print(f"#{post.id} [{post.rating}] {post.file_url}")


asyncio.run(main())
```

### Engine-Specific Fields & Polymorphism

Access site-specific fields with full type safety, or write reusable code against capability protocols:

```python
import asyncio
from boorux import Danbooru, Konachan, SupportsPosts


async def print_first_post(client: SupportsPosts, tag: str) -> None:
    # Polymorphic helper accepting any client supporting posts
    posts = await client.post_list(tags=[tag], limit=1)
    if posts:
        post = posts[0]
        print(f"Post #{post.id}: {post.width}x{post.height}")


async def main() -> None:
    async with Danbooru() as danbooru:
        await print_first_post(danbooru, "scenery")

        # Danbooru-specific categorical tag breakdowns and media variants
        danbooru_posts = await danbooru.post_list(tags=["cat"], limit=1)
        if danbooru_posts:
            print("Artists:", danbooru_posts[0].tags_artist)
            print("Characters:", danbooru_posts[0].tags_character)

    async with Konachan() as konachan:
        # Moebooru pools include contained posts and computed post IDs
        pool = await konachan.pool_get(pool_id=556)
        print(f"Pool '{pool.name}' post IDs:", pool.post_ids)


asyncio.run(main())
```

### Custom `httpx.AsyncClient` (Proxies & Headers)

Pass an existing `httpx.AsyncClient` to customize timeouts, configure proxies, or provide specialized user agents:

```python
import asyncio
import httpx
from boorux import Danbooru


async def main() -> None:
    custom_http = httpx.AsyncClient(
        http2=True,
        headers={"User-Agent": "MyImageArchiver/1.0 (contact: user@example.com)"},
        timeout=httpx.Timeout(30.0),
    )

    # When passing an external client, BooruX borrows it without closing it on exit
    async with Danbooru(httpx_client=custom_http) as client:
        posts = await client.post_list(limit=10)
        print(f"Fetched {len(posts)} posts")

    await custom_http.aclose()


asyncio.run(main())
```

---

## Supported Sites & Capabilities

| Site | Underlying Engine | Posts | Comments | Tags | Pools |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Danbooru** (`danbooru.donmai.us`) | `DanbooruEngine` | ✅ | ✅ | ✅ | ✅ |
| **Konachan** (`konachan.com` / `.net`) | `MoebooruEngine` | ✅ | ✅ | ✅ | ✅ |
| **Yandere** (`yande.re`) | `MoebooruEngine` | ✅ | ✅ | ✅ | ✅ |
| **Sakugabooru** (`sakugabooru.com`) | `MoebooruEngine` | ✅ | ✅ | ✅ | ✅ |
| **Safebooru** (`safebooru.org`) | `GelbooruEngine` | ✅ | ⚠️ *List only* | ✅ | ❌ |

> **Note:**
> - **Safebooru Comments:** Safebooru supports `comment_list`, but does not provide an endpoint for single comment lookup (`comment_get`).
> - **Safebooru Pools:** Safebooru does not have a pool API (`pool_list` and `pool_get` are not supported).

---

## Error Handling & API Notes

All exceptions inherit from `BooruXError`:

```python
import asyncio
from boorux import (
    APIError,
    AuthenticationError,
    BooruXError,
    CloudflareChallengeError,
    Danbooru,
    NotFoundError,
    RateLimitError,
)


async def main() -> None:
    async with Danbooru() as client:
        try:
            post = await client.post_get(999_999_999)
        except NotFoundError:
            print("Post does not exist.")
        except RateLimitError as exc:
            print(f"Rate limited by {exc.url} (HTTP {exc.status_code})")
        except CloudflareChallengeError as exc:
            print(f"Cloudflare challenge encountered at {exc.url}")
        except AuthenticationError as exc:
            print(f"Authentication failed: HTTP {exc.status_code}")
        except APIError as exc:
            print(f"HTTP error {exc.status_code} requesting {exc.url}")
        except BooruXError as exc:
            print(f"BooruX client error: {exc}")


asyncio.run(main())
```

### Important API Quirks

- **Danbooru Tag Search Limits:** Unauthenticated and free accounts are limited to searching **2 tags** at once. System metatags (`rating:`, `order:`, `md5:`) are free metatags and do not count against this limit.
- **Konachan Mirrors:** If `https://konachan.com` is inaccessible or blocked in your network, you can switch to the official SFW mirror by passing `base_url`:
  ```python
  async with Konachan(base_url="https://konachan.net") as client:
      ...
  ```
- **Cursor Pagination:** Danbooru supports cursor-based pagination via `before_id` and `after_id` in `post_list`:
  ```python
  posts = await client.post_list(before_id=1234567, limit=50)
  ```

---

## Roadmap (Planned for `0.2.0`+)

- **Authentication & Write Endpoints:** API key and user hash auth, creating comments, adding tags, favoriting, and uploading media.
- **Additional Engines & Sites:** Support for `gelbooru.com` (with authentication), and `rule34.xxx`.
- **Media Download Helpers:** Streaming image and video downloader with concurrent connection pooling and file integrity verification.
- **Auto-Pagination Helpers:** Asynchronous generators for automatic pagination.

---

## License

This project is licensed under the [MIT License](LICENSE).
