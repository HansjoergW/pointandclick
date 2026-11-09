import json
import os
import re

with open("tools/ase_compliance/docs/guidelines_source_matrix.json", "r", encoding="utf-8") as f:
    matrix = json.load(f)

rule_implementations = {}

for root_dir in ["tools/ase_compliance/builtin_rules", "rules/compliance"]:
    for root, dirs, files in os.walk(root_dir):
        for file in files:
            if file.endswith(".py"):
                path = os.path.join(root, file).replace("\\", "/")
                with open(path, "r", encoding="utf-8") as src:
                    content = src.read()
                    matches = re.findall(r'id=["\']([A-Z0-9-]+)["\']', content)
                    for m in matches:
                        rule_implementations[m] = path

tool_rules = {
    "CDE-PYT-002": "Tooling: Pyright (Type Checking in pyproject.toml) + Ruff",
    "CDE-PYT-005": "Tooling / Git: Conventional Commits policy enforced via git hooks / commit template",
    "CDE-PYT-006": "Tooling: Ruff complexity & metrics limits in pyproject.toml (PLR0912, PLR0915)",
    "CDE-TST-005": "Tooling / QA: pytest-cov (>90% threshold in pyproject.toml / run_qa.py)",
    "CDE-TST-009": "Tooling: Pyright type checking across test files in pyproject.toml",
    "CDE-TST-010": "Built-in / Test Layout: tests/tools/ and tests/agent_skills/ directory structure",
    "CDE-TST-013": "Built-in / Test Layout: root test directory whitelist in run_qa.py / pyproject.toml",
}

audit_results = []
for item in matrix:
    r_id = item["rule_id"]
    title = item["title"]
    old_file = os.path.basename(item["file"])

    if r_id in rule_implementations:
        loc = rule_implementations[r_id]
        category = "Built-in Rule" if "builtin_rules" in loc else "Project-Specific Rule"
        audit_results.append({
            "rule_id": r_id,
            "title": title,
            "status": "MIGRATED_ASE_COMPLIANCE",
            "location": loc,
            "type": category,
            "source_guideline": old_file
        })
    elif r_id in tool_rules:
        audit_results.append({
            "rule_id": r_id,
            "title": title,
            "status": "ENFORCED_VIA_TOOLING",
            "location": tool_rules[r_id],
            "type": "Static Analysis / Tool Config",
            "source_guideline": old_file
        })
    else:
        audit_results.append({
            "rule_id": r_id,
            "title": title,
            "status": "LEGACY_PYTEST",
            "location": "tests/compliance/" + old_file.replace("_guideline.md", ".py"),
            "type": "Active Pytest Suite",
            "source_guideline": old_file
        })

print(f"Total historical rules audited: {len(audit_results)}")
migrated = [r for r in audit_results if r["status"] == "MIGRATED_ASE_COMPLIANCE"]
tooling = [r for r in audit_results if r["status"] == "ENFORCED_VIA_TOOLING"]
legacy = [r for r in audit_results if r["status"] == "LEGACY_PYTEST"]
print(f"Migrated into ase-compliance: {len(migrated)}")
print(f"Enforced via Ruff/Pyright/Poetry Tooling: {len(tooling)}")
print(f"Active in tests/compliance/: {len(legacy)}")

with open("tools/ase_compliance/docs/audit_report.json", "w", encoding="utf-8") as out:
    json.dump(audit_results, out, indent=2)

with open("tools/ase_compliance/docs/traceability_table.md", "w", encoding="utf-8") as out:
    out.write("| Rule ID | Title | Status | Implementation Location | Category / Mechanism | Original Guideline |\n")
    out.write("| :--- | :--- | :--- | :--- | :--- | :--- |\n")
    for r in audit_results:
        out.write(f"| `{r['rule_id']}` | {r['title']} | **{r['status']}** | `{r['location']}` | {r['type']} | `{r['source_guideline']}` |\n")

print("Generated tools/ase_compliance/docs/traceability_table.md")

