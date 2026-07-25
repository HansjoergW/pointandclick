# Agent Directives for Point & Click Adventure Project

## Communication

- **Chat language**: English (default).
- **Communication**: Token-optimized. No filler phrases. Concise, precise statements.
- **Documentation**: Always in English, Markdown format, stored in `docs/`. Short, precise, token-efficient.
- **Code**: All comments, variable names, function names, docstrings in English.
- **Architecture decisions**: Always present options and wait for the user's decision.
- **Dependencies**: Always ask for approval before adding any new third-party dependency.

## Code Style & Quality

### Formatting

- **Formatter**: Ruff (`ruff format`).
- **Max line length**: 120 characters.
- **Quote style**: Double quotes (Ruff default).

### Linting

- **Linter**: Ruff (`ruff check`), covering pyflakes, pycodestyle, isort, bugbear, and more.
- Enabled rule sets: `E`, `F`, `W`, `I`, `UP`, `B`, `SIM`, `RUF`.

### Type Checking

- **Tool**: Pyright in `standard` mode.
- All code must be fully type-annotated (function signatures, return types, class attributes).

### Docstrings

- **Style**: Google style.
- All public classes, methods, and functions must have docstrings.
- Module-level docstrings describe the module's purpose and responsibilities.

### Testing

- **Framework**: pytest.
- **Location**: `tests/` at project root.
- **Coverage**: Minimum 90% enforced via `pytest-cov`.
- Prefer headless tests that don't require a display/GPU.
- Test file naming: `test_<module>.py`.
- Test class naming: `Test<ClassName>`.

### Logging

- Use Python's standard `logging` module with structured levels (DEBUG, INFO, WARNING, ERROR).
- Each module should create its own logger: `logger = logging.getLogger(__name__)`.
- Never use bare `print()` for operational output.

### Error Handling

- Define custom exception classes in `src/engine/exceptions.py`.
- Use a hierarchy of engine-specific exceptions (e.g., `SceneNotFoundError`, `InkEvaluationError`).
- All custom exceptions inherit from a base `EngineError` class.
- Include descriptive error messages with context.

## Git Workflow

### Branching

- **Strategy**: GitHub Flow (feature branches + main).
- Branch naming: `feat/<name>`, `fix/<name>`, `refactor/<name>`, `docs/<name>`.

### Commits

- **Format**: Conventional Commits.
  - `feat:` — New feature
  - `fix:` — Bug fix
  - `refactor:` — Code restructuring without behavior change
  - `docs:` — Documentation only
  - `test:` — Adding or updating tests
  - `chore:` — Build, tooling, config changes
- Keep commits atomic and focused.

## Architecture Rules

### Separation of Concerns

- **Engine** (Python in `src/engine/`) handles rendering, input, pathfinding.
- **Data** (JSON in `data/`) defines scenes, hotspots, walkboxes, items.
- **Narrative** (Ink in `dialogue/`) manages dialogue, puzzle logic, game state flags.

### Data Consistency

- Always validate scene JSON files against `data/schemas/scene.schema.json` before finishing tasks.
- All scene files must conform to the schema structure.

### Ink Dialogue

- Store all story progression, flags, and dialogue branching in `dialogue/*.ink`.
- Do NOT hardcode dialogue text into Python files.
- Use Ink variables for all game state flags (e.g., `has_key`, `door_unlocked`).

### Asset Pipeline

- Spritesheets must follow the manifest standard in `data/schemas/sprite.schema.json`.
- Background images use layered PNGs (background + foreground) for parallax effects.

### Code Structure

- Engine code lives in `src/engine/` — keep modules focused and decoupled.
- Game entry point is `src/main.py`.
- Tests in `tests/` — prefer headless tests that don't require a display.

## Primary Stack

- **Language**: Python 3.12+
- **Framework**: Arcade (OpenGL-accelerated)
- **Dialogue**: Ink via ink-py
- **Data**: JSON with JSON Schema validation
- **Asset Tools**: Aseprite CLI + Python scripts
- **Package Manager**: Poetry (pyproject.toml, local .venv)
- **Formatter**: Ruff
- **Linter**: Ruff
- **Type Checker**: Pyright (standard mode)
- **Testing**: pytest + pytest-cov (90% minimum)
- **QA Script**: `run_qa.py` / `run_qa.sh` (runs all checks)

## Workflow

When asked to implement new features:

1. Update JSON Schemas if new data structures are needed
2. Update Ink files for narrative/puzzle changes
3. Update Python engine modules for new mechanics
4. Add/update tests to cover new functionality
5. Validate all JSON files against schemas
6. **Run `poetry run python run_qa.py` after any code changes** — all checks must pass before completing
