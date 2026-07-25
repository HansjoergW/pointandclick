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

## 3. Session Initialization Routine
- Upon starting a new session, the Agent **MUST** read:
  1. `/.agents/AGENTS.md`
  2. `/.rules/*.md`
