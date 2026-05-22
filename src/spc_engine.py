"""
spc_engine.py
-------------
Core SPC calculations: subgroup statistics and control limits for
X-bar and R control charts.

Uses standard SPC constants from Shewhart's original methodology
(Western Electric Statistical Quality Control Handbook, 1956)
and reproduced in Montgomery's "Introduction to Statistical
Quality Control" — still the industry standard.

Control limit formulas (subgroup size n=5):
    X-bar UCL = X-bar-bar + A2 * R-bar
    X-bar LCL = X-bar-bar - A2 * R-bar
    R    UCL = D4 * R-bar
    R    LCL = D3 * R-bar

Author: [Your Name]
Date:   May 2026
"""

import pandas as pd


# Standard SPC constants indexed by subgroup size (n)
# A2: factor for X-bar chart control limits
# D3, D4: factors for R chart lower/upper control limits
# d2: divisor for estimating sigma from R-bar (used in Cp/Cpk later)
SPC_CONSTANTS = {
    2: {'A2': 1.880, 'D3': 0,     'D4': 3.267, 'd2': 1.128},
    3: {'A2': 1.023, 'D3': 0,     'D4': 2.574, 'd2': 1.693},
    4: {'A2': 0.729, 'D3': 0,     'D4': 2.282, 'd2': 2.059},
    5: {'A2': 0.577, 'D3': 0,     'D4': 2.114, 'd2': 2.326},
    6: {'A2': 0.483, 'D3': 0,     'D4': 2.004, 'd2': 2.534},
    7: {'A2': 0.419, 'D3': 0.076, 'D4': 1.924, 'd2': 2.704},
    8: {'A2': 0.373, 'D3': 0.136, 'D4': 1.864, 'd2': 2.847},
}


def calculate_subgroup_stats(data: pd.DataFrame) -> pd.DataFrame:
    """
    Calculate mean (x-bar) and range (R) for each subgroup.

    Args:
        data: DataFrame where rows are subgroups, columns are samples

    Returns:
        DataFrame with columns 'x_bar' and 'R' — one row per subgroup
    """
    stats = pd.DataFrame({
        'x_bar': data.mean(axis=1),
        'R':     data.max(axis=1) - data.min(axis=1)
    })
    stats.index = data.index
    return stats


def calculate_control_limits(stats: pd.DataFrame,
                              subgroup_size: int) -> dict:
    """
    Calculate X-bar and R chart control limits using SPC constants.

    Args:
        stats:         Output of calculate_subgroup_stats()
        subgroup_size: Number of samples per subgroup (n)

    Returns:
        Dict containing:
            x_bar_bar — overall mean (X-bar chart center line)
            R_bar     — average range (R chart center line)
            UCL_x     — X-bar chart upper control limit
            LCL_x     — X-bar chart lower control limit
            UCL_r     — R chart upper control limit
            LCL_r     — R chart lower control limit
            d2        — sigma estimation constant (used later for Cp/Cpk)
    """
    if subgroup_size not in SPC_CONSTANTS:
        raise ValueError(
            f"Subgroup size {subgroup_size} not in lookup table. "
            f"Supported sizes: {list(SPC_CONSTANTS.keys())}"
        )

    c = SPC_CONSTANTS[subgroup_size]
    x_bar_bar = stats['x_bar'].mean()
    R_bar = stats['R'].mean()

    return {
        'x_bar_bar': x_bar_bar,
        'R_bar':     R_bar,
        'UCL_x':     x_bar_bar + c['A2'] * R_bar,
        'LCL_x':     x_bar_bar - c['A2'] * R_bar,
        'UCL_r':     c['D4'] * R_bar,
        'LCL_r':     c['D3'] * R_bar,
        'd2':        c['d2']
    }


if __name__ == '__main__':
    # Quick test — load our generated data and run the calculations
    df = pd.read_csv('data/process_data.csv', index_col='Subgroup')

    stats = calculate_subgroup_stats(df)
    limits = calculate_control_limits(stats, subgroup_size=5)

    print("=== Subgroup Statistics (first 10) ===")
    print(stats.head(10).round(3))

    print("\n=== Control Limits ===")
    for key, value in limits.items():
        print(f"  {key:12s} = {value:.4f}")

    # Sanity check: how many points fall outside limits?
    outside_xbar = ((stats['x_bar'] > limits['UCL_x']) |
                    (stats['x_bar'] < limits['LCL_x'])).sum()
    outside_r = ((stats['R'] > limits['UCL_r']) |
                 (stats['R'] < limits['LCL_r'])).sum()
    print(f"\nX-bar points outside control limits: {outside_xbar}")
    print(f"R points outside control limits:     {outside_r}")
