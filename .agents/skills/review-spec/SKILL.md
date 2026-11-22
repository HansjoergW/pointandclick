---
name: review-spec
description: Interactively review, refine, and stress-test a specification document against domain terminology and edge cases, validating concise wording, constraint tables, and status/tested rules before features move to DEFINED. Trigger when the user mentions "review spec", "prüfe spezifikation", "refine spec", or "review specification".
---

# Review Specification Skill

This skill guides an interactive refinement and quality-check session for a specification document under `docs/product/specs/`.

> [!IMPORTANT]
> **Strict Language Directive:** All agent interactions, thought processes, questions, and specifications MUST be conducted strictly in **English**, regardless of whether the user prompts in German or English. Never mirror the prompt language to German.

---

## 1. Objectives

1. **Ubiquitous Language Compliance:** Check that all domain concepts align strictly with `docs/domain/glossary.md` and `docs/domain/domain_rules.md`.
2. **Concise, Fluff-Free Phrasing:** Ensure descriptions are technical, precise, and avoid filler or rambling explanations.
3. **Constraint Completeness & Independence:**
   - Verify that constraints capture verifiable edge cases and business rules.
   - Confirm that constraints are formatted as clean markdown tables with `<FeatureID>-C-<Seq:000>` IDs.
4. **Traceability & Integrity Check:**
   - If moving a feature to `IMPLEMENTED`, ensure `tested: true` is set and a corresponding `@pytest.mark.feature(...)` exists in `tests/`.
   - If feature is in design, confirm status is `DEFINED` and `tested: false`.

---

## 2. Review Checklist

When reviewing a target spec document:
- [ ] **Context Alignment:** Is the scope well-bounded? Is out-of-scope demarcated?
- [ ] **Feature Atomicity:** Does each `### F-<ContextID>-<Seq>` describe a single cohesive feature?
- [ ] **Constraint Table:** Are constraints clear, atomic, and formatted as a Markdown table?
- [ ] **Content Hashing:** Do Feature `- **Hash:** \`<hash>\`` and Constraint table `Hash` column values match the actual normalized text computed by `python -m tools.ase_compliance.governance.spec.hasher`?
- [ ] **Direct References:** Do all links in `References:` resolve to valid `#` anchors in the document's `# References` section or real project paths?
- [ ] **Automated Test Validation:** Run `poetry run pytest -m spec_compliance`.
