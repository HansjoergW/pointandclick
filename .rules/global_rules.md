# Global Agent Rules

## 1. Language Policy (CRITICAL)
- **Chat/Interaction:** German (Deutsch).
- **All Technical Artifacts:** English (English).
- This includes: Code, Documentation, Commit Messages, Tasks, PRDs, Diagrams, and Concepts.
- **NEVER** create an artifact in German unless explicitly requested for a specific localized exception.

## 2. Framework Adherence
- Follow the ASE (Agentic Software Engineering) Blueprint.
- Every task must result in a verifiable artifact.
- Maintain traceability (Vision -> Task -> Code).

## 3. Guideline & Compliance Workflow
- Before implementing any new feature or refactoring:
  1. If new design rules or standards are introduced, you **MUST** create or update a guideline file under `docs/engineering/guidelines/` using the `create-guideline-rule` skill first.
  2. Every rule in the guidelines of `Type: Test` or `Type: Tool` **MUST** have a corresponding automated check (e.g. Ruff rule or Pytest in `tests/compliance/`).
  3. No task can be finished (`COMPLETED`) unless all compliance tests are written, integrated into `run_qa.py`, and pass.

## 4. Command Execution Guidelines (Tooling & Permissions)
- **No Command Chaining:** **NEVER** chain terminal commands using `&&`, `;`, or pipe operators in a single shell command tool call. Always execute them as separate, individual tool calls. This ensures the Antigravity sandbox can auto-approve commands based on prefix permissions (e.g. `git`, `poetry`, `Remove-Item`) without prompting the user.

## 5. Session Initialization Routine
- Upon starting a new session, the Agent **MUST** read:
  1. `/.agents/AGENTS.md`
  2. `/.rules/*.md`
