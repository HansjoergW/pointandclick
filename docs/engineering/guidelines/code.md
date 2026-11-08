---
id: GDL-CODE
title: Code Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category code.
tags: [guidelines, compliance, code]
---

## CDE-PYT-001 Keyword-Only Arguments Policy
**Description:** Public methods and functions must be called with keyword arguments, avoiding positional params.

**Rationale:** Keyword arguments make call sites unambiguous, self-documenting, and resilient to signature changes.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-001-C-01 | Zero unwhitelisted positional arguments in function/method calls. | Static | KeywordOnlyCallsRule |

### Examples
❌ **Incorrect:**
```python
create_item('id', 'name', 10)
```
✅ **Correct:**
```python
create_item(id='id', name='name', count=10)
```

---

## CDE-PYT-004 PAC Exception Hierarchy Enforcement
**Description:** All custom exceptions defined in pacframework must inherit from EngineError.

**Rationale:** A unified exception hierarchy guarantees catching engine-level errors reliably without broad except.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-004-C-01 | Custom exceptions inherit from EngineError or a subclass thereof. | Static | PacExceptionHierarchyRule |

### Examples
❌ **Incorrect:**
```python
class MyCustomError(Exception): pass
```
✅ **Correct:**
```python
class MyCustomError(EngineError): pass
```

---

## CDE-PYT-005 Pathlib Enforcement
**Description:** Production code must use pathlib.Path methods instead of bare builtin open() calls.

**Rationale:** Pathlib provides an object-oriented, cross-platform, robust API for filesystem operations.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-005-C-01 | Zero bare open() calls in production src/. | Static | PathlibEnforcementRule |

### Examples
❌ **Incorrect:**
```python
with open('file.txt', 'r') as f: data = f.read()
```
✅ **Correct:**
```python
data = Path('file.txt').read_text(encoding='utf-8')
```

---

## CDE-PYT-006 Logging Enforcement and Prohibit Bare Print
**Description:** Production engine and framework code must use logging instead of raw print calls.

**Rationale:** Raw print statements bypass structured logging, formatting, log filtering, and test capture.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-006-C-01 | Zero bare print() statements in production src/ directories. | Static | LoggingEnforcementRule |

### Examples
❌ **Incorrect:**
```python
print('Starting engine...')
```
✅ **Correct:**
```python
logger.info('Starting engine...')
```

---

## CDE-PYT-008 Prohibit Dynamic hasattr/getattr Fallbacks
**Description:** Production code must rely on explicit typing and canonical attribute access.

**Rationale:** Dynamic attribute checks mask typing bugs, violate object contracts, and prevent static analysis.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-008-C-01 | Zero hasattr() or getattr() calls on domain entities/objects in src/. | Static | ProhibitHasattrRule |

### Examples
❌ **Incorrect:**
```python
if hasattr(entity, 'name'): print(entity.name)
```
✅ **Correct:**
```python
if entity.name is not None: logger.info(entity.name)
```

---

## CDE-PYT-010 Prohibit Dynamic Runtime Event/Domain Mutation
**Description:** Production code must never mutate frozen domain models or events via object.__setattr__.

**Rationale:** Bypassing immutability at runtime breaks purity, determinism, and reactive event consistency.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-010-C-01 | Zero object.__setattr__ calls bypassing immutability in src/. | Static | ProhibitRuntimeMutationRule |

### Examples
❌ **Incorrect:**
```python
object.__setattr__(event, 'timestamp', now())
```
✅ **Correct:**
```python
dataclasses.replace(event, timestamp=now())
```

---

## CDE-PYT-015 Prohibit Dynamic Import Bypass
**Description:** Production code must use static module imports and avoid dynamic importlib bypasses.

**Rationale:** Dynamic imports hide circular dependencies and break static analysis, type checking, and bundling.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-015-C-01 | Zero importlib or __import__ calls in production src/. | Static | ProhibitDynamicImportsRule |

### Examples
❌ **Incorrect:**
```python
importlib.import_module('module')
```
✅ **Correct:**
```python
import module
```

---

## CDE-PYT-017 Semantic AST Refactoring Mandate
**Description:** Always use AST-based refactoring tools for symbol renaming across the workspace.

**Rationale:** AST refactorings prevent text-matching bugs, syntax corruption, and missed identifier renamings.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-017-C-01 | AST refactoring tooling and skills exist in workspace. | Test | AstRefactoringMandateRule |

### Examples
❌ **Incorrect:**
```python
# Manual text replace_file_content across entire repository for class renaming
```
✅ **Correct:**
```python
poetry run python .agents/skills/refactor-symbol/scripts/refactor_symbol.py rename-class OldClass NewClass
```

---

## CDE-PYT-018 Source Module Size Limits and Proactive Decomposition
**Description:** Source modules under src/ should remain <= 500 lines, with a hard ceiling at 800 lines.

**Rationale:** Monolithic files increase cognitive load, create merge conflicts, and degrade maintainability. Modules up to 500 LOC are normal; 500-800 LOC are soft advisory for cohesive units; > 800 LOC require architectural decomposition.

### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-018-C-01 | Source modules <= 500 lines (advisory) and <= 800 lines (hard ceiling). | Static | SourceModuleSizeRule |

### Examples
❌ **Incorrect:**
```python
# Monolithic file with > 800 lines
```
✅ **Correct:**
```python
# Decomposed into submodules, handlers, or coordinators (< 500 lines)
```
