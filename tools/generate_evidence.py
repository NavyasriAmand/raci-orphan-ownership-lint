"""Generate White Peach evidence overview chart and 1280x640 social preview PNG."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


def main() -> None:
    repo = Path(__file__).resolve().parents[1]
    exp1 = json.loads(
        (repo / "docs/experiments/exp1_naive_vs_structural_lint.json").read_text(
            encoding="utf-8"
        )
    )
    exp2 = json.loads(
        (repo / "docs/experiments/exp2_bus_factor_departure_shock.json").read_text(
            encoding="utf-8"
        )
    )
    exp3 = json.loads(
        (repo / "docs/experiments/exp3_program_scale_drift_sweep.json").read_text(
            encoding="utf-8"
        )
    )

    bg = "#F8F1E8"
    stone_red = "#9D3F42"
    peach = "#E7A98F"
    blush = "#F2CEC0"
    ink = "#4A1E21"

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8), facecolor=bg)
    for ax in axes:
        ax.set_facecolor("#FFFFFF")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#C9A69A")
        ax.spines["bottom"].set_color("#C9A69A")
        ax.tick_params(colors=ink, labelsize=9)

    labels1 = ["Naive Non-Empty", "Structurally Valid"]
    vals1 = [exp1["naive_nonempty_rows_pct"], exp1["structurally_valid_rows_pct"]]
    bars1 = axes[0].bar(labels1, vals1, color=[peach, stone_red], width=0.52)
    axes[0].set_ylim(0, 118)
    axes[0].set_ylabel("Deliverable Rows (%)", color=ink, fontsize=10)
    axes[0].set_title(
        "Naive Check vs Structural Lint", color=ink, fontweight="bold", fontsize=11
    )
    for bar, val in zip(bars1, vals1):
        axes[0].text(
            bar.get_x() + bar.get_width() / 2,
            val + 3,
            f"{val:.1f}%",
            ha="center",
            color=ink,
            fontweight="bold",
        )

    top5 = exp2["top_five_program_shocks"]
    names2 = [item["name"].split()[0] for item in top5][::-1]
    vals2 = [item["total_deliverables_impacted"] for item in top5][::-1]
    colors2 = [peach] * (len(vals2) - 1) + [stone_red]
    bars2 = axes[1].barh(names2, vals2, color=colors2, height=0.58)
    axes[1].set_xlim(0, max(vals2) + 3)
    axes[1].set_xlabel("Orphaned Deliverables", color=ink, fontsize=10)
    axes[1].set_title(
        "Single-Departure Bus-Factor Shock", color=ink, fontweight="bold", fontsize=11
    )
    for bar, val in zip(bars2, vals2):
        axes[1].text(
            val + 0.3,
            bar.get_y() + bar.get_height() / 2,
            str(val),
            va="center",
            color=ink,
        )

    ws_x = [row["workstreams"] for row in exp3["sweep"]]
    unman = [row["unmanaged_top_share_pct"] for row in exp3["sweep"]]
    gated = [row["gated_top_share_pct"] for row in exp3["sweep"]]
    axes[2].plot(
        ws_x, unman, marker="o", linewidth=2.4, color=stone_red, label="Unmanaged drift"
    )
    axes[2].plot(ws_x, gated, marker="s", linewidth=2.4, color=peach, label="Lint-gated")
    axes[2].fill_between(ws_x, gated, unman, color=blush, alpha=0.45)
    axes[2].set_ylim(0, 65)
    axes[2].set_xlabel("Workstreams", color=ink, fontsize=10)
    axes[2].set_ylabel("Peak Accountable Share (%)", color=ink, fontsize=10)
    axes[2].set_title(
        "Bottleneck Concentration vs Scale", color=ink, fontweight="bold", fontsize=11
    )
    axes[2].legend(frameon=False, fontsize=9)

    fig.suptitle(
        "RACI Orphan Ownership Lint: Verified Program Governance Evidence",
        color=ink,
        fontsize=13,
        fontweight="bold",
        y=0.99,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(repo / "docs/evidence/raci_lint_overview.png", dpi=180, facecolor=bg)
    plt.close(fig)

    sfig = plt.figure(figsize=(12.8, 6.4), dpi=100, facecolor=bg)
    sax = sfig.add_axes([0, 0, 1, 1])
    sax.set_facecolor(bg)
    sax.axis("off")
    sax.add_patch(
        plt.Rectangle(
            (0.03, 0.06), 0.94, 0.88, facecolor="#FFFFFF", edgecolor=stone_red, lw=2.2
        )
    )
    sax.add_patch(
        plt.Rectangle((0.03, 0.86), 0.94, 0.08, facecolor=blush, edgecolor="none")
    )
    sax.add_patch(
        plt.Rectangle((0.06, 0.16), 0.012, 0.62, facecolor=stone_red, edgecolor="none")
    )
    sax.text(
        0.10,
        0.70,
        "raci-orphan-ownership-lint",
        fontsize=34,
        fontweight="bold",
        color=ink,
        family="serif",
    )
    sax.text(
        0.10,
        0.58,
        "Deterministic RACI ownership, escalation-cycle, and bus-factor linter",
        fontsize=18,
        color="#6E3538",
    )
    cards = [
        (
            "Naive vs Valid",
            f"{exp1['naive_nonempty_rows_pct']}% -> {exp1['structurally_valid_rows_pct']}%",
        ),
        ("Blocking Defects", f"{exp1['blocking_count']} errors caught"),
        (
            "Top Departure Shock",
            f"{exp2['program_top_orphaned_deliverables']} deliverables (41.7%)",
        ),
    ]
    for idx, (lbl, val) in enumerate(cards):
        x0 = 0.10 + idx * 0.285
        sax.add_patch(
            plt.Rectangle((x0, 0.22), 0.255, 0.24, facecolor=bg, edgecolor=peach, lw=1.8)
        )
        sax.text(x0 + 0.02, 0.38, lbl, fontsize=13, color="#6E3538", fontweight="bold")
        sax.text(x0 + 0.02, 0.28, val, fontsize=16, color=stone_red, fontweight="bold")
    sax.text(
        0.10,
        0.11,
        "Zero-dependency Python 3.11-3.13  |  SQLite Views  |  100.00% Line Coverage",
        fontsize=13,
        color=ink,
    )
    sfig.savefig(repo / "assets/social-preview.png", dpi=100, facecolor=bg)
    plt.close(sfig)
    print("Generated evidence chart and social preview.")


if __name__ == "__main__":
    main()
