# Contributing to BooruX

Contributions, bug reports, and new site presets are welcome.
Please open an issue first before implementing a new engine or breaking change.

## Development Setup

1. Fork the repository on GitHub.
2. Clone your fork and install dependencies:

```bash
git clone https://github.com/YOUR_USERNAME/boorux.git
cd boorux
uv sync
```

3. Create a new branch for your changes:

```bash
git checkout -b feat/your-feature-name
```

## Running Checks

Before opening a pull request, make sure all checks pass:

```bash
uv run ruff check .
uv run ruff format --check .
uv run ty check .
uv run pytest
```

If you are editing documentation, sync the docs group and verify the build:

```bash
uv sync --group docs
uv run mkdocs build --strict
```

## Submitting a Pull Request

1. Commit your changes and push the branch to your fork:

```bash
git push origin feat/your-feature-name
```

2. Open a Pull Request targeting the `main` branch of `itsDersty/boorux`.

## Project Layout

- `src/boorux/core/`: Enums, exceptions, protocols, Pydantic models, and `TypedDict` queries.
- `src/boorux/engines/`: Protocol implementations (`BaseBooruEngine`, `DanbooruEngine`, `MoebooruEngine`, `GelbooruEngine`).
- `src/boorux/sites/`: Declarative site presets (`Danbooru`, `Konachan`, `Yandere`, `Sakugabooru`, `Safebooru`).