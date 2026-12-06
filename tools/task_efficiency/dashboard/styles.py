"""CSS stylesheet definitions for the Project Health & Task Efficiency dashboard."""

from __future__ import annotations


def get_dashboard_styles() -> str:
    """Return the complete embedded CSS stylesheet for the standalone HTML dashboard.

    Returns:
        CSS string ready for embedding inside a ``<style>`` tag.
    """
    return """
        :root {
            --bg-dark: #0f172a;
            --bg-card: #1e293b;
            --bg-subtle: #162033;
            --bg-hover: #263449;
            --text-primary: #f8fafc;
            --text-secondary: #cbd5e1;
            --text-muted: #94a3b8;
            --border: #334155;
            --accent: #38bdf8;
            --green: #10b981;
            --amber: #f59e0b;
            --red: #ef4444;
            --purple: #8b5cf6;
            --blue: #3b82f6;
        }
        * { box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background-color: var(--bg-dark);
            color: var(--text-primary);
            margin: 0;
            padding: 18px 24px 36px;
            line-height: 1.45;
        }
        a { color: var(--accent); text-decoration: none; }
        a:hover { text-decoration: underline; }
        .top-header {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            padding-bottom: 14px;
            border-bottom: 1px solid var(--border);
            margin-bottom: 14px;
        }
        .header-title-group h1 {
            margin: 0;
            font-size: 20px;
            font-weight: 700;
            letter-spacing: -0.01em;
        }
        .header-meta {
            font-size: 12px;
            color: var(--text-muted);
            margin-top: 2px;
        }
        .header-pills {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            align-items: center;
        }
        .pill {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 4px 10px;
            border-radius: 999px;
            font-size: 12px;
            font-weight: 600;
            border: 1px solid var(--border);
            background: var(--bg-card);
            color: var(--text-secondary);
        }
        .pill-green { border-color: rgba(16, 185, 129, 0.45); background: rgba(16, 185, 129, 0.14); color: #6ee7b7; }
        .pill-red { border-color: rgba(239, 68, 68, 0.5); background: rgba(239, 68, 68, 0.16); color: #fca5a5; }
        .pill-amber { border-color: rgba(245, 158, 11, 0.5); background: rgba(245, 158, 11, 0.16); color: #fcd34d; }
        .pill-blue { border-color: rgba(56, 189, 248, 0.45); background: rgba(56, 189, 248, 0.14); color: #7dd3fc; }
        .tab-bar {
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            margin-bottom: 18px;
            border-bottom: 1px solid var(--border);
            padding-bottom: 8px;
        }
        .tab-btn {
            background: transparent;
            color: var(--text-muted);
            border: 1px solid transparent;
            border-radius: 6px;
            padding: 7px 14px;
            font-size: 13px;
            font-weight: 600;
            cursor: pointer;
            transition: background 0.15s, color 0.15s, border-color 0.15s;
        }
        .tab-btn:hover { background: var(--bg-card); color: var(--text-primary); }
        .tab-btn.active {
            background: rgba(56, 189, 248, 0.16);
            color: var(--accent);
            border-color: rgba(56, 189, 248, 0.4);
        }
        .tab-panel { display: none; }
        .tab-panel.active { display: block; }
        .card {
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 16px;
            margin-bottom: 16px;
        }
        .card-header {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 10px;
            margin-bottom: 12px;
        }
        .card-title { margin: 0; font-size: 15px; font-weight: 600; color: var(--text-primary); }
        .card-subtitle { font-size: 12px; color: var(--text-muted); font-weight: 400; }
        .cluster-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
            gap: 14px;
            margin-bottom: 16px;
        }
        .cluster-card {
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 14px 16px;
            display: flex;
            flex-direction: column;
            gap: 10px;
        }
        .cluster-heading {
            font-size: 12px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--accent);
        }
        .kpi-primary { font-size: 24px; font-weight: 700; color: var(--text-primary); line-height: 1.15; }
        .kpi-subtext { font-size: 12px; color: var(--text-muted); }
        .metric-list { display: flex; flex-direction: column; gap: 6px; font-size: 12.5px; }
        .metric-row { display: flex; justify-content: space-between; gap: 8px; color: var(--text-secondary); }
        .metric-row strong { color: var(--text-primary); }
        .delta-good { color: #6ee7b7; font-weight: 600; }
        .delta-warn { color: #fcd34d; font-weight: 600; }
        .delta-neutral { color: var(--text-muted); font-weight: 600; }
        .context-bars-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 14px;
        }
        .context-box {
            background: var(--bg-subtle);
            border: 1px solid var(--border);
            border-radius: 6px;
            padding: 12px;
        }
        .context-box-head {
            display: flex;
            justify-content: space-between;
            font-size: 13px;
            font-weight: 600;
            margin-bottom: 8px;
        }
        .filter-bar {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            align-items: center;
            margin-bottom: 14px;
            padding: 10px 12px;
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 8px;
        }
        .filter-group { display: inline-flex; align-items: center; gap: 6px; font-size: 12.5px; color: var(--text-muted); }
        .filter-pill-btn {
            background: var(--bg-subtle);
            color: var(--text-secondary);
            border: 1px solid var(--border);
            border-radius: 999px;
            padding: 4px 11px;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
        }
        .filter-pill-btn.active {
            background: rgba(56, 189, 248, 0.2);
            color: var(--accent);
            border-color: var(--accent);
        }
        .control-input, .control-select {
            background: var(--bg-dark);
            color: var(--text-primary);
            border: 1px solid var(--border);
            border-radius: 6px;
            padding: 5px 10px;
            font-size: 12.5px;
        }
        .control-input { min-width: 210px; }
        .toggle-label { display: inline-flex; align-items: center; gap: 5px; font-size: 12.5px; color: var(--text-secondary); cursor: pointer; }
        .charts-section-title {
            font-size: 13px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: var(--text-muted);
            margin: 18px 0 10px;
        }
        .charts-grid {
            display: grid;
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 16px;
        }
        @media (max-width: 1024px) {
            .charts-grid { grid-template-columns: 1fr; }
        }
        .chart-card {
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 14px 16px;
        }
        .chart-title { font-size: 14px; font-weight: 600; color: var(--text-primary); margin-bottom: 4px; }
        .chart-caption { font-size: 11.5px; color: var(--text-muted); margin-bottom: 10px; }
        .chart-wrapper { position: relative; height: 290px; width: 100%; }
        table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
        th, td { padding: 8px 10px; text-align: left; border-bottom: 1px solid var(--border); }
        th {
            color: var(--text-muted);
            font-weight: 600;
            white-space: nowrap;
            background: var(--bg-subtle);
            user-select: none;
        }
        th.sortable { cursor: pointer; }
        th.sortable:hover { color: var(--text-primary); }
        tbody tr:hover { background: var(--bg-hover); }
        .num { text-align: right; font-variant-numeric: tabular-nums; }
        .badge {
            display: inline-block;
            padding: 2px 7px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 600;
        }
        .badge-completed { background: rgba(16, 185, 129, 0.16); color: #6ee7b7; }
        .badge-active { background: rgba(56, 189, 248, 0.2); color: #7dd3fc; }
        .badge-planned { background: rgba(245, 158, 11, 0.18); color: #fcd34d; }
        .badge-harness { background: rgba(139, 92, 246, 0.2); color: #c4b5fd; }
        .badge-framework { background: rgba(59, 130, 246, 0.2); color: #93c5fd; }
        .spec-bar {
            display: flex;
            height: 10px;
            border-radius: 5px;
            overflow: hidden;
            background: #0f172a;
            border: 1px solid var(--border);
        }
        .spec-bar-seg { height: 100%; }
        .bar-wrap { display: flex; align-items: center; gap: 6px; }
        .bar-wrap .spec-bar { flex: 1; }
        .bar-pct { font-size: 11px; color: var(--text-muted); min-width: 32px; text-align: right; font-variant-numeric: tabular-nums; }
        .pagination-bar {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 10px;
            margin-top: 12px;
            font-size: 12.5px;
            color: var(--text-muted);
        }
        .page-btn {
            background: var(--bg-subtle);
            color: var(--text-primary);
            border: 1px solid var(--border);
            border-radius: 5px;
            padding: 4px 10px;
            cursor: pointer;
            font-size: 12px;
        }
        .page-btn:disabled { opacity: 0.4; cursor: not-allowed; }
        .info-tip {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 15px;
            height: 15px;
            margin-left: 5px;
            border-radius: 50%;
            background: rgba(148, 163, 184, 0.2);
            color: var(--text-muted);
            font-size: 10px;
            font-weight: 700;
            cursor: help;
            position: relative;
            vertical-align: middle;
        }
        .info-tip:hover { background: rgba(56, 189, 248, 0.25); color: var(--accent); }
        .info-tip:hover::after {
            content: attr(data-tip);
            position: absolute;
            bottom: calc(100% + 6px);
            left: 50%;
            transform: translateX(-50%);
            width: 240px;
            padding: 7px 9px;
            border-radius: 6px;
            background: #020617;
            border: 1px solid var(--border);
            color: var(--text-primary);
            font-size: 11.5px;
            font-weight: 400;
            line-height: 1.35;
            text-align: left;
            white-space: normal;
            z-index: 50;
            pointer-events: none;
            box-shadow: 0 6px 18px rgba(0, 0, 0, 0.45);
        }
        .guide-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(360px, 1fr));
            gap: 16px;
        }
    """
