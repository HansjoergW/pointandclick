---
id: GDL-CODE
title: Code Guidelines
type: guideline
status: active
description: Automatically generated compliance guidelines for category code.
tags: [guidelines, compliance, code]
---

## Built-in Framework Rules

### CDE-PYT-001 Keyword-Only Arguments Policy
**Description:** Public methods and functions must be called with keyword arguments, avoiding positional params.

**Rationale:** Keyword arguments make call sites unambiguous, self-documenting, and resilient to signature changes.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-001-C-01 | Zero unwhitelisted positional arguments in function/method calls. | Static | KeywordOnlyCallsRule |

#### Examples
❌ **Incorrect:**
```python
create_item('id', 'name', 10)
```
✅ **Correct:**
```python
create_item(id='id', name='name', count=10)
```

---

### CDE-PYT-003 Exception Handling and Logging
**Description:** Broad except blocks must either log the error, re-raise, or perform meaningful handling.

**Rationale:** Silent or unlogged broad exceptions swallow critical system faults.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-003-C-02 | Broad exception handlers must log or re-raise. | Static | BroadExceptionLoggingRule |

#### Examples
❌ **Incorrect:**
```python
except Exception:
    pass
```
✅ **Correct:**
```python
except Exception:
    logger.exception('Failed operation')
    raise
```

---

### CDE-PYT-004 Python Packaging and Dependency Hygiene
**Description:** Verify pyproject.toml, poetry.lock presence, and absence of legacy requirements.txt.

**Rationale:** Standardizing on Poetry avoids fragmented dependency specifications and non-deterministic builds.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-004-C-01 | pyproject.toml contains valid [tool.poetry] or [project] section. | Static | PackagingHygieneRule |
| CDE-PYT-004-C-02 | poetry.lock exists in repository root for reproducible builds. | Static | PackagingHygieneRule |
| CDE-PYT-004-C-03 | requirements.txt is absent from repository root. | Static | PackagingHygieneRule |

#### Examples
❌ **Incorrect:**
```python
requirements.txt in root without lock file
```
✅ **Correct:**
```python
pyproject.toml with poetry.lock
```

---

### CDE-PYT-005 Pathlib Enforcement
**Description:** Production code must use pathlib.Path methods instead of bare builtin open() calls.

**Rationale:** Pathlib provides an object-oriented, cross-platform, robust API for filesystem operations.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-005-C-01 | Zero bare open() calls in production src/. | Static | PathlibEnforcementRule |

#### Examples
❌ **Incorrect:**
```python
with open('file.txt', 'r') as f: data = f.read()
```
✅ **Correct:**
```python
data = Path('file.txt').read_text(encoding='utf-8')
```

---

### CDE-PYT-006 Logging Enforcement and Prohibit Bare Print
**Description:** Production engine and framework code must use logging instead of raw print calls.

**Rationale:** Raw print statements bypass structured logging, formatting, log filtering, and test capture.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-006-C-01 | Zero bare print() statements in production src/ directories. | Static | LoggingEnforcementRule |

#### Examples
❌ **Incorrect:**
```python
print('Starting engine...')
```
✅ **Correct:**
```python
logger.info('Starting engine...')
```

---

### CDE-PYT-008 Prohibit Dynamic hasattr/getattr Fallbacks
**Description:** Production code must rely on explicit typing and canonical attribute access.

**Rationale:** Dynamic attribute checks mask typing bugs, violate object contracts, and prevent static analysis.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-008-C-01 | Zero hasattr() or getattr() calls on domain entities/objects in src/. | Static | ProhibitHasattrRule |

#### Examples
❌ **Incorrect:**
```python
if hasattr(entity, 'name'): print(entity.name)
```
✅ **Correct:**
```python
if entity.name is not None: logger.info(entity.name)
```

---

### CDE-PYT-009 No Backwards Compatibility Shims or Legacy Aliases
**Description:** Verify no backwards compatibility shims, untyped context handlers, or hasattr/getattr calls exist.

**Rationale:** Cleanly deprecate and remove legacy shims without retaining defensive fallback code.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-009-C-01 | Zero backwards compatibility shims or legacy aliases. | Static | LegacyShimsAndUntypedHandlersRule |
| CDE-PYT-009-C-02 | Zero defensive hasattr/getattr calls in production code. | Static | LegacyShimsAndUntypedHandlersRule |
| CDE-PYT-009-C-03 | Zero untyped Any or false optionality on context handlers/protocols. | Static | LegacyShimsAndUntypedHandlersRule |

#### Examples
❌ **Incorrect:**
```python
OldName = NewName
hasattr(item, 'x')
```
✅ **Correct:**
```python
Use canonical naming and protocol contracts directly.
```

---

### CDE-PYT-010 Prohibit Dynamic Runtime Event/Domain Mutation
**Description:** Production code must never mutate frozen domain models or events via object.__setattr__.

**Rationale:** Bypassing immutability at runtime breaks purity, determinism, and reactive event consistency.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-010-C-01 | Zero object.__setattr__ calls bypassing immutability in src/. | Static | ProhibitRuntimeMutationRule |

#### Examples
❌ **Incorrect:**
```python
object.__setattr__(event, 'timestamp', now())
```
✅ **Correct:**
```python
dataclasses.replace(event, timestamp=now())
```

---

### CDE-PYT-013 Abstract Input Collections in Signatures
**Description:** Public function and method input parameters should accept Sequence/Mapping/AbstractSet rather than list/dict/set.

**Rationale:** Accepting Sequence or Mapping prevents accidental caller mutation and widens API compatibility.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-013-C-01 | Public API input parameters prefer abstract collection protocols over concrete mutable types. | Static | AbstractInputCollectionsRule |

#### Examples
❌ **Incorrect:**
```python
def process(*, items: list[str]) -> None: ...
```
✅ **Correct:**
```python
def process(*, items: Sequence[str]) -> None: ...
```

---

### CDE-PYT-015 Prohibit Dynamic Import Bypass
**Description:** Production code must use static module imports and avoid dynamic importlib bypasses.

**Rationale:** Dynamic imports hide circular dependencies and break static analysis, type checking, and bundling.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-015-C-01 | Zero importlib or __import__ calls in production src/. | Static | ProhibitDynamicImportsRule |

#### Examples
❌ **Incorrect:**
```python
importlib.import_module('module')
```
✅ **Correct:**
```python
import module
```

---

### CDE-PYT-016 Boolean Predicate Naming Policy
**Description:** Public boolean fields on classes use predicate prefixes like is_, has_, can_.

**Rationale:** Standard boolean prefixes make truth-value state self-evident in models and conditions.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-016-C-01 | Public boolean fields use predicate prefix or established flag name. | Static | BooleanPredicateNamingRule |

#### Examples
❌ **Incorrect:**
```python
door_open: bool = True
```
✅ **Correct:**
```python
is_open: bool = True
```

---

### CDE-PYT-017 Semantic AST Refactoring Mandate
**Description:** Always use AST-based refactoring tools for symbol renaming across the workspace.

**Rationale:** AST refactorings prevent text-matching bugs, syntax corruption, and missed identifier renamings.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-017-C-01 | AST refactoring tooling and skills exist in workspace. | Test | AstRefactoringMandateRule |

#### Examples
❌ **Incorrect:**
```python
# Manual text replace_file_content across entire repository for class renaming
```
✅ **Correct:**
```python
poetry run python .agents/skills/refactor-symbol/scripts/refactor_symbol.py rename-class OldClass NewClass
```

---

### CDE-PYT-018 Source Module Size Limits and Proactive Decomposition
**Description:** Source modules under src/ should remain <= 500 lines, with a hard ceiling at 800 lines.

**Rationale:** Monolithic files increase cognitive load, create merge conflicts, and degrade maintainability. Modules up to 500 LOC are normal; 500-800 LOC are soft advisory for cohesive units; > 800 LOC require architectural decomposition.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-018-C-01 | Source modules <= 500 lines (advisory) and <= 800 lines (hard ceiling). | Static | SourceModuleSizeRule |

#### Examples
❌ **Incorrect:**
```python
# Monolithic file with > 800 lines
```
✅ **Correct:**
```python
# Decomposed into submodules, handlers, or coordinators (< 500 lines)
```

---

### CDE-PYT-020 Tooling Configuration Compliance
**Description:** Verify tool configurations in pyproject.toml against engineering guidelines.

**Rationale:** Guarantees that static analysis, linters, and formatting remain strictly configured across branches.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-020-C-01 | Ruff lint configuration enforces mandatory rules without shadowed ignores. | Static | ToolingConfigComplianceRule |
| CDE-PYT-020-C-02 | Ruff format configuration adheres to 120 line length and double quotes. | Static | ToolingConfigComplianceRule |
| CDE-PYT-020-C-03 | Pyright configuration is defined with extraPaths and dev dependency. | Static | ToolingConfigComplianceRule |
| CDE-PYT-006-C-06 | Ruff complexity rules and metrics thresholds configured (McCabe <= 12, max-args = 0). | Static | ToolingConfigComplianceRule |

#### Examples
❌ **Incorrect:**
```python
pyproject.toml with missing PLR rules or relaxed complexity limits
```
✅ **Correct:**
```python
pyproject.toml with strictly enforced McCabe and Ruff metrics rules
```

---

### CDE-PYT-021 UI Method Decomposition by Concern
**Description:** UI and view methods must stay decomposed by concern and within statement/branch complexity bounds.

**Rationale:** Monolithic UI redraw or event handlers degrade readability and trigger Ruff PLR0912/PLR0915.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-021-C-01 | UI methods do not exceed configured statement or branch complexity limits. | Static | UiMethodDecompositionRule |

#### Examples
❌ **Incorrect:**
```python
def on_draw(self): # 75 statements handling background, entities, and HUD inline
```
✅ **Correct:**
```python
def on_draw(self): self._draw_background(); self._draw_entities(); self._draw_hud()
```

---

### CDE-PYT-022 Explicit LF Line Endings in File Writers
**Description:** Require explicit newline='\n' on Path.write_text() and text-mode open() write calls in tools/, scripts/, and .agents/.

**Rationale:** Prevents Windows os.linesep (CRLF) diffs and git warnings from repository file generators (graduated from LL-IMP-024).

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| CDE-PYT-022-C-01 | Path.write_text() calls explicitly pass newline='\n'. | Static | ExplicitLfLineEndingRule |
| CDE-PYT-022-C-02 | Text-mode open() write/append calls explicitly pass newline='\n' (or '' for CSV). | Static | ExplicitLfLineEndingRule |

#### Examples
❌ **Incorrect:**
```python
path.write_text(content, encoding="utf-8")
```
✅ **Correct:**
```python
path.write_text(content, encoding="utf-8", newline="\n")
```

---

## Project-Specific Rules

### P-CDE-PYT-002 PAC Exception Hierarchy Enforcement
**Description:** All custom exceptions defined in pacframework must inherit from EngineError.

**Rationale:** A unified exception hierarchy guarantees catching engine-level errors reliably without broad except.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-PYT-002-C-01 | Custom exceptions inherit from EngineError or a subclass thereof. | Static | PacExceptionHierarchyRule |

#### Examples
❌ **Incorrect:**
```python
class MyCustomError(Exception): pass
```
✅ **Correct:**
```python
class MyCustomError(EngineError): pass
```

---

### P-CDE-PYT-007 Geometric and Positional Parameter Encapsulation
**Description:** Functions must encapsulate coordinate and dimension pairs into Point and Dimension value objects.

**Rationale:** Loose pairs lead to parameter confusion and violate ubiquitous language domain modeling.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-PYT-007-C-01 | Zero loose (x, y) or (width, height) coordinate pairs on public functions. | Static | ParameterEncapsulationRule |

#### Examples
❌ **Incorrect:**
```python
def draw_box(x: float, y: float, width: float, height: float): ...
```
✅ **Correct:**
```python
def draw_box(position: Point, size: Dimension): ...
```

---

### P-CDE-PYT-017 Anti-Scratch Script Execution and Repository Hygiene
**Description:** Standalone scratch reproduction scripts (scratch/*.py, repro_*.py, tmp_*.py) are strictly forbidden in the repository; apply targeted fixes directly and verify via existing pytest suites.

**Rationale:** Ad-hoc scratch scripts derail debugging, introduce shell quoting issues, and duplicate existing pytest fixtures; runtime blocking is enforced by scripts/loop_detector.py.

#### Checklist
| ID | Description | Type | Reference |
| :--- | :--- | :--- | :--- |
| P-CDE-PYT-017-C-01 | No committed Python scratch scripts (scratch/*.py, repro_*.py, tmp_*.py) exist in the workspace (runtime execution is additionally blocked by scripts/loop_detector.py). | Static | AntiScratchRepositoryHygieneRule |

#### Examples
❌ **Incorrect:**
```python
poetry run python scratch/repro_scene_bug.py
```
✅ **Correct:**
```python
poetry run pytest tests/functional/unit/pacframework/core/json/test_loader.py -v
```
