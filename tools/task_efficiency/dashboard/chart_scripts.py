"""Client-side Chart.js rendering scripts for the History tab of the dashboard."""

from __future__ import annotations


def get_chart_scripts() -> str:
    """Return JavaScript helpers and chart builders for the 3x2 History charts grid.

    Returns:
        JavaScript source string defining ``getFilteredHistoryTasks``, ``baseChartOptions``,
        and ``renderHistoryCharts``.
    """
    return """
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
                                return d ? `${d.task_id} · ${d.date}\\n${d.title}` : "";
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
                        { label: "Docs LOC", data: data.map(d => (d.docs_lines !== null && d.docs_lines !== undefined) ? d.docs_lines : null), borderColor: "#f472b6", yAxisID: "y", pointRadius: 1.2, spanGaps: true },
                        { label: "Tools LOC", data: data.map(d => (d.tools_lines !== null && d.tools_lines !== undefined) ? d.tools_lines : null), borderColor: "#22d3ee", yAxisID: "y", pointRadius: 1.2, spanGaps: true },
                        { label: "Src Density (LOC/mod)", data: data.map(d => (d.src_avg_loc && d.src_avg_loc > 0) ? d.src_avg_loc : null), borderColor: "#f59e0b", borderDash: [5, 3], yAxisID: "y1", pointRadius: 1.5, spanGaps: true },
                        { label: "Test Density (LOC/mod)", data: data.map(d => (d.test_avg_loc && d.test_avg_loc > 0) ? d.test_avg_loc : null), borderColor: "#a78bfa", borderDash: [3, 3], yAxisID: "y1", pointRadius: 1.5, spanGaps: true },
                    ],
                },
                options: baseChartOptions(data, {
                    y1: { position: "right", ticks: { color: "#f59e0b", font: { size: 11 } }, grid: { drawOnChartArea: false }, title: { display: true, text: "Avg LOC / Module", color: "#f59e0b" } },
                }),
            });

            // Chart 2: Task Effort & Tool Calls (stacked Prep + Impl)
            charts.effort = new Chart(document.getElementById("chart-effort"), {
                type: "bar",
                data: {
                    labels,
                    datasets: [
                        { label: "Prep Tools", data: data.map(d => d.prep_tools || 0), backgroundColor: "rgba(139, 92, 246, 0.8)" },
                        { label: "Impl Tools", data: data.map(d => d.impl_tools || 0), backgroundColor: "rgba(56, 189, 248, 0.8)" },
                    ],
                },
                options: baseChartOptions(data, {
                    x: { stacked: true, ticks: { color: "#94a3b8", autoSkip: true, maxTicksLimit: 12, maxRotation: 0 }, grid: { color: "rgba(51,65,85,0.4)" } },
                    y: { stacked: true, ticks: { color: "#94a3b8", font: { size: 11 } }, grid: { color: "rgba(51,65,85,0.4)" } },
                }),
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
                    ],
                },
                options: baseChartOptions(data),
            });

            // Chart 5a: Read-to-Write Ratio
            charts.rwRatio = new Chart(document.getElementById("chart-rw-ratio"), {
                type: "line",
                data: {
                    labels,
                    datasets: [
                        { label: "Read:Write Ratio", data: data.map(d => d.read_write_ratio || 0), borderColor: "#38bdf8", backgroundColor: "rgba(56,189,248,0.12)", fill: true, pointRadius: 1.5 },
                    ],
                },
                options: baseChartOptions(data),
            });

            // Chart 5b: Orientation Overhead
            charts.orientation = new Chart(document.getElementById("chart-orientation"), {
                type: "line",
                data: {
                    labels,
                    datasets: [
                        { label: "Orientation Calls", data: data.map(d => d.orientation_calls || 0), borderColor: "#f59e0b", backgroundColor: "rgba(245,158,11,0.12)", fill: true, pointRadius: 1.5 },
                    ],
                },
                options: baseChartOptions(data),
            });

            // Chart 6: Active Duration (Prep + Impl min) & Non-Cached Tokens / 100 Churn
            const toMin = v => (v !== null && v !== undefined) ? Number((v / 60).toFixed(1)) : null;
            charts.telemetry = new Chart(document.getElementById("chart-telemetry"), {
                type: "bar",
                data: {
                    labels,
                    datasets: [
                        { label: "Prep Active (min)", data: data.map(d => toMin(d.prep_active_duration_s) || 0), backgroundColor: "rgba(139, 92, 246, 0.75)", yAxisID: "y", stack: "dur" },
                        { label: "Impl Active (min)", data: data.map(d => toMin(d.impl_active_duration_s) || 0), backgroundColor: "rgba(56, 189, 248, 0.75)", yAxisID: "y", stack: "dur" },
                        { label: "Impl Tok / 100 Churn", type: "line", data: data.map(d => (d.impl_tokens_per_100_churn !== null && d.impl_tokens_per_100_churn !== undefined) ? d.impl_tokens_per_100_churn : null), borderColor: "#f59e0b", yAxisID: "y1", pointRadius: 2, spanGaps: true },
                    ],
                },
                options: baseChartOptions(data, {
                    x: { stacked: true, ticks: { color: "#94a3b8", autoSkip: true, maxTicksLimit: 12, maxRotation: 0 }, grid: { color: "rgba(51,65,85,0.4)" } },
                    y: { stacked: true, ticks: { color: "#94a3b8", font: { size: 11 } }, grid: { color: "rgba(51,65,85,0.4)" }, title: { display: true, text: "Active Minutes", color: "#94a3b8" } },
                    y1: { position: "right", ticks: { color: "#f59e0b", font: { size: 11 } }, grid: { drawOnChartArea: false }, title: { display: true, text: "Tokens / 100 LOC", color: "#f59e0b" } },
                }),
            });

            // Chart 7: Full QA Run Duration Trend
            const qaRuns = RAW_DATA.qa_runs || [];
            const qaLabels = qaRuns.map(r => (r.timestamp || "").slice(0, 10) || "-");
            charts.qaRuns = new Chart(document.getElementById("chart-qa-runs"), {
                type: "line",
                data: {
                    labels: qaLabels,
                    datasets: [
                        {
                            label: "Full QA Duration (s)",
                            data: qaRuns.map(r => r.duration_s || 0),
                            borderColor: "#10b981",
                            backgroundColor: "rgba(16,185,129,0.12)",
                            pointBackgroundColor: qaRuns.map(r => r.passed ? "#10b981" : "#ef4444"),
                            pointRadius: 3.5,
                            fill: true,
                        },
                    ],
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: { labels: { color: "#cbd5e1", boxWidth: 12, font: { size: 11 } } },
                        tooltip: {
                            callbacks: {
                                title: items => {
                                    if (!items || !items.length) return "";
                                    const r = qaRuns[items[0].dataIndex];
                                    return r ? `${r.timestamp} (${r.passed ? "PASS" : "FAIL"})` : "";
                                },
                                afterBody: items => {
                                    if (!items || !items.length) return "";
                                    const r = qaRuns[items[0].dataIndex];
                                    if (!r) return "";
                                    return `Tests: ${r.test_count ?? "N/A"} · ${r.git_branch || "-"}@${r.git_sha || "-"}`;
                                },
                            },
                        },
                    },
                    scales: {
                        x: { ticks: { color: "#94a3b8", autoSkip: true, maxTicksLimit: 12, maxRotation: 0, font: { size: 11 } }, grid: { color: "rgba(51,65,85,0.4)" } },
                        y: { beginAtZero: true, ticks: { color: "#94a3b8", font: { size: 11 } }, grid: { color: "rgba(51,65,85,0.4)" }, title: { display: true, text: "Seconds", color: "#94a3b8" } },
                    },
                },
            });
        }
    """
