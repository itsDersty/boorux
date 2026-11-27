# Contributing to BooruX

Contributions, bug reports, and new site presets are welcome.
Please open an issue first before implementing a new engine or breaking change

## Development Setup

```bash
git clone https://github.com/itsDersty/boorux.git
cd boorux
uv sync
```

## Running Checks

```bash
uv run ruff check .
uv run ruff format --check .
uv run ty check .
uv run pytest
```

## Project Layout

- `src/boorux/core/`: Enums, exceptions, protocols, Pydantic models, and `TypedDict` queries.
- `src/boorux/engines/`: Protocol implementations (`BaseBooruEngine`, `DanbooruEngine`, `MoebooruEngine`, `GelbooruEngine`).
- `src/boorux/sites/`: Declarative site presets (`Danbooru`, `Konachan`, `Yandere`, `Sakugabooru`, `Safebooru`).