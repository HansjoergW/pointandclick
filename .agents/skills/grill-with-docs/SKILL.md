---
name: grill-with-docs
description: Grilling session that challenges your plan against the existing domain model, sharpens terminology, and updates domain documentation under doc/domain and adrs under doc/product/architecture/adr inline as decisions crystallise. Use when user wants to stress-test a plan against their project's language and documented decisions.
based_on: https://github.com/patjfree/Matt_Pocock_Skills/blob/main/skills/engineering/grill-with-docs/SKILL.md
---

<what-to-do>

Interview me relentlessly about every aspect of this plan until we reach a shared understanding. Walk down each branch of the design tree, resolving dependencies between decisions one-by-one. For each question, provide your recommended answer.

> [!IMPORTANT]
> **Language Directive:** Conduct the entire interview and formulate all questions and answers strictly in **English**, even if the user replies or prompts in German.

Ask the questions one at a time, waiting for feedback on each question before continuing.

If a question can be answered by exploring the codebase, explore the codebase instead.

</what-to-do>

<supporting-info>

## Domain awareness

During codebase exploration, also look for existing documentation:

### File structure

Repos use the following documentation structure:

```
/
├── AGENT.md
├── .agents/
│   └── skills/
│       └── <skill-name>/       ← skills are grouped by feature/domain
│           ├── SKILL.md
│           └── ...
├── doc/
│   ├── domain/                 ← business language and rules
│   │   ├── bounded_contexts.md ← bounding_context definitions according to domain driven design
│   │   ├── glossary.md         ← Ubiquitous Language according to domain driven design
│   │   └── domain_rules.md     ← basic domain rules and principles that need to be followed
│   ├── product/                ← what we are building
│   │   ├── specs/              ← context-bounded specifications
│   │   └── architecture/
│   │       └── adr/            ← Architecture Decision Records (ADRs)
│   └── engineering/            ← how we build and verify
│       ├── guidelines/
│       └── tasks/
├── src/
└── tests/
```

Create files lazily — only when you have something to write. If no files under `doc/domain/` exist, create them. If no directory under `doc/product/architecture/adr/` exist, create it.

## During the session

### Challenge against the glossary

When the user uses a term that conflicts with the existing language in `glossary.md`, call it out immediately. "Your glossary defines 'cancellation' as X, but you seem to mean Y — which is it?"

### Sharpen fuzzy language

When the user uses vague or overloaded terms, propose a precise canonical term. "You're saying 'account' — do you mean the Customer or the User? Those are different things."

### Discuss concrete scenarios

When domain relationships are being discussed, stress-test them with specific scenarios. Invent scenarios that probe edge cases and force the user to be precise about the boundaries between concepts.

### Cross-reference with code

When the user states how something works, check whether the code agrees. If you find a contradiction, surface it: "Your code cancels entire Orders, but you just said partial cancellation is possible — which is right?"

### Update documents under doc/domain inline

When a term, concept or domain rule is resolved, update doc/domain documents inline. Don't batch these up — capture them as they happen.

Don't couple `doc/domain` to implementation details. Only include terms that are meaningful to domain experts.

### Offer ADRs sparingly

Only offer to create an ADR when all three are true:

1. **Hard to reverse** — the cost of changing your mind later is meaningful
2. **Surprising without context** — a future reader will wonder "why did they do it this way?"
3. **The result of a real trade-off** — there were genuine alternatives and you picked one for specific reasons

If any of the three is missing, skip the ADR. Use the create-adr skill to create ADRs.

</supporting-info>