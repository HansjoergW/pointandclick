# TASK-068: Internationalization and Localization System (i18n)

## metadata
- **Status:** READY_TO_IMPLEMENT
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
- [ ] Directory structure `data/i18n/{lang}/` created supporting 4 languages:
  - `en` (English - default / fallback)
  - `de` (German)
  - `es` (Spanish)
  - `ja` (Japanese)
  - `data/i18n/i18n_manifest.json` defines supported languages, metadata (display names), and default language.
- [ ] Modular file partitioning per language:
  - `ui.json`: Standard UI, menu titles, inventory labels, language names/actions.
  - `items.json`: Item display names and descriptions (`name_key`, `description_key`).
  - `scenes/{scene_name}.json`: Hotspot display names, examine texts, descriptions.
  - `dialogues/{dialogue_name}.json`: Dialogue lines and narration strings.
- [ ] `LocalizationManager` engine service:
  - Loads and caches string dictionaries for the active language in-memory (no persistent config storage required for this task).
  - Fast lookup method: `loc.t(key: str, default: str | None = None) -> str`.
  - Fallback mechanism: Missing keys in active language fallback to default language (`en` or configured default) before returning the key itself.
  - Language switching: `loc.set_language(lang_code: str)` reloads dictionaries and dispatches an event/callback.
  - Helper to get available languages: `loc.get_available_languages() -> list[LanguageInfo]`.
- [ ] Menu UI Language Selector:
  - Add language selection action/toggle in `menu_ui.py` (e.g. cycle or submenu with EN, DE, ES, JA).
  - Menu labels dynamically update when switching languages.
- [ ] Data models & schema integration:
  - Update `items.json` and item models/schemas to reference translation keys.
  - Update scene JSONs and hotspot models/schemas to reference translation keys.
- [ ] Ink Runner integration:
  - `ink_runner.py` resolves translation keys emitted by Ink story lines or tags via `LocalizationManager`.
- [ ] UI & View integration:
  - `inventory_ui.py`, `dialog_box_ui.py`, `menu_ui.py`, and `pac_gameplay_view.py` fetch dynamic localized strings on render/hover.
- [ ] Automated i18n compliance test:
  - Pytest test in `tests/compliance/` verifies key parity across all 4 language files (no missing keys in `de`, `es`, `ja` compared to `en`).
- [ ] Full QA suite (`run_qa.py`) executes cleanly with >= 90% total test coverage.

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
  - Story lines contain keys (e.g. `dialogue.street.npc_talk_01`) or tags `# key:dialogue.street.npc_talk_01`.
  - `InkRunner` resolves line text via `LocalizationManager.t(text)` before yielding narrative presentation steps.

---

## II. HOW (Implementation Log)

### 1. Architectural Alignment
- [ ] The implementation aligns with the design specifications defined under "WHAT".
- [ ] The implementation strictly adheres to the linked Guidelines.

### 2. Implementation Checklist & Files Changed

#### Source Code Changes
- [ ] **Component: i18n Subsystem**
  - [NEW] `src/pacframework/core/i18n/localization_manager.py`
  - [NEW] `src/pacframework/core/i18n/models.py`
  - [NEW] `src/pacframework/core/i18n/__init__.py`
- [ ] **Component: Data & Schema**
  - [NEW] `data/schemas/i18n.schema.json`
  - [NEW] `data/i18n/i18n_manifest.json`
  - [NEW] `data/i18n/en/...` (all domain files)
  - [NEW] `data/i18n/de/...` (all domain files)
  - [NEW] `data/i18n/es/...` (all domain files)
  - [NEW] `data/i18n/ja/...` (all domain files)
  - [MODIFY] `data/items.json`
  - [MODIFY] `data/scenes/*.json`
  - [MODIFY] `dialogue/main_story.ink`
- [ ] **Component: Framework & UI Integration**
  - [MODIFY] `src/pacframework/narrative/ink_runner.py`
  - [MODIFY] `src/pacframework/presentation/ui/inventory_ui.py`
  - [MODIFY] `src/pacframework/presentation/ui/dialog_box_ui.py`
  - [MODIFY] `src/pacframework/presentation/ui/menu_ui.py`
  - [MODIFY] `src/pacframework/presentation/views/pac_gameplay_view.py`

#### Test Code Changes (New & Modified Tests)
- [ ] **Unit & Integration Tests**
  - [NEW] `tests/functional/core/i18n/test_localization_manager.py`
  - [NEW] `tests/functional/narrative/test_ink_i18n_resolution.py`
- [ ] **Compliance Tests**
  - [NEW] `tests/compliance/i18n/test_i18n_parity.py`

### 3. Execution Log / Notes
[Developer/Agent notes on any unexpected behavior, technical hurdles, or insights gained during coding]

---

## III. QA (Validation & Quality Gate)

### 1. Automated Verification
- [ ] **Ruff Format & Lint:** `poetry run python -m ruff check src/ tests/`
- [ ] **Pyright:** `poetry run python -m pyright src/`
- [ ] **Pytest Execution:** `poetry run python -m pytest tests/ -v`
- [ ] **Full QA Suite:** `poetry run python run_qa.py`

### 2. Compliance Check
- [ ] Layer boundaries are respected (i18n module is in core layer, decoupled from rendering).
- [ ] Test coverage meets the framework's threshold requirements (>= 90%).
- [ ] 100% key parity across `en`, `de`, `es`, and `ja`.

### 3. Test & Verification Output
```bash
# Terminal output will be pasted here upon task execution
```

---

## IV. Post-Implementation & Archiving
- [ ] Zip the conversation log folder to `TASK-068-logs.zip` and place it in the same directory as this file.
- [ ] Update the `Execution Logs Archive` link in the metadata section of this document.
- [ ] Commit the completed task markdown file and the zipped logs archive to version control.
