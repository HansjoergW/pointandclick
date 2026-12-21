---
id: GDL-SPEC
title: Spec Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category spec.
tags: [guidelines, compliance, spec]
---

## Built-in Framework Rules

### DOC-SPC-002 Specification Governance & Traceability
**Description:** Verify specification feature/constraint hashes and test marker traceability.

**Rationale:** Keeps architectural specifications and automated tests 100% synchronized.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-SPC-002-C-01 | Specification feature hashes match specification markdown content. | Static | SpecificationDriftRule |
| DOC-SPC-003-C-01 | Implemented specification features have tested: true and valid pytest markers. | Static | SpecificationDriftRule |

#### Examples
❌ **Incorrect:**
```python
Feature marked IMPLEMENTED without test or with stale hash
```
✅ **Correct:**
```python
Features with matching sha hashes and test markers
```

---

### DOC-SPC-006 E2E Use Case Coverage & Hash Traceability
**Description:** Verify e2e_coverage.yaml SSOT hashes, Use Case test links, and report E2E coverage gaps.

**Rationale:** Keeps E2E Use Cases, coverage dispositions, and specification hashes synchronized without drift.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| DOC-SPC-006-C-01 | All Spec IDs and 5-char hashes in e2e_coverage.yaml match docs/product/specs/. | Static | E2ECoverageRule |
| DOC-SPC-006-C-02 | Approved Use Cases have matching @pytest.mark.usecase markers in tests/functional/e2e/. | Static | E2ECoverageRule |

#### Examples
❌ **Incorrect:**
```python
Stale spec hash or orphan @pytest.mark.usecase marker in E2E tests
```
✅ **Correct:**
```python
Hash-verified e2e_coverage.yaml SSOT linked to approved UC documents and E2E markers
```

---

## Project-Specific Rules

### P-DOC-SPC-007 Framework Public Surface Spec Ownership Anti-Drift
**Description:** Every package under src/pacframework/ and src/paccli/ and every [project.scripts] CLI entrypoint must be mapped to a valid FW-* specification or explicitly marked 'internal' in docs/product/specs/fw/surface_ownership.yaml.

**Rationale:** Prevents new user-facing framework packages, pytest plugins, or CLI commands from silently drifting outside docs/product/specs/fw/ without specification ownership.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-DOC-SPC-007-C-01 | Every package under src/pacframework/ and src/paccli/ is declared in surface_ownership.yaml. | Static | FrameworkSurfaceOwnershipRule |
| P-DOC-SPC-007-C-02 | Every surface_ownership.yaml entry maps an existing package to valid FW-* spec IDs or 'internal'. | Static | FrameworkSurfaceOwnershipRule |
| P-DOC-SPC-007-C-03 | Every [project.scripts] entrypoint in pyproject.toml is mapped in surface_ownership.yaml. | Static | FrameworkSurfaceOwnershipRule |

#### Examples
❌ **Incorrect:**
```python
src/pacframework/new_pkg/__init__.py  # unmapped in docs/product/specs/fw/surface_ownership.yaml
```
✅ **Correct:**
```python
src/pacframework/new_pkg: [FW-ENGINE-BOOTSTRAP]  # or 'internal' in surface_ownership.yaml
```

---

### P-DOC-SPC-008 Framework User Documentation Spec Coverage Anti-Drift
**Description:** Every Status: IMPLEMENTED F-FW-* feature in docs/product/specs/fw/FW-*.md must be referenced in docs/user/framework/, and no stale or unimplemented F-FW-* IDs may appear in user documentation.

**Rationale:** Prevents framework user documentation from silently drifting behind newly implemented FW-* specifications or referencing retired/draft feature IDs.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-DOC-SPC-008-C-01 | Every Status: IMPLEMENTED F-FW-* feature in docs/product/specs/fw/FW-*.md is referenced at least once under docs/user/framework/. | Static | FrameworkUserDocCoverageRule |
| P-DOC-SPC-008-C-02 | Every F-FW-* feature ID referenced under docs/user/framework/ resolves to an existing Status: IMPLEMENTED feature in docs/product/specs/fw/FW-*.md. | Static | FrameworkUserDocCoverageRule |

#### Examples
❌ **Incorrect:**
```python
F-FW-AUDIO-004 implemented in FW-AUDIO.md without any reference in docs/user/framework/
```
✅ **Correct:**
```python
| `F-FW-AUDIO-004` | Headless AudioDriver |  # in docs/user/framework/game-developer/...
```

---

### P-DOC-SPC-009 Scene Designer User Documentation Spec Coverage Anti-Drift
**Description:** Every Status: IMPLEMENTED F-DSN-* feature in docs/product/specs/dsn/DSN-*.md must be referenced in docs/user/designer/, and no stale or unimplemented F-DSN-* IDs may appear in user documentation.

**Rationale:** Prevents Scene Designer user documentation from silently drifting behind newly implemented DSN-* specifications or referencing retired/defined/draft feature IDs.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-DOC-SPC-009-C-01 | Every Status: IMPLEMENTED F-DSN-* feature in docs/product/specs/dsn/DSN-*.md is referenced at least once under docs/user/designer/. | Static | DesignerUserDocCoverageRule |
| P-DOC-SPC-009-C-02 | Every F-DSN-* feature ID referenced under docs/user/designer/ resolves to an existing Status: IMPLEMENTED feature in docs/product/specs/dsn/DSN-*.md. | Static | DesignerUserDocCoverageRule |

#### Examples
❌ **Incorrect:**
```python
F-DSN-CANVAS-017 implemented in DSN-CANVAS.md without any reference in docs/user/designer/
```
✅ **Correct:**
```python
| `F-DSN-CANVAS-017` | Static Positional Audio Emitter |  # in docs/user/designer/canvas-and-manipulation.md
```
