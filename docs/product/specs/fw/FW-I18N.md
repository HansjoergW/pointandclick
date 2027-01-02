---
id: SPEC-FW-I18N
context_id: FW-I18N
title: "Framework Internationalization, Localization & Catalog Validation"
type: specification
status: ACTIVE
description: "Defines localization manifests and domain-partitioned YAML/JSON translation catalogs, hierarchical translation key fallback resolution, runtime language switching with listeners, and automated translation parity validation."
last_updated: 2027-01-02
tags: [specification, framework, i18n, localization, translations, validation]
related_specs:
  - SPEC-FW-ENGINE-BOOTSTRAP
  - SPEC-FW-TESTING
---

# SPEC-FW-I18N: Framework Internationalization, Localization & Catalog Validation

## Context

### Scope & Boundaries
- **In Scope:** Localization manifest and language metadata models (`I18nManifest`, `LanguageInfo`), recursive YAML/JSON translation catalog loading and dot-notation flattening (`LocalizationManager`), hierarchical fallback resolution (`t()`), runtime language switching with observer callbacks, and automated key parity validation helpers (`pacframework.testing.validators_i18n`).
- **Out of Scope:** Declarative engine configuration loading (`SPEC-FW-ENGINE-BOOTSTRAP`), UI widget rendering and layout refresh mechanics, and Ink narrative script authoring.

### Narrative Story
> **As a** game developer shipping a multilingual point-and-click adventure on `pacframework`,
> **I want to** organize localized strings in modular YAML/JSON catalogs with automatic fallback to a default language, switch languages live at runtime, and validate 100% key parity in automated tests,
> **So that** players can change languages seamlessly without missing text crashes and translation regressions are caught in CI.

### Related Specifications
- [SPEC-FW-ENGINE-BOOTSTRAP](./FW-ENGINE-BOOTSTRAP.md) — Supplies `I18nConfig` settings (`default_language`, `fallback_language`, `i18n_dir`) and universal YAML/JSON loading (`load_data_file`).
- [SPEC-FW-TESTING](./FW-TESTING.md) — Defines extended i18n hard validators (`F-FW-TESTING-003`) and hygiene advisories (`F-FW-TESTING-004`).

---

## Features

### F-FW-I18N-001: Localization Manifest & Domain-Partitioned Catalogs
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `41f42`

`LocalizationManager` loads supported language metadata from an `i18n_manifest` file and recursively merges domain-partitioned YAML and JSON translation catalogs per language.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-I18N-001-C-001` | Loads `I18nManifest` (`default_language` and `languages: list[LanguageInfo]` with `code`, `name`, `english_name`) from `i18n_manifest.yaml`, `i18n_manifest.yml`, or `i18n_manifest.json` under `i18n_dir`, falling back to the constructor `default_language` (`"en"`) if no manifest exists. | `IMPLEMENTED` | `true` | `9b3f8` |
| `F-FW-I18N-001-C-002` | Recursively loads all `.yaml`, `.yml`, and `.json` files under `<i18n_dir>/<lang_code>/` in deterministic sorted path order. | `IMPLEMENTED` | `true` | `98b8b` |
| `F-FW-I18N-001-C-003` | Nested translation dictionaries are flattened into dot-separated keys (e.g., `ui.inventory.title`), and leaf objects containing a string `"text"` field resolve directly to that `"text"` value. | `IMPLEMENTED` | `true` | `9339a` |
| `F-FW-I18N-001-C-004` | `get_available_languages()` returns a copy of all supported `LanguageInfo` entries declared in the loaded manifest. | `IMPLEMENTED` | `true` | `8f43c` |
| `F-FW-I18N-001-C-005` | Localization keys follow the canonical type-first dot-separated taxonomy defined in `DR-008` (`hotspot.<scene_id>.<hotspot_id>.<field>`, `dialogue.<scene_id>.<knot_id>.<line_id>` or `dialogue.common.<id>`, `item.<item_id>.<field>`, `scene.<scene_id>.<field>`, `ui.<section>.<key>`). | `DEFINED` | `false` | `faf5c` |

---

### F-FW-I18N-002: Translation Key Resolution & Hierarchical Fallbacks
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `841cf`

Translation lookups resolve strings deterministically through a multi-tier fallback chain so missing translations never crash gameplay.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-I18N-002-C-001` | `LocalizationManager.t(key=..., default=...)` resolves keys in strict precedence: (1) active language catalog, (2) default language catalog, (3) explicit `default` parameter if provided, and (4) the original `key` string itself. | `IMPLEMENTED` | `true` | `a8ac4` |
| `F-FW-I18N-002-C-002` | Calling `t(key="")` returns `""` directly without failing or triggering fallback lookup. | `IMPLEMENTED` | `true` | `e5ebb` |
| `F-FW-I18N-002-C-003` | `I18nConfig.fallback_language` configures the fallback language catalog queried when a key is absent from the active language catalog. | `IMPLEMENTED` | `true` | `3eb12` |

---

### F-FW-I18N-003: Runtime Language Switching & Change Listeners
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `2c2a2`

Active languages can be switched dynamically at runtime with observer notifications so HUD, dialogs, and scene labels refresh immediately.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-I18N-003-C-001` | `set_language(lang_code=..., notify=True)` updates `current_language`, loads the target language catalog (reusing cached default strings when `lang_code == default_language`), and invokes registered listeners when `notify=True`. | `IMPLEMENTED` | `true` | `37394` |
| `F-FW-I18N-003-C-002` | `add_language_changed_listener(listener=...)` registers deduplicated callbacks taking the new language code, and `remove_language_changed_listener(listener=...)` unregisters them. | `IMPLEMENTED` | `true` | `37cdb` |
| `F-FW-I18N-003-C-003` | Exceptions raised inside an individual language change listener are logged and isolated so remaining listeners still receive the notification. | `IMPLEMENTED` | `true` | `8c6bf` |

---

### F-FW-I18N-004: Automated Translation Completeness & Parity Validation
- **Status:** IMPLEMENTED
- **Tested:** true
- **Hash:** `5e578`

Framework testing utilities verify that all target language catalogs maintain 100% key parity with the default language catalog.

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-FW-I18N-004-C-001` | `validate_i18n_parity(i18n_dir=..., default_language=...)` resolves target languages from `i18n_manifest.{yaml,yml,json}` when present, or by scanning non-hidden subdirectories of `i18n_dir`. | `IMPLEMENTED` | `true` | `9babf` |
| `F-FW-I18N-004-C-002` | Validation raises `FileNotFoundError` when `i18n_dir`, the default language directory, or a target language directory is missing, and raises `ValueError` if the default language catalog is empty. | `IMPLEMENTED` | `true` | `b2849` |
| `F-FW-I18N-004-C-003` | Any missing or extra translation keys in a target language relative to the default language raise `AssertionError` reporting the exact sorted key names. | `IMPLEMENTED` | `true` | `b9bbc` |

---

## References

### Ref: Implementation Modules
- `src/pacframework/core/i18n/models.py`
- `src/pacframework/core/i18n/localization_manager.py`
- `src/pacframework/testing/validators_i18n.py`
