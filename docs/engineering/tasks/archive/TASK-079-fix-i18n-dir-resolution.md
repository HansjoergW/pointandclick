# TASK-079: Fix I18n Directory Path Resolution and Convention

## metadata
- **Status:** COMPLETED
- **Task Type:** BUG_FIX
- **References:** 
  - Requirement: [REQ-012](../../../product/requirements/REQ-012-i18n-localization.md)
  - Bug Report: Language switching broken & translation keys not resolving in demo_game due to invalid i18n_dir resolution
  - Active Guidelines: [Guidelines](../../guidelines/)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `62e7c4fb-687d-4a2e-97f4-b68617153ae2`
  - **Design & Thought Log:** [TASK-079-thoughts.md](../../../scratch/TASK-079-thoughts.md)
  - **Execution Logs Archive:** [TASK-079-logs.zip](./TASK-079-logs.zip)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Fix the path resolution for `i18n_dir` in `PACGameConfig` and `I18nConfig`. When specified relatively in `game_config.json` (e.g. `"data/i18n"`), `i18n_dir` must resolve relative to `assets_dir` (matching standard asset resolution conventions) or fall back to standard conventions (`assets_dir / "data" / "i18n"` or `assets_dir / "i18n"`).

### 2. Functional & Technical Acceptance Criteria
- [x] When `i18n_dir` is relative in `PACGameConfig`, it is resolved against `assets_dir`.
- [x] If `i18n_dir` is omitted or `None`, automatic discovery checks `assets_dir / "data" / "i18n"` and `assets_dir / "i18n"` before defaulting to `None`.
- [x] Absolute paths for `i18n_dir` remain untouched.
- [x] In `demo_game`, localization manifest and language files load correctly, allowing language toggling and proper display of localized labels.
- [x] Comprehensive unit/functional tests cover relative, absolute, default, and omitted `i18n_dir` configurations.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Data Model Changes:**
  - In `PACGameConfig`: Update model validator / initialization to ensure `i18n.i18n_dir` is resolved against `assets.assets_dir` when provided relatively, and provide default resolution if `i18n.i18n_dir` is not explicitly set.
- **Interface & API Changes:**
  - No breaking changes to public APIs. `PACGameConfig.i18n_dir` continues to return `Path | None`.
- **Design Decisions & Patterns:**
  - Follow Convention over Configuration consistent with `AssetConfig` (which resolves `scenes_dir` and `items_file` relative to `assets_dir`).

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: pacframework.core.engine**
  - [MODIFY] [game_config.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/engine/game_config.py)
  - [MODIFY] [i18n_config.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/engine/i18n_config.py)

#### Test Code Changes (New & Modified Tests)
- [x] **Functional / Engine Configuration Tests**
  - [MODIFY] [test_game_config.py](file:///c:/ieu/projects/pointAndClick/tests/functional/unit/pacframework/core/engine/test_game_config.py)

#### Documentation
- [x] **Subsystems Architecture**
  - [MODIFY] [engine_config_and_assets.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/subsystems/engine_config_and_assets.md)

### 3. Execution Log / Notes
- Initialized branch `fix/TASK-079-fix-i18n-dir-resolution`.
- Adjusted `PACGameConfig._adapt_nested_or_flat_dict` to resolve `i18n_dir` against `assets_dir` and implement standard conventions (`assets_dir/data/i18n` or `assets_dir/i18n`).
- Cleaned up `I18nConfig` path validation.
- Added comprehensive unit tests in `test_game_config.py`.
- Verified complete QA suite passes.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Unit & Functional Tests:** `poetry run pytest tests/`
- [x] **QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected.
- [x] Test coverage meets the threshold requirement (>=90% -> 92.50%).

### 3. Test & Verification Output
```bash
========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check (Framework)
  [PASS]  Ruff Lint Check (Framework)
  [PASS]  Pyright Type Check (Framework)
  [PASS]  Pytest Execution (Framework)
  [PASS]  Ruff Format Check (Demo Game)
  [PASS]  Ruff Lint Check (Demo Game)
  [PASS]  Pytest Execution (Demo Game)
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total > 90%)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [x] Update execution logs archive reference.
- [x] Move task to `docs/engineering/tasks/archive/` and update metadata status to `COMPLETED`.

