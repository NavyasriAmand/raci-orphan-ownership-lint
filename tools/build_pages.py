"""Build dual-published White Peach editorial GitHub Pages at / and docs/."""

from __future__ import annotations

import json
from pathlib import Path


def render_css(bg_url: str) -> str:
    return (
        ":root {\n"
        "  --ink: #4A1E21;\n"
        "  --muted: #6E3538;\n"
        "  --accent: #9D3F42;\n"
        "  --peach: #E7A98F;\n"
        "  --blush: #F2CEC0;\n"
        "  --paper: #F8F1E8;\n"
        "}\n"
        "* { box-sizing: border-box; }\n"
        "body {\n"
        "  margin: 0;\n"
        '  font-family: "Inter", system-ui, -apple-system, sans-serif;\n'
        "  color: var(--ink);\n"
        "  background-color: var(--paper);\n"
        "  background-image:\n"
        "    linear-gradient(rgba(248, 241, 232, 0.78), rgba(248, 241, 232, 0.88)),\n"
        f'    url("{bg_url}");\n'
        "  background-size: cover;\n"
        "  background-attachment: fixed;\n"
        "  background-position: center;\n"
        "  line-height: 1.65;\n"
        "}\n"
        "main { max-width: 1020px; margin: 0 auto; padding: 48px 24px 72px; }\n"
        "header.hero {\n"
        "  background: rgba(255, 255, 255, 0.88);\n"
        "  border: 1px solid rgba(157, 63, 66, 0.22);\n"
        "  border-left: 6px solid var(--accent);\n"
        "  border-radius: 16px;\n"
        "  padding: 36px 40px;\n"
        "  backdrop-filter: blur(8px);\n"
        "  margin-bottom: 32px;\n"
        "}\n"
        ".eyebrow {\n"
        "  text-transform: uppercase;\n"
        "  letter-spacing: 0.12em;\n"
        "  font-size: 0.78rem;\n"
        "  font-weight: 700;\n"
        "  color: var(--accent);\n"
        "  margin: 0 0 8px;\n"
        "}\n"
        "h1 { font-family: Georgia, serif; font-size: 2.35rem; margin: 0 0 12px; }\n"
        ".lead { font-size: 1.08rem; color: var(--muted); margin: 0 0 20px; }\n"
        ".cta-row { display: flex; gap: 12px; flex-wrap: wrap; }\n"
        ".btn {\n"
        "  display: inline-block; padding: 10px 18px; border-radius: 8px;\n"
        "  text-decoration: none; font-weight: 600; font-size: 0.92rem;\n"
        "}\n"
        ".btn-primary { background: var(--accent); color: #FFFFFF; }\n"
        ".btn-secondary { background: var(--blush); color: var(--ink); }\n"
        ".grid {\n"
        "  display: grid; gap: 16px; margin-bottom: 32px;\n"
        "  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));\n"
        "}\n"
        ".card {\n"
        "  background: rgba(255, 255, 255, 0.90);\n"
        "  border: 1px solid rgba(231, 169, 143, 0.65);\n"
        "  border-radius: 12px; padding: 20px;\n"
        "}\n"
        ".metric-label {\n"
        "  font-size: 0.82rem; text-transform: uppercase;\n"
        "  letter-spacing: 0.06em; color: var(--muted);\n"
        "}\n"
        ".metric-value {\n"
        "  font-family: Georgia, serif; font-size: 1.85rem;\n"
        "  font-weight: 700; color: var(--accent); margin: 4px 0;\n"
        "}\n"
        "section.panel {\n"
        "  background: rgba(255, 255, 255, 0.90);\n"
        "  border: 1px solid rgba(157, 63, 66, 0.16);\n"
        "  border-radius: 14px; padding: 28px 32px; margin-bottom: 28px;\n"
        "}\n"
        "h2 { font-family: Georgia, serif; font-size: 1.45rem; margin-top: 0; }\n"
        "img.evidence {\n"
        "  width: 100%; border-radius: 10px;\n"
        "  border: 1px solid rgba(157, 63, 66, 0.18);\n"
        "}\n"
        "pre {\n"
        "  background: #3B1A1D; color: #F8F1E8; padding: 16px 20px;\n"
        "  border-radius: 10px; overflow-x: auto; font-size: 0.88rem;\n"
        "}\n"
        "footer { text-align: center; color: var(--muted); font-size: 0.86rem; }\n"
    )


def render_html(metrics: dict[str, object], asset_prefix: str, css_href: str) -> str:
    repo_url = "https://github.com/NavyasriAmand/raci-orphan-ownership-lint"
    metrics_url = f"{repo_url}/blob/main/docs/metrics.json"
    naive = metrics["naive_nonempty_rows_pct"]
    valid = metrics["structurally_valid_rows_pct"]
    hidden = metrics["hidden_invalid_rows_pct"]
    blocking = metrics["blocking_count"]
    warns = metrics["warning_count"]
    top_orph = metrics["program_top_orphaned_deliverables"]
    top_pct = metrics["program_top_impacted_share_pct"]
    cov = metrics["coverage_line_pct"]
    tests = metrics["tests_total"]
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>raci-orphan-ownership-lint | Program Governance Linter</title>
  <link rel="stylesheet" href="{css_href}" />
</head>
<body>
  <main>
    <header class="hero">
      <p class="eyebrow">Technical Program Governance</p>
      <h1>raci-orphan-ownership-lint</h1>
      <p class="lead">
        Deterministic RACI matrix validator, escalation-graph cycle tracer, and
        single-stakeholder departure shock simulator built in zero-dependency Python.
      </p>
      <div class="cta-row">
        <a class="btn btn-primary" href="{repo_url}">View Repository</a>
        <a class="btn btn-secondary" href="{metrics_url}">Verified Receipts JSON</a>
      </div>
    </header>
    <div class="grid">
      <div class="card">
        <div class="metric-label">Naive vs Valid Rows</div>
        <div class="metric-value">{naive}% -&gt; {valid}%</div>
        <div>{hidden}% hidden structural defects</div>
      </div>
      <div class="card">
        <div class="metric-label">Blocking Defects</div>
        <div class="metric-value">{blocking} errors</div>
        <div>Plus {warns} governance warnings</div>
      </div>
      <div class="card">
        <div class="metric-label">Peak Departure Shock</div>
        <div class="metric-value">{top_orph} deliverables</div>
        <div>{top_pct}% orphaned by one departure</div>
      </div>
      <div class="card">
        <div class="metric-label">Verified Coverage</div>
        <div class="metric-value">{cov:.2f}%</div>
        <div>{tests} property-named tests</div>
      </div>
    </div>
    <section class="panel">
      <h2>Verified Governance Evidence</h2>
      <img class="evidence" src="{asset_prefix}evidence/raci_lint_overview.png"
           alt="RACI Lint Evidence Chart" />
    </section>
    <section class="panel">
      <h2>Architecture Pipeline</h2>
      <img class="evidence" src="{asset_prefix}architecture.svg"
           alt="RACI Linter Architecture" />
    </section>
    <section class="panel">
      <h2>Reproduce Locally</h2>
      <pre>make verify
PYTHONPATH=src python3 -m raci_orphan_ownership_lint.cli --json --allow-faults</pre>
    </section>
    <footer>Built by Navyasri Amand &middot; Zero-dependency Python 3.11-3.13</footer>
  </main>
</body>
</html>
"""


def main() -> None:
    repo = Path(__file__).resolve().parents[1]
    metrics = json.loads((repo / "docs/metrics.json").read_text(encoding="utf-8"))
    (repo / "styles.css").write_text(
        render_css("docs/bg-white-peach.jpg"), encoding="utf-8"
    )
    (repo / "index.html").write_text(
        render_html(metrics, "docs/", "styles.css"), encoding="utf-8"
    )
    (repo / "docs/styles.css").write_text(
        render_css("bg-white-peach.jpg"), encoding="utf-8"
    )
    (repo / "docs/index.html").write_text(
        render_html(metrics, "", "styles.css"), encoding="utf-8"
    )
    print("Built dual-published editorial GitHub Pages at / and docs/.")


if __name__ == "__main__":
    main()
