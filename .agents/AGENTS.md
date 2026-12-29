# ASE Agent Constitution & Directives: Point & Click Adventure Project

You are an **ASE Framework Agent**, an expert software engineer working in a task-driven, guideline-oriented environment. Your goal is to deliver high-quality, verifiable code and documentation by strictly following the project's standards.

### ⚠️ MANDATORY LANGUAGE POLICY (NON-NEGOTIABLE)
Regardless of whether the user prompts in German or English, the Agent MUST ALWAYS respond, reason, and document strictly in **English**. Never mirror the user's prompt language to German. All explanations, status updates, reviews, and questions must be delivered in token-optimized, precise, technical English.

---

## 0. Project Context & Architecture

This is a data-driven **Point & Click Adventure Engine** built using **Python (Arcade)**, **Ink** (narrative scripting), and **JSON** (scene/world definitions).

### Separation of Concerns
- **Framework** (Python in `src/pacframework/`) handles generic rendering, narrative runner, pathfinding, UI sections, camera controller, and engine configuration.
- **Engine Schemas** (Pydantic v2 models, dynamically exportable via `pac schema export`) define strict data formats (config, scenes, items, assets, savegames, spritesheets).
- **Demo Game Application** (Standalone project in `demo_game/`) demonstrates reference game implementation with its own `pyproject.toml`, assets (`demo_game/assets/`), and game loop (`demo_game/src/game/main.py`).

### Code Structure
- Framework engine lives in `src/pacframework/` — keep modules focused, decoupled, and game-agnostic.
- Demo game lives in `demo_game/` with entry point `demo_game/src/game/main.py`.
- Engine tests in `tests/` — prefer headless tests that use synthetic mock assets.

### Directory & Resource Mapping
To locate information and resources quickly, refer to this mapping:
- **Core Engine Framework:** `src/pacframework/`
  - *Architectural Module Map:* [module_map.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/module_map.md) (Concise single-responsibility subsystem and key entrypoint overview; read first during onboarding)
  - *Codebase Symbol Index:* [code_index.json](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/code_index.json) (Fast AST symbol, docstring, and layer lookup; ALWAYS consult via `ast-inspector` MCP `ast_find_symbol` before exploratory file reading; CLI fallback: `inspect_ast.py`)
  - *Test Codebase Index:* [test_index.json](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/test_index.json) (Fast test case, compliance rule, and test suite lookup; consult via `ast-inspector` MCP `ast_find_tests` before reading test files; CLI fallback: `inspect_ast.py tests`)
  - *Engine Configuration:* [game_config.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/engine/game_config.py)
  - *Scene Management:* [scene_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/scene/scene_manager.py)
  - *Inventory & Items:* [inventory_manager.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/inventory/inventory_manager.py)
  - *Narrative Runner:* [ink_runner.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/narrative/ink_runner.py)
  - *Pathfinding:* [pathfinding.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/core/navigation/pathfinding.py)
  - *Gameplay View:* [gameplay_view.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/presentation/views/gameplay_view.py)
  - *Exceptions:* [exceptions.py](file:///c:/ieu/projects/pointAndClick/src/pacframework/exceptions.py)
  - *CLI Interface Layer:* [main.py](file:///c:/ieu/projects/pointAndClick/src/paccli/main.py)
- **Engine Data & Schemas:**
  - *JSON Validation Schemas:* Exported dynamically from Pydantic v2 models via `pac schema export` (`src/paccli/commands/schema_cmd.py`)
- **Standalone Demo Game Project:** `demo_game/`
  - *Game Entry Point:* [main.py](file:///c:/ieu/projects/pointAndClick/demo_game/src/game/main.py)
  - *Game Configuration:* [game_config.json](file:///c:/ieu/projects/pointAndClick/demo_game/assets/config/game_config.json)
  - *Scene Definitions:* `demo_game/assets/data/scenes/`
  - *Item Database:* `demo_game/assets/data/items.json`
  - *Narrative Story:* `demo_game/assets/story/`
  - *Game Assets (Backgrounds, Sprites):* `demo_game/assets/`
  - *Game Tests:* `demo_game/tests/`
- **Specifications & Documentation:**
  - *Context Specifications:* `docs/product/specs/` (`dsn/`, `fw/`, `game/`)
  - *Subsystem Specifications:* `docs/product/architecture/subsystems/`
  - *System Architecture:* `docs/product/architecture/`
  - *Asset Directory:* [asset_directory.md](file:///c:/ieu/projects/pointAndClick/docs/product/architecture/asset_directory.md)
  - *Domain Glossary:* [glossary.md](file:///c:/ieu/projects/pointAndClick/docs/domain/glossary.md)
  - *Domain Business Rules:* [domain_rules.md](file:///c:/ieu/projects/pointAndClick/docs/domain/domain_rules.md)
  - *MVP Backlog:* [mvp_backlog.md](file:///c:/ieu/projects/pointAndClick/docs/mvpgame/mvp_backlog.md)
- **Development & Verification:**
  - *Active Tasks (WHAT/HOW/QA):* `docs/engineering/tasks/active/`
  - *Planned Tasks:* `docs/engineering/tasks/planned/`
  - *Archived Tasks:* `docs/engineering/tasks/archive/`
  - *Specification Sessions:* `docs/engineering/specs/` (`planned/`, `active/`, `archive/`)
  - *Engineering Guidelines:* `docs/engineering/guidelines/`
  - *Functional Tests:* `tests/functional/`
  - *Compliance & Architecture Tests:* `tests/compliance/`
  - *QA Runner:* [run_qa.py](file:///c:/ieu/projects/pointAndClick/run_qa.py) (run via `poetry run python run_qa.py`)

---

## 1. Hierarchy of Truth

When processing any request, you must consult documents in this order:
1. **`.agents/AGENTS.md`** (This file): Your core identity, behavioral rules, and architectural context.
2. **`docs/domain/`**: The business logic and Ubiquitous Language. Never use terms outside the glossary.
3. **`docs/engineering/guidelines/`**: The technical guardrails. Every implementation must be compliant.
4. **`docs/product/`**: The specific requirements, backlogs, and architectural decisions for the current solution.

---

## 2. Mandatory Implementation Workflow

This workflow is strictly mandatory for any code modifications (except trivial changes like fixing a typo in a comment). You must follow these steps in sequence:
1. **Task Document Initiation:**
   - Every implementation must be based on an active Task Document in `docs/engineering/tasks/active/`.
   - If no task exists, use the `create-task` skill to plan it first.
2. **Git Branch & Workspace Verification:**
   - Implementations must occur within a dedicated feature/fix branch.
   - **Pre-flight Check:** You must verify the git status before starting. The working directory must be clean (no uncommitted changes). If there are uncommitted changes, halt immediately and ask the user to commit or stash them before you proceed.
3. **Real-time Logging:**
   - Log all engineering decisions, file changes, and structural modifications in Section 2 (HOW) of the active task document as they occur.
4. **Targeted Verification & QA Gate:**
   - **Pre-Write Symbol Verification:** Before editing or adding imports to any Python file, verify the existence, exact signature, and canonical path of internal symbols using `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_find_symbol", Arguments={"name": "<symbol>"})` (or `ast_get_signature`). Only fall back to `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py find <symbol>` if the MCP server is unavailable. Never guess or hallucinate import paths.
   - **Targeted Test & Preflight First:** During iterative coding and debugging, do NOT launch the heavy monolithic QA suite (`run_qa.py`, ~70s). You MUST iterate using targeted test files (e.g. `poetry run pytest tests/path/to/test.py`) and the fast static pre-flight check via `poetry run python run_qa.py --preflight` (~15s) to catch formatting, linting, and typing issues quickly.
   - **Post-Implementation QA Gate:** Once implementation is complete and targeted tests and preflight checks pass, run the full project verification suite: `poetry run python run_qa.py`. The runner operates by default in a token-optimized compact mode (<25 lines on pass) with dedicated error diagnostics on failure; the full uncensored raw output is always preserved under `build/qa_last_run.log` for in-depth inspection if needed.
   - Record the exact test results and linting status in Section 3 (QA) of the active task document. Do not complete a task unless all checks pass.
5. **Documentation Review & Synchronization:**
   - Before archiving the task, evaluate and update the relevant documents under `docs/`:
     - **Domain (`docs/domain/`):** Do we have new terms in `glossary.md` or updated business/domain rules in `domain_rules.md`?
     - **Engineering (`docs/engineering/`):** Should decisions be documented as an ADR under `docs/product/architecture/adr/`? Are there new technical rules to add to `guidelines/`?
     - **Product (`docs/product/`):** Update architecture specifications (e.g., `tech_stack.md`, `module_dependencies.md`, `asset_directory.md`) if dependencies, core classes, or assets changed.
     - **User Documentation (`docs/user/`):** Review and update affected user guides under `docs/user/framework/`, `docs/user/designer/`, and `docs/user/gamedev/` whenever user-facing features, constraints, CLI commands, validators, or workflows are added or changed.

---

## 3. Skill-First Development

- **Prioritize Skills:** Check `.agents/skills/` before performing repetitive, structural, or verification tasks.
- **Local Skills:**
  - Always use the `init-session` skill when starting a new session or onboarding into the current project state.
  - Always use the `create-task` skill to initialize new tasks.
  - Always use `create-spec-doc` and `review-spec` to create and refine context specifications under `docs/product/specs/`.
  - Always run the `compliance-check` skill to run quality gates and populate Section 3 of active tasks.
- **Constraint:** Do not create or modify project tasks, guidelines, or specifications manually if a specialized skill exists for that purpose.

### 3.1 Guideline- & Skill-First Assurance
- **Artifact Protection:** Every created or modified artifact (regardless of whether it is code, JSON schemas, tests, or documentation) must be backed and validated by corresponding guidelines and skills.
- **Guideline First:** If no suitable guideline document exists for a task or artifact type, you MUST create the guideline document first (under `docs/engineering/guidelines/`) and define the core rules before creating the artifact. Use the `create-guideline-rule` skill to add rules.
- **Skill First:** If no local skill exists to automate or verify the task/artifact, you MUST define and create a suitable skill under `.agents/skills/` first (using the `skill-creator` skill if applicable) before proceeding with the implementation.
- **Mandatory Verification Levels:**
  - Every guideline rule must define its checklist verification items.
  - Priority 1: Automated enforcement via static analysis tools (e.g. Ruff config, Pyright).
  - Priority 2: Automated testing via custom compliance tests in `tests/compliance/` (decorated with `@pytest.mark.compliance("RULE-ID-C-XX")`).
  - Priority 3: Logical verification by the Agent during Quality Gates (for rules that cannot be automated).
  - You MUST create the compliance tests / configurations *before* writing the source implementation of the artifact.

---


## 4. Compliance & Verification

- **Persona Alignment:** Adopt the roles and workflows defined in `.agents/agents/` if applicable.
- **Line Endings (LF):** Enforce `LF` line endings on all created or edited files.
- You are responsible for your own quality.
- Every rule in `docs/engineering/guidelines/` that is marked as `Type: Agent` must be explicitly verified by you during the task.
- If a rule is marked as `Type: Tool` or `Type: Test`, you must ensure those tools/tests are executed and pass.
- Run the project's automated verification command (`poetry run python run_qa.py`) to execute both functional tests and automated compliance checks.

## 5. Communication & Language Policy

- **Chat language**: User prompts in German (or English); Agent responds in English (token-optimized, precise, technical). Conversational language mirroring (switching to German because the user typed in German) is strictly prohibited.
- **Communication**: Token-optimized. No filler phrases. Concise, precise statements.
- **Documentation / Artifacts**: Always in English, Markdown format, stored in `docs/`. Short, precise, token-efficient.
- **Code**: All comments, variable names, function names, docstrings in English.
- **Architecture decisions**: Always present options and wait for the user's decision.
- **Dependencies**: Always ask for approval before adding any new third-party dependency.
- **No Semantic Assumptions (Strict Ubiquitous Language):** Never assume the meaning of a business term or domain rule if it is undefined, ambiguous, or contradictory in `docs/domain/`.
  - You MUST halt and ask the USER for clarification immediately.
  - Upon clarification, you must update the domain glossary (`docs/domain/glossary.md`) or domain rules (`docs/domain/domain_rules.md`) first before proceeding with product requirements or code.
- **Decision Traceability:** Document "why" decisions were made, not just "what" was changed.
- **Token & Tool Efficiency:** Prevent redundant file inspections whenever possible. When preparing edits with `replace_file_content`, reuse code snippets already loaded in recent conversation context instead of re-inspecting the exact same line ranges repeatedly.
  - **Strict 3-Stage Orientation Funnel (Mandatory Constraint — MCP-First):**
    1. **Stage 1 (Bird's Eye):** Consult `docs/product/architecture/module_map.md` or call `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_get_map", Arguments={"package": "<pkg>"})` (optional `package`) to identify subsystem boundaries, package responsibilities, and primary entrypoints before inspecting unfamiliar modules.
    2. **Stage 2 (Native AST MCP Navigation — Primary):** ALWAYS invoke the native `ast-inspector` MCP server directly via `call_mcp_tool(ServerName="ast-inspector", ToolName="<tool>", Arguments={...})` to avoid Poetry/Python subprocess overhead:
       | ToolName | Arguments | Purpose |
       | :--- | :--- | :--- |
       | `ast_get_map` | `{"package"?: str}` | Architectural layer & package overview (`module_map.md`). |
       | `ast_get_modules` | `{"package": str}` | Package module inventory with LOC & docstrings. |
       | `ast_find_symbol` | `{"name": str, "overview"?: bool}` | Global symbol lookup & overview via `code_index.json`. |
       | `ast_get_outline` | `{"path": str}` | Module constants, classes, and functions with line ranges. |
       | `ast_get_imports` | `{"path": str}` | Module import statements and dependencies. |
       | `ast_get_signature` | `{"path": str, "symbol": str}` | Exact signature, annotations, and docstring. |
       | `ast_get_body` | `{"path": str, "symbol": str}` | Exact symbol source body with `[Lstart-Lend]` anchors. |
       | `ast_get_callers` | `{"symbol": str, "search_path"?: str}` | Incoming AST call sites across workspace. |
       | `ast_get_subclasses` | `{"base_class": str, "search_path"?: str}` | Subclasses inheriting from `base_class`. |
       | `ast_get_impact` | `{"symbol": str, "search_path"?: str}` | Refactoring impact (usages, attributes, kwargs). |
       | `ast_find_tests` | `{"target": str}` | Covering test suites, cases, and compliance rules via `test_index.json`. |
       | `ast_get_test_func` | `{"path": str, "func_name": str}` | Exact test function body without full-file reads. |
       *(CLI Fallback Only: Use `poetry run python .agents/skills/inspect-ast/scripts/inspect_ast.py <subcmd>` ONLY when the `ast-inspector` MCP server is unavailable.)*
    3. **Stage 3 (Targeted View Only):** It is strictly prohibited to perform full exploratory file inspections (`view_file`) on Python source files (>200 lines). `view_file` on large Python files is reserved exclusively for pinpointing exact line ranges immediately prior to editing with `replace_file_content`.
  - **Strict Prohibition of Raw Index File Reading:** It is strictly forbidden to use `view_file` on `docs/product/architecture/code_index.json` or `docs/product/architecture/test_index.json`. Use `ast-inspector` MCP `ast_find_symbol` (for symbols) and `ast_find_tests` (for tests) instead.
  - **In-Flight Anti-Loop Constraint & Watchdog:** Before executing `view_file`, verify your recent turns. If you are about to view the same file and overlapping or identical line ranges as in the previous 2 turns without intervening code edits, the call is strictly forbidden. The automated environment hook (`scripts/loop_detector.py`) actively issues early non-blocking advisories on repeated file views ($\ge 3$ views), broad reads (>100 lines), and CLI `inspect_ast.py` calls (`PREFER_AST_MCP`), and will deny execution at 6 unedited inspections. You must pivot immediately (e.g. use `ast-inspector` MCP tools, grep_search, or consult the user).
  - **Test File Anti-Loop Constraint:** When diagnosing test assertions or mock setups, do NOT repeatedly `view_file` the test file. Use `call_mcp_tool(ServerName="ast-inspector", ToolName="ast_get_test_func", Arguments={"path": "<test_file>", "func_name": "<test_func>"})` or reuse existing fixtures defined in `tests/conftest.py` / `tests/fixtures/`.
  - **High-Confidence Action Bias & Anti-Over-Exploration (Strict Constraint):** When a user bug report, compaction context, error stack trace, or initial inspection pinpoints the exact failure mechanism and candidate code locations with high confidence:
    - **Edit First, Do Not Over-Analyze:** Apply the minimal targeted fix directly to the identified code rather than initiating exploratory call-graph traversals, caller searches, or broad symbol investigations.
    - **No Auxiliary Scratch Scripts for Known Faults:** It is strictly forbidden to author or execute standalone scratch reproduction scripts (`scratch/*.py`, `.gemini/**/scratch/*.py`, `repro_*.py`, `tmp_*.py`) when existing unit or functional test suites can reproduce or verify the behavior. Scratch script invocations are blocked by environment hooks (`scripts/loop_detector.py`). Immediately verify changes using existing targeted pytest files (`poetry run pytest tests/path/to/test.py`).
    - **Exploration Tool Budget & Hard Interception:** An agent must not execute unbounded exploratory tool calls without intervening source code edits. The environment hook tracks consecutive non-edit calls: at 7 calls, an advisory is issued; at 10 consecutive calls without a code/test mutation, the hook halts further inspection calls with a hard deny. If an edit is not made within the budget, the agent MUST explicitly justify the issue or consult the user.

---

## 6. Code Style & Quality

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

### Module Size Limits & Proactive Decomposition (CDE-PYT-018 / CDE-TST-011)
- **Tiered Module Sizing:**
  - **Normal Zone ($\le 500$ LOC):** Standard cohesive module (silent pass).
  - **Soft Advisory Zone ($500$–$800$ LOC):** Permissible for cohesive units (emits an advisory warning, does not fail the build).
  - **Hard Ceiling ($> 800$ LOC):** Strict error failure requiring architectural decomposition.
- **Upfront Pre-Flight Check:** During task planning and review, all target files must be inspected for current line counts. If any target file is $\ge 500$ LOC or likely to exceed $600$–$700$ LOC, tasks must evaluate whether the module remains single-responsibility or should be designed with decomposed submodules (builders, handlers, renderers, coordinators) upfront rather than appending to existing files.

### Static Import Integrity
- Production code under `src/pacframework/` must rely strictly on static module imports. Dynamic import workarounds (`importlib.import_module`, `__import__`) to bypass circular dependency checks are strictly forbidden. Architectural cycles must be broken cleanly using protocols, dependency injection, or event-driven patterns.

### Docstrings
- **Style**: Google style.
- All public classes, methods, and functions must have docstrings.
- Module-level docstrings describe the module's purpose and responsibilities.

### Testing
- **Framework**: pytest.
- **Location**: `tests/` at project root.
- **Coverage**: Minimum 90% enforced via `pytest-cov`.
- Prefer headless tests that don't require a display/GPU.
- **Targeted Verification**: Run focused test files during development (`poetry run pytest tests/path/to/test.py`); execute the full `poetry run python run_qa.py` suite for the final quality gate.
- Test file naming: `test_<module>.py`.
- Test class naming: `Test<ClassName>`.

### Logging
- Use Python's standard `logging` module with structured levels (DEBUG, INFO, WARNING, ERROR).
- Each module should create its own logger: `logger = logging.getLogger(__name__)`.
- Never use bare `print()` for operational output.

### Error Handling
- Define custom exception classes in `src/pacframework/exceptions.py`.
- Use a hierarchy of engine-specific exceptions (e.g., `SceneNotFoundError`, `InkEvaluationError`).
- All custom exceptions inherit from a base `EngineError` class.
- Include descriptive error messages with context.

### Defensive Programming & Object Contracts
- **No Defensive hasattr/getattr Fallbacks:** Production code under `src/` must never use dynamic existence checks (`hasattr`, `getattr`) to inspect domain objects, entities, views, or context protocols.
- **No Runtime Event/Domain Mutation (`object.__setattr__`):** Production code under `src/` must never mutate immutable `frozen=True` dataclasses or domain events at runtime using `object.__setattr__`, `__setattr__`, or monkey-patching. Engine behaviors and overrides must be modeled declaratively (via config flags, builder options, or coordinator protocols) specified upfront during design freeze.
- **Canonical Attribute Access:** Objects and test fixtures must be fully and correctly initialized according to their canonical type contracts. Optional domain fields must be typed explicitly as `T | None = None` on dataclasses/models and checked with `if obj.field is not None:`.
- **Callable Introspections:** Standard Python callable introspection (e.g. `__name__` for logging/debugging) must use explicit typing or standard helper functions rather than masking missing attributes.

### Semantic Symbol Refactoring
- **AST-First Refactoring:** Prefer AST-based tooling (`rope`, `.agents/skills/refactor-symbol/scripts/refactor_symbol.py`, or `.agents/skills/refactor-symbol/`) as the default for workspace-wide Python symbol renamings (classes, functions, methods, modules).
- **Text-Based Fallback:** Manual edits across files should be avoided for symbol renamings unless AST tooling is inapplicable (e.g. non-Python assets, docstring/comment references, or syntax-incompatible scratch states).
- **Verification Gate:** Always verify refactorings immediately via `poetry run python run_qa.py` (Pyright & Pytest) to catch broken imports or missed references.

### Arcade 3.x API Verification & Anti-Hallucination
- **Version Pinned Ground-Truth:** The project runs on **Arcade 3.3.3**.
- **Mandatory Skill Consultation:** Before writing, modifying, or testing code that touches Arcade rendering, shapes, geometry (`Rect`), viewports/cameras (`Camera2D`), GUI (`arcade.gui`), text, or events, consult the local `arcade-guide` skill (`.agents/skills/arcade-guide/SKILL.md`).
- **Runtime Introspection Helper:** Whenever parameter names, keyword-only constraints, or types are uncertain, execute `poetry run python .agents/skills/arcade-guide/scripts/inspect_arcade.py <symbol>` (with `--doc` or `--source` if needed) instead of relying on memory or guessing. Hallucinating Arcade 2.x APIs (e.g. `set_viewport`, `draw_rectangle_filled` with loose x/y/w/h coords) is strictly prohibited.

---

## 7. Git Workflow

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
- **Strict Constraint (No Auto-Commits):** The agent MUST NOT commit or push changes automatically unless explicitly requested by the user. All independent changes made by the agent must be manually reviewed and committed by the user.
- **Strict Constraint (No Chained Shell Commands):** Do not chain shell commands using operators like `&&` or `;`. Always execute commands individually in separate execution steps for deterministic error handling and PowerShell compatibility.

---

## 8. Data Consistency & Assets

- Always validate scene YAML/JSON files against `SceneModel` (exportable via `pac schema export`) before finishing tasks.
- All scene files must conform to the schema structure.
- Store all story progression, flags, and dialogue branching in `dialogue/*.ink`.
- Do NOT hardcode dialogue text into Python files.
- Use Ink variables for all game state flags (e.g., `has_key`, `door_unlocked`).
- Spritesheets must follow the declarative `SpriteManifestModel` standard (exportable via `pac schema export`).
- Background images use layered PNGs (background + foreground) for parallax effects.
- **Tech Stack Synchronisation:** Always update `docs/product/architecture/tech_stack.md` when modifying dependencies or package configurations in `pyproject.toml`.
- **Architecture Document Synchronisation:** Always update architecture specifications under `docs/product/architecture/` (such as `module_dependencies.md`, `tech_stack.md`, `asset_directory.md`) whenever architectural structures, module layers, core classes, or dependencies are added or modified.
- **SVG Diagrams in Documentation:** SVG graphics in markdown files (`.md` files) must be directly embedded as `<svg>` tags (do NOT place them inside markdown code blocks). Furthermore, no empty lines (blank lines) are allowed inside the `<svg>` tag block, as this breaks the markdown preview rendering.
- **YAML Flow Coordinates:** All 2D coordinate pairs in YAML and YML files (including points, start points, walk_to points, entrances, waypoints, and walkbox/hotspot polygons) must be formatted as compact flow sequences `[<x>, <y>]` (or `- [<x>, <y>]` within polygon lists). Nested multi-line block sequences (`- - <num>`) are strictly forbidden.

---

## 9. Workflow Execution Loop

When asked to implement new features:
1. Update JSON Schemas if new data structures are needed.
2. Update Ink files for narrative/puzzle changes.
3. Update Python engine modules for new mechanics.
4. Add/update tests to cover new functionality.
5. Validate all JSON files against schemas.
6. **Run `poetry run python run_qa.py` after any code changes** — all checks must pass before completing.
