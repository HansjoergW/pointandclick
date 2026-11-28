---
id: SPEC-[CONTEXT_ID]
context_id: [CONTEXT_ID]
title: "[Specification Title]"
type: specification
status: DRAFT
description: "[Concise 1-2 sentence description of the specification scope and purpose]"
last_updated: YYYY-MM-DD
tags: [specification, [domain_tag]]
related_specs:
  - SPEC-[OTHER_CONTEXT_ID]
---

# SPEC-[CONTEXT_ID]: [Specification Title]

## Context

### Scope & Boundaries
- **In Scope:** [Define clearly what functionality and technical components belong to this context]
- **Out of Scope:** [Define boundary demarcations and which neighboring contexts handle adjacent concerns]

### Narrative Story
> [Optional User Story or System Story framing the primary workflow]
> **As a** [role/component],
> **I want to** [action/workflow],
> **So that** [benefit/outcome].

### E2E Use Cases
- [Optional links to concrete E2E Use Cases in docs/product/usecases/<context>/, e.g. [UC-DSN-001](../../usecases/dsn/UC-DSN-001-*.md)]

### Related Specifications
- [SPEC-[OTHER_CONTEXT_ID]](./[OTHER_CONTEXT_ID].md) — [Concise note on dependency or interaction]

---

## Features

### F-[CONTEXT_ID]-001: [Feature Title]
- **Status:** DRAFT | DEFINED | IMPLEMENTED
- **Tested:** false | true
- **Hash:** `[hash]`
- **References:** [Optional links to items in References section, e.g. [Ref: Diagram 01](#ref-diagram-01)]

[Concise, fluff-free technical description of the feature. Maximum 3-4 sentences detailing what the system or user interface does.]

#### Constraints
| Constraint ID | Description | Status | Tested | Hash |
| :--- | :--- | :--- | :--- | :--- |
| `F-[CONTEXT_ID]-001-C-001` | [Precise, unambiguous operational or technical constraint.] | `DRAFT` | `false` | `[hash]` |
| `F-[CONTEXT_ID]-001-C-002` | [Additional precise constraint.] | `DRAFT` | `false` | `[hash]` |

---

## References

### Ref: Diagram 01
- [Link or embedded diagram / mockup / ADR reference]
