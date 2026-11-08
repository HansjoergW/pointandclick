---
name: implement-python-logic
description: Use this skill to implement or modify Python source code under src/pacframework/ or demo_game/ following clean architecture, coding standards, and compliance rules. Enforces pre-write symbol verification, docstrings, value objects, keyword-only args, and module size limits.
---

# Implement Python Logic Skill

This skill guides the implementation of clean, decoupled, and compliant Python source code inside `src/pacframework/` and `demo_game/src/game/`.

## 1. Architectural Layers & Separation of Concerns

Code is organized strictly according to layer rules (`ARC-LAY` in `docs/engineering/guidelines/architecture/layers_module_guideline.md`):
- **Core Engine (`src/pacframework/core/`):** Pure engine domain logic (scene, audio, navigation/pathfinding, narrative runner, inventory, config). **Zero** presentation or Arcade drawing dependencies.
- **Presentation (`src/pacframework/presentation/`):** Viewports, cameras, UI sections, renderers, coordinators, and Arcade 3.x interactions.
- **CLI (`src/pacframework/cli/`):** Command-line interfaces and schema exporters via Click.
- **Demo Game (`demo_game/src/game/`):** Standalone reference game project consuming `pacframework`. Framework code must **never** import `demo_game`.

## 2. Pre-Write Verification & Guardrails

Before writing or editing code, execute this checklist to prevent common compliance and syntax failures:
1. **Symbol & Import Verification (Mandatory):**
   - Verify that any imported class, function, or constant exists and note its exact path using:
     ```powershell
     poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py find <symbol>
     ```
     or consult `docs/product/architecture/code_index.json`. Never guess or hallucinate imports.
2. **Upfront Module Line Count Check (`CDE-PYT-018`):**
   - Source files should remain $\le 500$ LOC (advisory $500$–$800$ LOC, hard ceiling $> 800$ LOC). If an existing target file has $\ge 500$ LOC or the new logic is substantial, evaluate cohesion and proactively decompose into dedicated submodules (e.g. renderers, handlers, coordinators) instead of appending.

## 3. Mandatory Compliance Rules (Top Failure Triggers)

Every Python implementation must strictly adhere to the following rules:

### A. Google-Style Docstrings (`CDE-PYT-004`)
- All public modules, classes, and methods must have complete Google-style docstrings.
- Docstrings must include concise descriptions and complete `Args:`, `Returns:`, and `Raises:` blocks with explicit types and parameter explanations.

### B. Value Object Encapsulation (`CDE-PYT-008`)
- Spatial 2D coordinates must always be typed and passed as `Point(x=..., y=...)` or `Dimension(width=..., height=...)` value objects (`pacframework.core.geometry`).
- Never pass loose numeric float/int coordinate tuples `(x, y)` across method boundaries.

### C. Zero Positional Arguments Policy (`CDE-PYT-019`)
- Public methods, constructors, and dataclasses must enforce keyword-only arguments via the `*` marker (e.g. `def __init__(self, *, config: GameConfig, ...):`).

### D. Canonical Attribute Access & No `hasattr`/`getattr` (`CDE-PYT-010`)
- Never use defensive `hasattr` or `getattr` fallbacks to inspect domain models or context objects.
- Rely on explicit canonical contracts. Optional attributes must be typed as `T | None = None` and checked via `if obj.field is not None:`.

### E. Static Import Integrity & No Dynamic Imports (`CDE-PYT-019`)
- All imports must be static top-level imports. Never use `importlib.import_module` or `__import__` to bypass circular dependency checks. Decouple via interfaces/protocols or the `EventBus`.

### F. No Runtime Mutation of Frozen Domain Objects or Events (`CDE-PYT-020`)
- Production code under `src/` must never mutate immutable `frozen=True` dataclasses or domain events at runtime using `object.__setattr__`, `__setattr__`, or monkey-patching.
- Model behavior overrides and suppressions declaratively via engine configuration flags or coordinator options.

## 4. Execution Workflow

### Step 1: Pre-Write Check
- Check symbol paths via `inspect_ast.py find <symbol>`.
- Check target file line count ($\le 400$ LOC limit).

### Step 2: Implement Code
- Apply keyword-only signatures, value objects, and Google docstrings.
- Follow layer boundaries (`core` $\leftarrow$ `presentation` $\leftarrow$ `game`).

### Step 3: Fast Feedback Loop (Do NOT run full QA yet)
- Run targeted static pre-flight check:
  ```powershell
  poetry run python run_qa.py --preflight
  ```
- Run targeted pytest for the modified module's mirrored test:
  ```powershell
  poetry run pytest tests/functional/unit/pacframework/<path>/test_<module>.py
  ```
- Fix any formatting, typing, or lint issues immediately before proceeding to full QA.

