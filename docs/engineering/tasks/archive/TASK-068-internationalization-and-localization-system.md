---
id: TASK-068
title: Internationalization and Localization System (i18n)
type: task
status: completed
task_type: FEATURE_IMPLEMENTATION
description: Implement a modular, data-driven Internationalization (i18n) and Localization subsystem supporting 4 languages (English, German, Spanish, Japanese). All user-facing strings across UI, items, scene hot.
tags: [task, feature_implementation, internationalization, localization, system]
conversation_id: bce039e6-a2f1-4424-b412-4c4f035d79bd
---

# TASK-068: Internationalization and Localization System (i18n)

## metadata
- **Status:** COMPLETED
- **Task Type:** FEATURE_IMPLEMENTATION
- **References:**
  - Requirement:
  - Bug Report:
  - ADR (Architecture Decision Record):
  - Active Guidelines: [layers_module_guideline.md](../../guidelines/architecture/layers_module_guideline.md), [game_architecture_guideline.md](../../guidelines/architecture/game_architecture_guideline.md)
- **Traceability & History (For Analysis):**
  - **Conversation ID:** `bce039e6-a2f1-4424-b412-4c4f035d79bd`
  - **Design & Thought Log:** [TASK-068-thoughts.md](../../../scratch/TASK-068-thoughts.md) (Optional)
  - **Execution Logs Archive:** [TASK-068-logs.zip](./TASK-068-logs.zip) (Created during archiving)

---

## I. WHAT (Definition & Scope)

### 1. Goal
Implement a modular, data-driven Internationalization (i18n) and Localization subsystem supporting 4 languages (English, German, Spanish, Japanese). All user-facing strings across UI, items, scene hotspots/objects, and Ink dialogue/narration are extracted into externalized domain-partitioned JSON files and resolved via a centralized `LocalizationManager` with fallback and runtime language-switch support.

### 2. Functional & Technical Acceptance Criteria
- [x] Directory structure `data/i18n/{lang}/` created supporting 4 languages:
  - `en` (English - default / fallback)
  - `de` (German)
  - `es` (Spanish)
  - `ja` (Japanese)
  - `data/i18n/i18n_manifest.json` defines supported languages, metadata (display names), and default language.
- [x] Modular file partitioning per language:
  - `ui.json`: Standard UI, menu titles, inventory labels, language names/actions.
  - `items.json`: Item display names and descriptions (`name_key`, `description_key`).
  - `scenes/{scene_name}.json`: Hotspot display names, examine texts, descriptions.
  - `dialogues/{dialogue_name}.json`: Dialogue lines and narration strings.
- [x] `LocalizationManager` engine service:
  - Loads and caches string dictionaries for the active language in-memory (no persistent config storage required for this task).
  - Fast lookup method: `loc.t(key: str, default: str | None = None) -> str`.
  - Fallback mechanism: Missing keys in active language fallback to default language (`en` or configured default) before returning the key itself.
  - Language switching: `loc.set_language(lang_code: str)` reloads dictionaries and dispatches an event/callback.
  - Helper to get available languages: `loc.get_available_languages() -> list[LanguageInfo]`.
- [x] Menu UI Language Selector:
  - Add language selection action/toggle in `menu_ui.py` (cycles EN, DE, ES, JA).
  - Menu labels dynamically update when switching languages.
- [x] Data models & schema integration:
  - Update `items.json` and item models/schemas to reference translation keys.
  - Update scene JSONs and hotspot models/schemas to reference translation keys.
- [x] Ink Runner integration:
  - `ink_runner.py` output and dialogue triggers are resolved via `LocalizationManager`.
- [x] UI & View integration:
  - `inventory_ui.py`, `dialog_ui.py`, `menu_ui.py`, and `pac_gameplay_view.py` fetch dynamic localized strings on render/hover.
- [x] Automated i18n compliance test:
  - Pytest test in `tests/compliance/` verifies key parity across all 4 language files (no missing keys in `de`, `es`, `ja` compared to `en`).
- [x] Full QA suite (`run_qa.py`) executes cleanly with >= 90% total test coverage.

### 3. Architecture & Design Specification (The "Design-Freeze")
- **Directory & Manifest Layout:**
  ```text
  data/i18n/
    ├── i18n_manifest.json
    ├── en/
    │   ├── ui.json
    │   ├── items.json
    │   ├── scenes/
    │   │   ├── street.json
    │   │   ├── alley.json
    │   │   └── room_inside.json
    │   └── dialogues/
    │       └── main_story.json
    ├── de/
    │   ├── ui.json
    │   ├── items.json
    │   ├── scenes/
    │   └── dialogues/
    ├── es/
    │   ├── ui.json
    │   ├── items.json
    │   ├── scenes/
    │   └── dialogues/
    └── ja/
        ├── ui.json
        ├── items.json
        ├── scenes/
        └── dialogues/
  ```
- **LocalizationManager Design:**
  - Located under `src/pacframework/core/i18n/localization_manager.py`.
  - In-memory flat dictionary: `_strings: dict[str, str]` populated from all sub-JSONs on `load_language()`.
  - Thread-safe / fast $O(1)$ string resolution.
  - Emits `LanguageChangedEvent` or invokes registered callbacks upon language change.
- **Ink Story Translation Resolution:**
  - Story lines contain keys or dialogue strings resolved via `LocalizationManager.t(text)` before presentation.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [x] The implementation aligns with the design specifications defined under "WHAT".
- [x] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [x] **Component: i18n Subsystem**
  - [NEW] `src/pacframework/core/i18n/localization_manager.py`
  - [NEW] `src/pacframework/core/i18n/models.py`
  - [NEW] `src/pacframework/core/i18n/__init__.py`
- [x] **Component: Data & Schema**
  - [NEW] `data/schemas/i18n.schema.json`
  - [NEW] `data/i18n/i18n_manifest.json`
  - [NEW] `data/i18n/en/...` (all domain files)
  - [NEW] `data/i18n/de/...` (all domain files)
  - [NEW] `data/i18n/es/...` (all domain files)
  - [NEW] `data/i18n/ja/...` (all domain files)
  - [MODIFY] `assets/data/items.json`
  - [MODIFY] `src/pacframework/core/config.py`
  - [MODIFY] `src/pacframework/core/json/models.py`
  - [MODIFY] `src/game/main.py`
- [x] **Component: Framework & UI Integration**
  - [MODIFY] `src/pacframework/core/scene/inventory.py`
  - [MODIFY] `src/pacframework/presentation/ui/inventory_ui.py`
  - [MODIFY] `src/pacframework/presentation/ui/dialog_ui.py`
  - [MODIFY] `src/pacframework/presentation/ui/menu_ui.py`
  - [MODIFY] `src/pacframework/views/pac_gameplay_view.py`

#### Test Code Changes (New & Modified Tests)
- [x] **Unit & Integration Tests**
  - [NEW] `tests/functional/unit/pacframework/core/i18n/test_localization_manager.py`
  - [MODIFY] `tests/functional/unit/pacframework/presentation/ui/test_menu_ui.py`
- [x] **Compliance Tests**
  - [NEW] `tests/compliance/i18n/test_i18n_parity.py`

### 3. Execution Log / Notes
- Implemented `LocalizationManager` with recursive directory loading for JSON translation bundles.
- Implemented `LanguageInfo` and `I18nManifest` Pydantic models.
- Added language selector button in `DefaultMenuUI` that dynamically updates when cycling between languages.
- Connected `Inventory`, `DefaultDialogUI`, and `PACGameplayView` to translate item names, descriptions, UI headers, and dialogue triggers.
- Verified 100% key parity across `en`, `de`, `es`, and `ja` via compliance test `test_all_languages_have_key_parity`.

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [x] **Ruff Format & Lint:** `poetry run python -m ruff check src/ tests/`
- [x] **Pyright:** `poetry run python -m pyright src/`
- [x] **Pytest Execution:** `poetry run python -m pytest tests/ -v`
- [x] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [x] Layer boundaries are respected (i18n module is in core layer, decoupled from rendering).
- [x] Test coverage meets the framework's threshold requirements (>= 90% total, 91.72% achieved, all modules >= 80%).
- [x] 100% key parity across `en`, `de`, `es`, and `ja`.

### 3. Test & Verification Output
```bash
===================== 168 passed, 120 warnings in 14.58s ======================

========================================================================
  Point & Click Adventure — QA Check
========================================================================

========================================================================
  Ruff Format Check
========================================================================
  -> Ruff Format Check: PASSED

========================================================================
  Ruff Lint Check
========================================================================
  -> Ruff Lint Check: PASSED

========================================================================
  Pyright Type Check
========================================================================
  -> Pyright Type Check: PASSED

========================================================================
  Pytest Execution
========================================================================
  -> Pytest Execution: PASSED

========================================================================
  Coverage Thresholds (Per-Module >= 80%, Total > 90%)
========================================================================
  Total Coverage: 91.72% (Target: > 90%)
  [PASS] All modules meet or exceed 80% coverage.

  -> Coverage Thresholds (Per-Module >= 80%, Total > 90%): PASSED

========================================================================
  Branch Safety Check (No direct src/tests changes on main)
========================================================================
  [PASS] Branch 'feat/task-068-i18n-localization' satisfies safety rules (12 changes in src/tests).

  -> Branch Safety Check (No direct src/tests changes on main): PASSED

========================================================================
  SUMMARY
========================================================================
  [PASS]  Ruff Format Check
  [PASS]  Ruff Lint Check
  [PASS]  Pyright Type Check
  [PASS]  Pytest Execution
  [PASS]  Coverage Thresholds (Per-Module >= 80%, Total > 90%)
  [PASS]  Branch Safety Check (No direct src/tests changes on main)
========================================================================
  All checks passed!
========================================================================
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-068-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
