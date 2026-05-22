"""
export_chart.py
---------------
Generates a static PNG of the X-bar control chart with violation
markers. Saved to docs/ for inclusion in the README.

Run from project root:
    python src/export_chart.py

Author: [Your Name]
Date:   May 2026
"""

import matplotlib.pyplot as plt
import pandas as pd

from spc_engine import calculate_subgroup_stats, calculate_control_limits
from western_electric import check_all_rules


def export_xbar_chart(output_path: str = 'docs/xbar_chart.png') -> None:
    """Render the X-bar chart with violation markers and save as PNG."""
    df = pd.read_csv('data/process_data.csv', index_col='Subgroup')
    stats = calculate_subgroup_stats(df)
    limits = calculate_control_limits(stats, subgroup_size=5)

    violations = check_all_rules(
        stats['x_bar'],
        limits['x_bar_bar'],
        limits['UCL_x'],
        limits['LCL_x']
    )

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(stats.index, stats['x_bar'],
            marker='o', color='steelblue', label='Subgroup Mean')
    ax.axhline(limits['x_bar_bar'], color='green',
               label=f"CL = {limits['x_bar_bar']:.2f}")
    ax.axhline(limits['UCL_x'], color='red', linestyle='--',
               label=f"UCL = {limits['UCL_x']:.2f}")
    ax.axhline(limits['LCL_x'], color='red', linestyle='--',
               label=f"LCL = {limits['LCL_x']:.2f}")

    # Plot violations as red stars
    for v in violations:
        ax.plot(v['index'], v['value'], 'r*', markersize=18)

    ax.set_title('X-bar Control Chart — Oxide Thickness (Å)')
    ax.set_xlabel('Subgroup')
    ax.set_ylabel('Subgroup Mean (Å)')
    ax.legend(loc='best')
    ax.grid(alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"Saved: {output_path}")


if __name__ == '__main__':
    export_xbar_chart()