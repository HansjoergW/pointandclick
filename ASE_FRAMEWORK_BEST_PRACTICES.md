# ASE Framework — Best Practices & Patterns für „Agent-Coding-First“-Projekte

Dieses Dokument fasst die wichtigsten Best Practices, Architekturmuster und Leitplanken zusammen, die im Rahmen des *Point & Click Adventure Engine*-Projekts erarbeitet und verifiziert wurden. Es dient als Referenz für Entwicklungsvorhaben, die nach den Prinzipien des **Agentic Software Engineering (ASE) Frameworks** umgesetzt werden.

---

## 1. 🛡️ Leitplanken, Verifikation & Quality Gates (Safety & Quality First)

Ein Agent arbeitet autonom, benötigt jedoch **harte, deterministische Grenzen** und schnelle Feedback-Schleifen.

### 1.1 Zentraler `run_qa.py` All-in-One Quality Gate Runner
- **Prinzip:** Ein einziges, reproduzierbares Verifikations-Skript (`poetry run python run_qa.py`), das alle Checks sequenziell ausführt (Formatting, Linting, Typechecking, Test-Suite, Coverage).
- **Format-First & Pre-Fixing:** Unkritische Style- und Import-Probleme werden vor der eigentlichen Prüfung via `ruff format` und `ruff check --fix` automatisch behoben.
- **Fail-Safe Report:** Der Runner bricht bei Fehlern nicht sofort ab, sondern führt alle Prüfungen durch und liefert eine zusammenfassende Status-Matrix.

### 1.2 Phasen-getrennte Testausführung (Functional vs. Compliance Tests)
- **Problem:** Werden funktionale Tests und Compliance-Tests in einem ungetrennten Sammellauf ausgeführt, vermischen sich fachliche Regressionen mit architektonischen Richtlinienprüfungen. Zudem ist der QA-Runner gezwungen, eigene Auswertungslogik (z. B. Coverage-Parsing) vorzuhalten.
- **Best Practice:** Strikte Zweiphasen-Pipeline im QA-Runner:
  1. *Phase 1 (Functional Tests):* Ausführung der Unit-, Integrations- und E2E-Tests unter Erzeugung des Code-Coverage-Reports (`coverage.json`).
  2. *Phase 2 (Compliance Tests):* Ausführung aller Architektur-, Namenskonventions-, AST- und Richtlinien-Prüfungen.
- **Vorteil:** Entwickler und Agenten können gezielt nur funktionale Tests (`pytest tests/functional/`) für TDD ausführen.

### 1.3 Multi-Level Coverage Enforcement als Compliance-Test (`CDE-TST-005`)
- **Problem:** Eine hohe Gesamt-Coverage (>90%) kann verschleiern, dass neu hinzugefügte Module 0% Abdeckung haben. Wird dies als Skriptlogik im Runner geprüft, fehlt die Integration in das Pytest-Reporting.
- **Best Practice:** Validierung von `coverage.json` als formaler `@pytest.mark.compliance`-Test mit zwei Schwellenwerten:
  - **Gesamt-Coverage:** z. B. `> 90%`
  - **Per-Modul-Coverage:** mindestens `80%` für *jede einzelne Quelldatei*.
- **Vorteil:** `run_qa.py` bleibt ein schlanker Orchestrator ohne eigene Test-/Business-Logik.

### 1.4 Explizite Agent Hand-Off Directives
- **Problem:** LLM-Agenten neigen dazu, nach erfolgreichen Tests eigenmächtig Commits zu erstellen, Branches zu mergen oder Tasks vorzeitig zu schließen.
- **Best Practice:** Am Ende der Konsolenausgabe des QA-Runners werden **Agent Hand-Off Directives** im Großbuchstaben-Format ausgegeben:
  ```text
  ========================================================================
    AGENT HAND-OFF DIRECTIVE:
    - DO NOT commit or push changes automatically.
    - DO NOT finalize or archive the task.
    - Present test results and changed files to the user for manual review.
    - Await explicit user confirmation before proceeding.
  ========================================================================
  ```

---

## 2. 📋 Dokumentations- & Task-Lifecycle (Traceability & Long-Term Memory)

Da Agenten ein begrenztes Kontextfenster haben, fungieren standardisierte Dokumente als persistentes Langzeitgedächtnis.

### 2.1 Standardisierte YAML-Frontmatter auf allen Dokumenten (`DOC-GEN-002`)
- **Prinzip:** Jedes Markdown-Dokument unter `docs/` (Requirements, PRDs, ADRs, Guidelines, Domain Glossary) beginnt mit maschinenlesbarem YAML-Frontmatter:
  ```yaml
  ---
  id: REQ-SCN-001
  title: Scene Loading and Transition Management
  type: requirement
  status: approved
  tags: [scene, lifecycle, transition]
  ---
  ```
- **Vorteil:** Ermöglicht semantische Suche, automatisierte Compliance-Prüfungen und extrem token-effizientes Auffinden von Kontext.

### 2.2 Drei-Sektionen-Task-Template mit Mandatory Guardrails
- **Prinzip:** Jedes Task-Dokument folgt einer festen Struktur:
  - **Header:** Mandatory Guardrails Checkliste (Verweis auf Guidelines, QA-Befehle, Verbot von Auto-Commits).
  - **Section I (WHAT):** Vor Implementierungsbeginn eingefrorenes Design, Scope und Akzeptanzkriterien.
  - **Section II (HOW):** Echtzeit-Changelog während der Implementierung (Design-Entscheidungen, geänderte Dateien, Logikbegründungen).
  - **Section III (QA):** Dokumentation der Testergebnisse und QA-Gate-Reports.

### 2.3 Single Active Task & Git Branch Hygiene (`DOC-TSK-001`)
- **Regel:** Es darf sich immer **maximal ein Task** im Ordner `tasks/active/` befinden.
- **Branch-Kopplung:** Bei Code-Änderungen erzwingt ein Compliance-Test, dass der Git-Branch-Name die Task-ID enthält (z. B. `feat/task-091-audio`).

### 2.4 Transkript- und Conversation-Log-Archivierung
- **Prinzip:** Beim Finalisieren eines Tasks (`finalize-task`) wird das Konversationsprotokoll (`transcript.jsonl`) als `TASK-XXX-logs.zip` mit ins Archiv gelegt.
- **Vorteil:** Spätere Agenten können mit Skills wie `query-task-history` historisch nachvollziehen, *wer* (User oder Agent) *warum* eine bestimmte Entscheidung getroffen hat.

---

## 3. 📐 Guideline- & Compliance-First Architektur

Code-Regeln dürfen nicht nur als Freitext existieren, sondern müssen automatisiert prüfbar sein.

### 3.1 Guideline-Klassifizierung & Test-Verlinkung (`Type: Tool / Test / Agent`)
- Jede Regel in den Guidelines definiert ihren Verifikationstyp und die Referenz:
  - **Tool:** Enforced durch Linter/Typechecker (z. B. Ruff, Pyright).
  - **Test:** Enforced durch Pytest-Compliance-Tests (`tests/compliance/`).
  - **Agent:** Manuelle/logische Checkliste für den Agenten vor dem Hand-off.

### 3.2 Compliance-Tests mit Pytest-Markern
- Compliance-Tests sind mit `@pytest.mark.compliance("RULE-ID-C-XX")` annotiert und prüfen z. B. AST-Strukturen, Frontmatter-Vollständigkeit, Layer-Isolierung oder Markdown-SVG-Regeln (`DOC-GEN-001`).

### 3.3 Strict Ubiquitous Language & Anti-Synonym-Regeln
- **Prinzip:** Verbotene Synonyme werden im `glossary.md` explizit als *Forbidden Terms* deklariert (z. B. *Scene* statt *Level/Screen*, *Hotspot* statt *Trigger*).
- Verhindert Begriffsverwirrung zwischen Agent und Domänenexperte.

### 3.4 AI-as-a-Judge & SubAgent Compliance Testing (Evolution von `Type: Agent`)
- **Problem:** Regeln vom Typ `Agent` verlassen sich auf die manuelle Selbstkontrolle des LLMs während des QA-Gates und sind anfällig für oberflächliche Prüfungen oder Vergessen.
- **Best Practice (Multi-Tier Evaluation Architecture):**
  1. *Stufe 1 (Deterministische Vorfilterung):* AST-Extraktion, Code-Scanning oder File-System-Prüfung filtern gezielt den relevanten Kontext vor (spart Tokens, reduziert Latenz und isoliert den Test).
  2. *Stufe 2 (Orchestrierter AI-Judge Call):*
     - **Tier 1 (Antigravity Python SDK):** Ausführung über `google.antigravity` (`Agent`, `LocalAgentConfig`) im isolierten Read-Only Modus (IDE-intern).
     - **Tier 2 (Antigravity CLI Subprocess):** Ausführung über die `agy` CLI (`agy run --non-interactive --prompt ...`), wenn als Binärdatei im Pfad verfügbar.
     - **Tier 3 (Direkte GenAI API):** Direkter REST/SDK-Aufruf via `google-genai` und `GEMINI_API_KEY` für ultraschnelle, formatgetreue JSON-Evaluierungen in CI/CD.
     - **Tier 4 (Deterministische Fallback-Engine):** Lokale AST- & Wortanzahl-Heuristiken für Offline-Entwicklung oder Umgebungen ohne Keys.
  3. *Stufe 3 (Strukturierte JSON Assertion):* Der Judge liefert striktes JSON (`{"compliant": bool, "violations": [...]}`), welches direkt per Pytest-Assert verifiziert wird.
- **Marker:** Semantische LLM-Tests werden mit `@pytest.mark.agent_judge` annotiert, um sie gezielt oder im QA-Lauf ausführen zu können.

---

## 4. ⚙️ Code-, Clean Architecture & Refactoring-Standards

### 4.1 Keyword-Only Parameter Enforcing (`COD-PYT-004`)
- **Regel:** Alle Methoden und Funktionen mit Parametern erzwingen Keyword-Only Arguments via `*` (z. B. `def play_sound(*, sound_id: str, volume: float = 1.0)`).
- **Vorteil für LLMs:** Verhindert Parameter-Vertauschungen bei Funktionsaufrufen durch den Agenten und erhöht die Lesbarkeit im Prompt dramatisch.

### 4.2 AST-First Semantic Refactoring (`ENG-AST-001` via Rope)
- **Problem:** Suchen & Ersetzen per Text/Regex führt bei LLMs in großen Codebases häufig zu fehlerhaften Ersetzungen in Kommentaren, Teilstrings oder falschen Typen.
- **Best Practice:** Symbol-Renamings (Klassen, Funktionen, Module) werden deterministisch über AST-Tooling (`scripts/refactor_symbol.py` auf Basis von `rope`) durchgeführt.

### 4.3 Strikte Trennung von Framework & Demo-Projekt
- **Prinzip:** Der Framework-Kern (`src/pacframework/`) ist 100% spiel-agnostisch. Spielspezifische Logik, Assets und Konfigurationen leben isoliert im `demo_game/`.
- Framework-Tests verwenden ausschließlich synthetische Mock-Assets, wodurch die Testsuite ultraschnell und headless bleibt.

### 4.4 Dual File Format Standard (YAML & JSON)
- Pydantic-basierte Loader unterstützen gleichermaßen JSON (gut für maschinellen Export / Schemas) und YAML (ideal für menschliche Lesbarkeit und LLM-Editing mit minimalem Token-/Syntax-Overhead).

---

## 5. 🤖 Skill-First Workflow-Automatisierung

Wiederkehrende Agenten-Aktivitäten werden nicht frei geraten, sondern in vordefinierte **Skills** (`.agents/skills/`) gekapselt:

| Skill | Funktion & Best Practice |
| :--- | :--- |
| **`init-session`** | Schnelles Onboarding bei neuer Session (liest Architektur, aktive/geplante Tasks, Historie & QA-Befehle). |
| **`create-task` / `review-task`** | Standardisiertes Erstellen und Einfrieren der Spezifikation (WHAT) vor der Code-Änderung. |
| **`implement-task`** | Geführte Implementierung mit TDD, Logging in Section II und QA-Gate. |
| **`compliance-check`** | Gezieltes Ausführen von Compliance-Tests gegen neue Guidelines. |
| **`refactor-symbol`** | AST-gestütztes Refactoring ohne Text-Match-Fehler. |
| **`finalize-task`** | Sauberes Archivieren, Log-Zipping und Status-Aktualisierung. |

---

## 6. 🗺️ Übersicht: ASE Framework Best-Practices Matrix

```
ASE Framework Best Practices
├── 1. Verification & Quality Gates
│   ├── All-in-One QA Runner (`run_qa.py`)
│   ├── Phased Test Execution (Functional vs. Compliance)
│   ├── Multi-Level Coverage Enforcement als Compliance-Test
│   └── Agent Hand-Off Directives
├── 2. Lifecycle & Memory
│   ├── YAML Frontmatter Standard (`DOC-GEN-002`)
│   ├── 3-Section Task Templates mit Guardrails
│   ├── Single Active Task & Branch Hygiene (`DOC-TSK-001`)
│   └── Conversation Log Archiving & Querying
├── 3. Guidelines & Governance
│   ├── Tool / Test / Agent Verification Matrix
│   ├── Compliance Tests (`@pytest.mark.compliance`)
│   └── Strict Ubiquitous Language & Anti-Synonyms
├── 4. Robust Code Design
│   ├── Keyword-Only Argument Enforcing (`*`)
│   ├── AST-First Semantic Refactoring (`rope`)
│   ├── Decoupled Engine vs. Demo Game
│   └── Dual Format Support (YAML & JSON)
└── 5. Skill Ecosystem
    ├── Session Initialization (`init-session`)
    ├── Task Lifecycle Automation (`create-task`, `implement-task`, `finalize-task`)
    └── Refactoring & Compliance Automation
```
