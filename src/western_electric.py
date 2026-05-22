"""
western_electric.py
-------------------
Implements the four primary Western Electric Rules for detecting
non-random patterns in SPC control charts.

These rules originate from the 1956 Western Electric Statistical
Quality Control Handbook and remain the industry standard for
detecting process shifts in semiconductor manufacturing.

Rule 1: One point beyond 3-sigma (outside control limits)
Rule 2: Nine consecutive points on the same side of the center line
Rule 3: Six consecutive points trending in one direction
Rule 4: Two of three consecutive points beyond 2-sigma

Author: [Your Name]
Date:   May 2026
"""

import pandas as pd


def check_rule_1(values, center: float,
                 ucl: float, lcl: float) -> list[dict]:
    """
    Rule 1: One point beyond 3-sigma (outside UCL or LCL).

    Catches the most obvious out-of-control signals — a single
    measurement so far from the target that it's statistically
    improbable under normal process variation.
    """
    violations = []
    for i, v in enumerate(values):
        if v > ucl or v < lcl:
            violations.append({
                'index': i,
                'rule':  'Rule 1',
                'value': float(v),
                'description': 'Point beyond 3σ control limit'
            })
    return violations


def check_rule_2(values, center: float) -> list[dict]:
    """
    Rule 2: Nine consecutive points on the same side of the center line.

    Indicates the process mean has shifted, even if no individual
    point has exceeded the control limits.
    """
    violations = []
    for i in range(8, len(values)):
        window = values[i - 8 : i + 1]
        if all(v > center for v in window) or all(v < center for v in window):
            violations.append({
                'index': i,
                'rule':  'Rule 2',
                'value': float(values[i]),
                'description': '9 consecutive points same side of CL'
            })
    return violations


def check_rule_3(values) -> list[dict]:
    """
    Rule 3: Six consecutive points trending in one direction.

    Detects systematic drift — tool wear, temperature creep,
    chemical depletion, etc.
    """
    violations = []
    for i in range(5, len(values)):
        window = values[i - 5 : i + 1]
        increasing = all(window[j] < window[j + 1] for j in range(5))
        decreasing = all(window[j] > window[j + 1] for j in range(5))
        if increasing or decreasing:
            direction = 'increasing' if increasing else 'decreasing'
            violations.append({
                'index': i,
                'rule':  'Rule 3',
                'value': float(values[i]),
                'description': f'6 consecutive points {direction}'
            })
    return violations


def check_rule_4(values, center: float, ucl: float) -> list[dict]:
    """
    Rule 4: Two of three consecutive points beyond 2-sigma.

    Catches near-misses — points cluster suspiciously close to the
    control limits even if not exceeding them.
    """
    violations = []
    sigma = (ucl - center) / 3
    for i in range(2, len(values)):
        window = values[i - 2 : i + 1]
        beyond_2sigma = sum(1 for v in window if abs(v - center) > 2 * sigma)
        if beyond_2sigma >= 2:
            violations.append({
                'index': i,
                'rule':  'Rule 4',
                'value': float(values[i]),
                'description': '2 of 3 consecutive points beyond 2σ'
            })
    return violations


def check_all_rules(series: pd.Series, center: float,
                    ucl: float, lcl: float) -> list[dict]:
    """
    Run all four Western Electric Rules against a control chart series.

    Args:
        series: Pandas Series of subgroup statistics (x_bar or R values)
        center: Center line value (x_bar_bar or R_bar)
        ucl:    Upper Control Limit
        lcl:    Lower Control Limit

    Returns:
        List of violation dicts sorted by index, each containing:
            index       - Subgroup position in the series
            rule        - Which rule was violated
            value       - The measurement value at that point
            description - Human-readable explanation
    """
    values = series.values

    violations  = check_rule_1(values, center, ucl, lcl)
    violations += check_rule_2(values, center)
    violations += check_rule_3(values)
    violations += check_rule_4(values, center, ucl)

    # Sort by subgroup index for chronological reading
    violations.sort(key=lambda v: (v['index'], v['rule']))
    return violations


if __name__ == '__main__':
    # Test against our generated data
    from spc_engine import calculate_subgroup_stats, calculate_control_limits

    df = pd.read_csv('data/process_data.csv', index_col='Subgroup')
    stats = calculate_subgroup_stats(df)
    limits = calculate_control_limits(stats, subgroup_size=5)

    print("=== Western Electric Rule Violations — X-bar chart ===\n")
    xbar_violations = check_all_rules(
        stats['x_bar'],
        limits['x_bar_bar'],
        limits['UCL_x'],
        limits['LCL_x']
    )

    if xbar_violations:
        for v in xbar_violations:
            print(f"  Subgroup {v['index']:3d}  |  {v['rule']}  |  "
                  f"value={v['value']:7.3f}  |  {v['description']}")
    else:
        print("  No violations detected.")

    print(f"\nTotal X-bar violations: {len(xbar_violations)}")

    # Also check R chart
    print("\n=== Western Electric Rule Violations — R chart ===\n")
    r_violations = check_all_rules(
        stats['R'],
        limits['R_bar'],
        limits['UCL_r'],
        limits['LCL_r']
    )

    if r_violations:
        for v in r_violations:
            print(f"  Subgroup {v['index']:3d}  |  {v['rule']}  |  "
                  f"value={v['value']:7.3f}  |  {v['description']}")
    else:
        print("  No violations detected.")

    print(f"\nTotal R violations: {len(r_violations)}")