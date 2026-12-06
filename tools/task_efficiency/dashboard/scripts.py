"""Client-side JavaScript generator for the Project Health & Task Efficiency dashboard."""

from __future__ import annotations


def get_dashboard_scripts(*, json_payload: str) -> str:
    """Return the embedded JavaScript powering tabs, KPIs, SpecDocs, charts, and task table.

    Args:
        json_payload: Serialized JSON data payload embedded directly into the HTML document.

    Returns:
        JavaScript source string ready for embedding inside a ``<script>`` tag.
    """
    return (
        f"const RAW_DATA = {json_payload};\n"
        + """
        const VALID_TABS = ["overview", "specs", "history", "tasks"];
        const charts = {};
        const specState = { ctx: "ALL", onlyDrift: false, onlyUncovered: false, sortKey: "name", sortAsc: true };
        const taskState = { search: "", status: "ALL", category: "all", type: "ALL", pageSize: "50", page: 1, sortKey: "task_id", sortAsc: false };

        function fmtInt(n) { return (n === null || n === undefined) ? "—" : Number(n).toLocaleString(); }
        function fmtDec(n, d = 1) { return (n === null || n === undefined) ? "—" : Number(n).toFixed(d); }
        function escHtml(s) {
            return String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
        }

        function renderSpecBar(dist) {
            const total = (dist && dist.total) || 0;
            if (!total) return '<div class="spec-bar"></div>';
            const draft = ((dist.draft_defined || 0) / total) * 100;
            const untested = ((dist.implemented_untested || 0) / total) * 100;
            const tested = ((dist.implemented_tested || 0) / total) * 100;
            return `<div class="spec-bar" title="Tested: ${dist.implemented_tested || 0}, Untested: ${dist.implemented_untested || 0}, Draft/Defined: ${dist.draft_defined || 0}">
                <div class="spec-bar-seg" style="width:${tested}%;background:#10b981"></div>
                <div class="spec-bar-seg" style="width:${untested}%;background:#3b82f6"></div>
                <div class="spec-bar-seg" style="width:${draft}%;background:#f59e0b"></div>
            </div>`;
        }

        function renderE2EBar(e2eDist) {
            if (!e2eDist || !e2eDist.total) return '<span class="kpi-subtext">No E2E manifest</span>';
            const total = e2eDist.total;
            const cov = ((e2eDist.covered || 0) / total) * 100;
            const imp = ((e2eDist.implicit || 0) / total) * 100;
            const skip = ((e2eDist.skipped || 0) / total) * 100;
            const uncov = ((e2eDist.partial_uncovered || 0) / total) * 100;
            return `<div class="spec-bar" title="Covered: ${e2eDist.covered || 0}, Implicit: ${e2eDist.implicit || 0}, Skipped: ${e2eDist.skipped || 0}, Uncovered/Partial: ${e2eDist.partial_uncovered || 0}">
                <div class="spec-bar-seg" style="width:${cov}%;background:#10b981"></div>
                <div class="spec-bar-seg" style="width:${imp}%;background:#3b82f6"></div>
                <div class="spec-bar-seg" style="width:${skip}%;background:#64748b"></div>
                <div class="spec-bar-seg" style="width:${uncov}%;background:#f59e0b"></div>
            </div>`;
        }

        function setActiveTab(tabName) {
            const target = VALID_TABS.includes(tabName) ? tabName : "overview";
            document.querySelectorAll(".tab-btn").forEach(btn => {
                const isAct = btn.dataset.tab === target;
                btn.classList.toggle("active", isAct);
                btn.setAttribute("aria-selected", String(isAct));
            });
            document.querySelectorAll(".tab-panel").forEach(p => {
                p.classList.toggle("active", p.id === `tab-${target}`);
            });
            if (window.location.hash !== `#${target}`) {
                history.replaceState(null, "", `#${target}`);
            }
            if (target === "history") {
                renderHistoryCharts();
                Object.values(charts).forEach(c => c && c.resize());
            }
        }

        function computeDelta(recentAvg, overallAvg, lowerIsBetter) {
            if (recentAvg === null || overallAvg === null || overallAvg === 0) return { text: "N/A", cls: "delta-neutral" };
            const diffPct = ((recentAvg - overallAvg) / overallAvg) * 100;
            const sign = diffPct > 0 ? "+" : "";
            const improved = lowerIsBetter ? diffPct <= 0 : diffPct >= 0;
            return { text: `${sign}${diffPct.toFixed(1)}% vs overall`, cls: improved ? "delta-good" : "delta-warn" };
        }

        function renderHeaderAndOverview() {
            const tasks = RAW_DATA.tasks || [];
            const specStats = RAW_DATA.spec_stats || {};
            const proj = RAW_DATA.project_stats || {};
            const cb = proj.codebase || {};
            const tests = proj.tests || {};
            const backlog = proj.backlog || {};
            const ll = proj.lessons_learned || {};

            const docs = specStats.documents || [];
            const totalDriftF = docs.reduce((s, d) => s + ((d.features || {}).drift || 0), 0);
            const totalDriftC = docs.reduce((s, d) => s + ((d.constraints || {}).drift || 0), 0);
            const totalDrift = totalDriftF + totalDriftC;

            document.getElementById("header-timestamp").textContent = RAW_DATA.generated_at || "-";
            const driftPill = document.getElementById("pill-drift");
            driftPill.textContent = `Drift: ${totalDrift}`;
            driftPill.className = `pill ${totalDrift > 0 ? "pill-red" : "pill-green"}`;

            const activeTasks = backlog.active_tasks || [];
            const activePill = document.getElementById("pill-active-task");
            if (activeTasks.length > 0) {
                activePill.textContent = `Active: ${activeTasks.map(t => t.task_id).join(", ")}`;
                activePill.className = "pill pill-blue";
            } else {
                activePill.textContent = "Active: None";
                activePill.className = "pill";
            }

            const escCount = ll.escalate_count || 0;
            const escPill = document.getElementById("pill-escalations");
            escPill.textContent = `Escalations: ${escCount}`;
            escPill.className = `pill ${escCount > 0 ? "pill-amber" : "pill-green"}`;

            // Cluster 1: Codebase & Tests
            document.getElementById("kpi-src-loc").textContent = `${fmtInt(cb.src_total_loc || 0)} LOC`;
            document.getElementById("kpi-codebase-sub").textContent = `${fmtInt(cb.module_count || 0)} source modules`;
            document.getElementById("kpi-fw-dsn").textContent = `${fmtInt(cb.framework_loc || 0)} / ${fmtInt(cb.designer_loc || 0)} / ${fmtInt(cb.tests_loc || 0)}`;
            document.getElementById("kpi-tests-breakdown").textContent = `${fmtInt(tests.total || 0)} (${tests.unit || 0}U / ${tests.compliance || 0}C / ${tests.e2e || 0}E)`;
            document.getElementById("kpi-tools-docs").textContent = `${fmtInt(cb.tools_loc || 0)} LOC / ${fmtInt(cb.docs_files || 0)} md (${fmtInt(cb.docs_loc || 0)} L)`;

            // Cluster 2: Specs & E2E
            const specF = specStats.features || {};
            const specC = specStats.constraints || {};
            const totalF = specF.total || 0;
            const testedF = specF.tested || 0;
            const totalC = specC.total || 0;
            const testedC = specC.tested || 0;
            const e2eCovF = (specF.e2e_covered || 0) + (specF.e2e_implicit || 0);
            document.getElementById("kpi-spec-docs").textContent = `${specStats.spec_docs || docs.length || 0} Docs`;
            document.getElementById("kpi-spec-docs-sub").textContent = `${totalF} Features · ${totalC} Constraints`;
            document.getElementById("kpi-spec-features").textContent = totalF ? `${testedF}/${totalF} (${Math.round(testedF / totalF * 100)}%)` : "0/0";
            document.getElementById("kpi-spec-constraints").textContent = totalC ? `${testedC}/${totalC} (${Math.round(testedC / totalC * 100)}%)` : "0/0";
            document.getElementById("kpi-spec-e2e").textContent = totalF ? `${e2eCovF}/${totalF} (${Math.round(e2eCovF / totalF * 100)}%)` : "0/0";
            const driftEl = document.getElementById("kpi-spec-drift");
            driftEl.textContent = `${totalDriftF} F / ${totalDriftC} C`;
            driftEl.style.color = totalDrift > 0 ? "#fca5a5" : "#6ee7b7";

            // Cluster 3: Delivery & Backlog
            document.getElementById("kpi-total-tasks").textContent = fmtInt(tasks.length);
            document.getElementById("kpi-backlog-active").textContent = activeTasks.length ? activeTasks.map(t => t.task_id).join(", ") : "None";
            document.getElementById("kpi-backlog-planned").textContent = fmtInt((backlog.planned_tasks || []).length);
            document.getElementById("kpi-lessons-escalate").textContent = `${escCount} (${ll.active_count || 0} active)`;

            // Cluster 4: Agent Efficiency (Last 10 vs Overall)
            const avg = (arr, fn) => arr.length ? arr.reduce((s, x) => s + fn(x), 0) / arr.length : null;
            const recent10 = tasks.length >= 2 ? tasks.slice(-10) : [];
            const avgToolsAll = avg(tasks, t => t.total_tools || 0);
            const avgToolsRec = avg(recent10, t => t.total_tools || 0);
            const toolsDelta = computeDelta(avgToolsRec, avgToolsAll, true);
            document.getElementById("kpi-avg-tools").textContent = avgToolsAll !== null ? `${fmtDec(avgToolsAll, 1)} calls` : "-";
            document.getElementById("kpi-avg-tools-delta").innerHTML = `Last 10: <strong>${avgToolsRec !== null ? fmtDec(avgToolsRec, 1) : "N/A"}</strong> <span class="${toolsDelta.cls}">(${toolsDelta.text})</span>`;

            const avgRwAll = avg(tasks, t => t.read_write_ratio || 0);
            const avgRwRec = avg(recent10, t => t.read_write_ratio || 0);
            document.getElementById("kpi-avg-rw").textContent = avgRwAll !== null ? `${fmtDec(avgRwAll, 1)} (L10: ${avgRwRec !== null ? fmtDec(avgRwRec, 1) : "N/A"})` : "-";

            const avgAstAll = avg(tasks, t => t.ast_to_view_ratio || 0);
            const avgAstRec = avg(recent10, t => t.ast_to_view_ratio || 0);
            document.getElementById("kpi-avg-ast").textContent = avgAstAll !== null ? `${fmtDec(avgAstAll * 100, 0)}% (L10: ${avgAstRec !== null ? fmtDec(avgAstRec * 100, 0) + "%" : "N/A"})` : "-";

            const totalNet = tasks.reduce((s, t) => s + (t.net_lines || 0), 0);
            document.getElementById("kpi-total-churn").textContent = `${totalNet >= 0 ? "+" : ""}${fmtInt(totalNet)} lines`;

            // Spec Readiness by Context bars
            const ctxRoot = document.getElementById("overview-context-bars");
            const byCtx = {};
            docs.forEach(d => {
                const ctx = (d.domain || (d.name || "").split("-")[0] || "OTHER").toUpperCase();
                const df = d.features || {};
                const dc = d.constraints || {};
                if (!byCtx[ctx]) byCtx[ctx] = { docs: 0, distF: { total: 0, draft_defined: 0, implemented_untested: 0, implemented_tested: 0 }, drift: 0 };
                byCtx[ctx].docs += 1;
                byCtx[ctx].distF.total += df.total || 0;
                byCtx[ctx].distF.draft_defined += df.draft_defined || 0;
                byCtx[ctx].distF.implemented_untested += df.implemented_untested || 0;
                byCtx[ctx].distF.implemented_tested += df.implemented_tested || 0;
                byCtx[ctx].drift += (df.drift || 0) + (dc.drift || 0);
            });
            ctxRoot.innerHTML = Object.entries(byCtx).map(([ctx, info]) => {
                const pct = info.distF.total ? Math.round((info.distF.implemented_tested / info.distF.total) * 100) : 0;
                return `<div class="context-box">
                    <div class="context-box-head"><span>${escHtml(ctx)} (${info.docs} docs)</span><span>${pct}% tested · Drift ${info.drift}</span></div>
                    ${renderSpecBar(info.distF)}
                </div>`;
            }).join("") || '<span class="kpi-subtext">No specification documents found.</span>';

            // Recent Activity Strip (last 8)
            const recent = tasks.slice(-8).reverse();
            document.getElementById("overview-recent-tbody").innerHTML = recent.map(t => `<tr>
                <td><strong>${escHtml(t.task_id)}</strong></td>
                <td>${escHtml(t.date)}</td>
                <td>${escHtml(t.title)}</td>
                <td><span class="badge badge-${t.category}">${escHtml(t.category)}</span></td>
                <td class="num">${fmtInt(t.total_tools)}</td>
                <td class="num">+${fmtInt(t.lines_added)} / -${fmtInt(t.lines_deleted)}</td>
                <td class="num">${fmtDec(t.read_write_ratio, 1)}</td>
            </tr>`).join("");
        }

        function renderSpecDocsTable() {
            const docs = ((RAW_DATA.spec_stats || {}).documents || []).map(d => {
                const domain = (d.domain || (d.name || "").split("-")[0] || "").toUpperCase();
                const df = d.features || {};
                const dc = d.constraints || {};
                const ef = d.e2e_features || null;
                const ec = d.e2e_constraints || null;
                const pctF = df.total ? (df.implemented_tested || 0) / df.total : 0;
                const pctC = dc.total ? (dc.implemented_tested || 0) / dc.total : 0;
                const e2eF = ef && ef.total ? (((ef.covered || 0) + (ef.implicit || 0)) / ef.total) : -1;
                const e2eC = ec && ec.total ? (((ec.covered || 0) + (ec.implicit || 0)) / ec.total) : -1;
                const uncovF = ef ? (ef.partial_uncovered || 0) : 0;
                const uncovC = ec ? (ec.partial_uncovered || 0) : 0;
                return { ...d, domain, df, dc, ef, ec, pctF, pctC, e2eF, e2eC, hasUncov: (uncovF + uncovC) > 0 };
            });

            const filtered = docs.filter(d => {
                if (specState.ctx !== "ALL" && d.domain !== specState.ctx) return false;
                if (specState.onlyDrift && ((d.df.drift || 0) + (d.dc.drift || 0)) === 0) return false;
                if (specState.onlyUncovered && !d.hasUncov) return false;
                return true;
            });

            const keyMap = { name: d => d.name, total_f: d => d.df.total || 0, drift_f: d => d.df.drift || 0, pct_f: d => d.pctF, e2e_f: d => d.e2eF, total_c: d => d.dc.total || 0, drift_c: d => d.dc.drift || 0, pct_c: d => d.pctC, e2e_c: d => d.e2eC };
            const getter = keyMap[specState.sortKey] || keyMap.name;
            filtered.sort((a, b) => {
                const va = getter(a), vb = getter(b);
                const cmp = typeof va === "string" ? va.localeCompare(vb) : va - vb;
                return specState.sortAsc ? cmp : -cmp;
            });

            document.getElementById("spec-docs-tbody").innerHTML = filtered.map(d => `<tr>
                <td><strong>${escHtml(d.name)}</strong></td>
                <td class="num">${d.df.total || 0}</td>
                <td class="num" style="color:${(d.df.drift || 0) > 0 ? "#fca5a5" : "inherit"}">${d.df.drift || 0}</td>
                <td>${renderSpecBar(d.df)}</td>
                <td>${renderE2EBar(d.ef)}</td>
                <td class="num">${d.dc.total || 0}</td>
                <td class="num" style="color:${(d.dc.drift || 0) > 0 ? "#fca5a5" : "inherit"}">${d.dc.drift || 0}</td>
                <td>${renderSpecBar(d.dc)}</td>
                <td>${renderE2EBar(d.ec)}</td>
            </tr>`).join("");
        }

        function getFilteredHistoryTasks() {
            const cat = document.getElementById("history-category").value;
            const win = document.getElementById("history-window").value;
            let data = (RAW_DATA.tasks || []).filter(t => cat === "all" || t.category === cat);
            if (win !== "all") data = data.slice(-Number(win));
            return data;
        }

        function baseChartOptions(data, extraScales = {}) {
            return {
                responsive: true,
                maintainAspectRatio: false,
                interaction: { mode: "index", intersect: false },
                plugins: {
                    legend: { labels: { color: "#cbd5e1", boxWidth: 12, font: { size: 11 } } },
                    tooltip: {
                        callbacks: {
                            title: items => {
                                if (!items || !items.length) return "";
                                const idx = items[0].dataIndex;
                                const d = data[idx];
                                return d ? `${d.task_id} · ${d.date}\n${d.title}` : "";
                            },
                        },
                    },
                },
                scales: {
                    x: {
                        ticks: { color: "#94a3b8", autoSkip: true, maxTicksLimit: 12, maxRotation: 0, font: { size: 11 } },
                        grid: { color: "rgba(51, 65, 85, 0.4)" },
                    },
                    y: {
                        ticks: { color: "#94a3b8", font: { size: 11 } },
                        grid: { color: "rgba(51, 65, 85, 0.4)" },
                    },
                    ...extraScales,
                },
            };
        }

        function renderHistoryCharts() {
            const data = getFilteredHistoryTasks();
            const labels = data.map(d => (d.date && d.date !== "-") ? d.date : d.task_id);
            document.getElementById("history-range-summary").textContent = `Showing ${data.length} tasks`;
            if (typeof Chart === "undefined") return;
            Object.keys(charts).forEach(k => { if (charts[k]) { charts[k].destroy(); charts[k] = null; } });

            // Chart 1: Codebase Growth & Module Density (dual Y-axis)
            charts.growth = new Chart(document.getElementById("chart-growth"), {
                type: "line",
                data: {
                    labels,
                    datasets: [
                        { label: "Source LOC", data: data.map(d => d.src_lines || null), borderColor: "#38bdf8", backgroundColor: "rgba(56,189,248,0.12)", fill: true, yAxisID: "y", pointRadius: 1.5, spanGaps: true },
                        { label: "Test LOC", data: data.map(d => d.test_lines || null), borderColor: "#10b981", backgroundColor: "rgba(16,185,129,0.08)", fill: true, yAxisID: "y", pointRadius: 1.5, spanGaps: true },
                        { label: "Src Density (LOC/mod)", data: data.map(d => (d.src_avg_loc && d.src_avg_loc > 0) ? d.src_avg_loc : null), borderColor: "#f59e0b", borderDash: [5, 3], yAxisID: "y1", pointRadius: 1.5, spanGaps: true },
                        { label: "Test Density (LOC/mod)", data: data.map(d => (d.test_avg_loc && d.test_avg_loc > 0) ? d.test_avg_loc : null), borderColor: "#a78bfa", borderDash: [3, 3], yAxisID: "y1", pointRadius: 1.5, spanGaps: true },
                    ],
                },
                options: baseChartOptions(data, {
                    y1: { position: "right", ticks: { color: "#f59e0b", font: { size: 11 } }, grid: { drawOnChartArea: false }, title: { display: true, text: "Avg LOC / Module", color: "#f59e0b" } },
                }),
            });

            // Chart 2: Task Effort & Tool Calls
            charts.effort = new Chart(document.getElementById("chart-effort"), {
                type: "bar",
                data: {
                    labels,
                    datasets: [
                        { label: "Total Tools", data: data.map(d => d.total_tools || 0), backgroundColor: "rgba(56, 189, 248, 0.75)" },
                        { label: "Prep Tools", data: data.map(d => d.prep_tools || 0), backgroundColor: "rgba(139, 92, 246, 0.75)" },
                        { label: "Impl Tools", data: data.map(d => d.impl_tools || 0), backgroundColor: "rgba(16, 185, 129, 0.75)" },
                    ],
                },
                options: baseChartOptions(data),
            });

            // Chart 3: Code Churn & Precision (Deleted downward as negative)
            charts.churn = new Chart(document.getElementById("chart-churn"), {
                type: "bar",
                data: {
                    labels,
                    datasets: [
                        { label: "Lines Added (+)", data: data.map(d => Math.abs(d.lines_added || 0)), backgroundColor: "rgba(16, 185, 129, 0.8)" },
                        { label: "Lines Deleted (-)", data: data.map(d => -Math.abs(d.lines_deleted || 0)), backgroundColor: "rgba(239, 68, 68, 0.8)" },
                        { label: "Net Lines", type: "line", data: data.map(d => d.net_lines || 0), borderColor: "#f8fafc", pointRadius: 1.5, borderWidth: 1.5 },
                    ],
                },
                options: baseChartOptions(data, { x: { stacked: true, ticks: { color: "#94a3b8", autoSkip: true, maxTicksLimit: 12, maxRotation: 0 }, grid: { color: "rgba(51,65,85,0.4)" } } }),
            });

            // Chart 4: Guardrails normalized per 100 gross churned lines
            const norm100 = (val, d) => {
                const denom = Math.max((d.lines_added || 0) + (d.lines_deleted || 0), 50);
                return Number((((val || 0) / denom) * 100).toFixed(2));
            };
            charts.guardrails = new Chart(document.getElementById("chart-guardrails"), {
                type: "line",
                data: {
                    labels,
                    datasets: [
                        { label: "Re-Edits / 100 Churn", data: data.map(d => norm100(d.re_edits, d)), borderColor: "#f59e0b", pointRadius: 1.5 },
                        { label: "Failed Cmds / 100 Churn", data: data.map(d => norm100(d.failed_cmds, d)), borderColor: "#ef4444", pointRadius: 1.5 },
                        { label: "Failed Edits / 100 Churn", data: data.map(d => norm100(d.failed_edits, d)), borderColor: "#a78bfa", pointRadius: 1.5 },
                    ],
                },
                options: baseChartOptions(data),
            });

            // Chart 5: Read-to-Write Ratio & Orientation Overhead (independent dual Y-axes)
            charts.ratio = new Chart(document.getElementById("chart-ratio"), {
                type: "line",
                data: {
                    labels,
                    datasets: [
                        { label: "Read:Write Ratio", data: data.map(d => d.read_write_ratio || 0), borderColor: "#38bdf8", yAxisID: "y", pointRadius: 1.5 },
                        { label: "Orientation Calls", data: data.map(d => d.orientation_calls || 0), borderColor: "#f59e0b", yAxisID: "y1", pointRadius: 1.5 },
                    ],
                },
                options: baseChartOptions(data, {
                    y: { ticks: { color: "#38bdf8", font: { size: 11 } }, grid: { color: "rgba(51,65,85,0.4)" }, title: { display: true, text: "Read:Write Ratio", color: "#38bdf8" } },
                    y1: { position: "right", ticks: { color: "#f59e0b", font: { size: 11 } }, grid: { drawOnChartArea: false }, title: { display: true, text: "Orientation Calls", color: "#f59e0b" } },
                }),
            });
        }

        function getAllMergedTasks() {
            const completed = (RAW_DATA.tasks || []).map(t => ({ ...t, status: "COMPLETED" }));
            const backlog = (RAW_DATA.project_stats || {}).backlog || {};
            const mkPending = (item) => ({
                task_id: item.task_id, title: item.title, date: "—", task_type: item.task_type,
                category: item.category, status: item.status,
                total_tools: null, read_write_ratio: null, lines_added: null, lines_deleted: null,
                net_lines: null, re_edits: null, failed_cmds: null, failed_edits: null,
            });
            return [...(backlog.active_tasks || []).map(mkPending), ...(backlog.planned_tasks || []).map(mkPending), ...completed];
        }

        function renderTasksTable() {
            const allRows = getAllMergedTasks();
            const q = taskState.search.trim().toLowerCase();
            const filtered = allRows.filter(r => {
                if (taskState.status !== "ALL" && r.status !== taskState.status) return false;
                if (taskState.category !== "all" && r.category !== taskState.category) return false;
                if (taskState.type !== "ALL" && r.task_type !== taskState.type) return false;
                if (q && !(`${r.task_id} ${r.title}`.toLowerCase().includes(q))) return false;
                return true;
            });

            const key = taskState.sortKey;
            filtered.sort((a, b) => {
                const va = a[key], vb = b[key];
                const aNull = va === null || va === undefined || va === "—";
                const bNull = vb === null || vb === undefined || vb === "—";
                if (aNull && bNull) return 0;
                if (aNull) return 1;
                if (bNull) return -1;
                const cmp = typeof va === "string" ? va.localeCompare(vb, undefined, { numeric: true }) : va - vb;
                return taskState.sortAsc ? cmp : -cmp;
            });

            const total = filtered.length;
            const pageSize = taskState.pageSize === "ALL" ? Math.max(total, 1) : Number(taskState.pageSize);
            const totalPages = Math.max(Math.ceil(total / pageSize), 1);
            taskState.page = Math.min(Math.max(taskState.page, 1), totalPages);
            const start = (taskState.page - 1) * pageSize;
            const pageRows = filtered.slice(start, start + pageSize);

            document.getElementById("tasks-count-label").textContent = `${total} matching tasks (${allRows.length} total)`;
            document.getElementById("tasks-page-info").textContent = total ? `Showing ${start + 1}-${Math.min(start + pageRows.length, total)} of ${total} (Page ${taskState.page}/${totalPages})` : "No matching tasks";
            document.getElementById("tasks-prev-btn").disabled = taskState.page <= 1;
            document.getElementById("tasks-next-btn").disabled = taskState.page >= totalPages;

            document.getElementById("tasks-tbody").innerHTML = pageRows.map(r => `<tr>
                <td><span class="badge badge-${r.status.toLowerCase()}">${escHtml(r.status)}</span></td>
                <td><strong>${escHtml(r.task_id)}</strong></td>
                <td>${escHtml(r.date)}</td>
                <td>${escHtml(r.title)}</td>
                <td>${escHtml(r.task_type)}</td>
                <td class="num">${fmtInt(r.total_tools)}</td>
                <td class="num">${fmtDec(r.read_write_ratio, 1)}</td>
                <td class="num">${fmtInt(r.lines_added)}</td>
                <td class="num">${fmtInt(r.lines_deleted)}</td>
                <td class="num">${fmtInt(r.net_lines)}</td>
                <td class="num">${fmtInt(r.re_edits)}</td>
                <td class="num">${fmtInt(r.failed_cmds)}</td>
                <td class="num">${fmtInt(r.failed_edits)}</td>
            </tr>`).join("");
        }

        function initDashboard() {
            // Populate task_type dropdown dynamically
            const types = Array.from(new Set(getAllMergedTasks().map(t => t.task_type).filter(Boolean))).sort();
            const typeSel = document.getElementById("tasks-type");
            types.forEach(t => { const o = document.createElement("option"); o.value = t; o.textContent = t; typeSel.appendChild(o); });

            // Tab handlers
            document.querySelectorAll(".tab-btn").forEach(btn => btn.addEventListener("click", () => setActiveTab(btn.dataset.tab)));
            document.getElementById("link-all-tasks").addEventListener("click", e => { e.preventDefault(); setActiveTab("tasks"); });
            window.addEventListener("hashchange", () => setActiveTab(window.location.hash.replace("#", "")));

            // Spec filters & sorting
            document.querySelectorAll("#spec-context-pills .filter-pill-btn").forEach(btn => {
                btn.addEventListener("click", () => {
                    specState.ctx = btn.dataset.ctx;
                    document.querySelectorAll("#spec-context-pills .filter-pill-btn").forEach(b => b.classList.toggle("active", b === btn));
                    renderSpecDocsTable();
                });
            });
            document.getElementById("spec-only-drift").addEventListener("change", e => { specState.onlyDrift = e.target.checked; renderSpecDocsTable(); });
            document.getElementById("spec-only-uncovered").addEventListener("change", e => { specState.onlyUncovered = e.target.checked; renderSpecDocsTable(); });
            document.querySelectorAll("th[data-spec-sort]").forEach(th => th.addEventListener("click", () => {
                const k = th.dataset.specSort;
                specState.sortAsc = specState.sortKey === k ? !specState.sortAsc : true;
                specState.sortKey = k;
                renderSpecDocsTable();
            }));

            // History filters
            document.getElementById("history-category").addEventListener("change", renderHistoryCharts);
            document.getElementById("history-window").addEventListener("change", renderHistoryCharts);

            // Tasks filters, sorting & pagination
            const resetAndRenderTasks = () => { taskState.page = 1; renderTasksTable(); };
            document.getElementById("tasks-search").addEventListener("input", e => { taskState.search = e.target.value; resetAndRenderTasks(); });
            document.getElementById("tasks-status").addEventListener("change", e => { taskState.status = e.target.value; resetAndRenderTasks(); });
            document.getElementById("tasks-category").addEventListener("change", e => { taskState.category = e.target.value; resetAndRenderTasks(); });
            document.getElementById("tasks-type").addEventListener("change", e => { taskState.type = e.target.value; resetAndRenderTasks(); });
            document.getElementById("tasks-page-size").addEventListener("change", e => { taskState.pageSize = e.target.value; resetAndRenderTasks(); });
            document.getElementById("tasks-prev-btn").addEventListener("click", () => { taskState.page -= 1; renderTasksTable(); });
            document.getElementById("tasks-next-btn").addEventListener("click", () => { taskState.page += 1; renderTasksTable(); });
            document.querySelectorAll("th[data-task-sort]").forEach(th => th.addEventListener("click", () => {
                const k = th.dataset.taskSort;
                taskState.sortAsc = taskState.sortKey === k ? !taskState.sortAsc : false;
                taskState.sortKey = k;
                resetAndRenderTasks();
            }));

            renderHeaderAndOverview();
            renderSpecDocsTable();
            renderTasksTable();
            setActiveTab(window.location.hash.replace("#", "") || "overview");
        }

        document.addEventListener("DOMContentLoaded", initDashboard);
    """
    )
