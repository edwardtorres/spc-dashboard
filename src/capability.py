"""
capability.py
-------------
Calculates process capability indices Cp and Cpk.

Cp and Cpk quantify how well a stable process fits within
engineering specification limits — the most important metrics
in semiconductor manufacturing quality control.

    Cp  = (USL - LSL) / (6 * sigma_est)
        Measures process spread vs. spec width.
        Does NOT account for centering.

    Cpk = min(USL - mean, mean - LSL) / (3 * sigma_est)
        Accounts for both spread AND centering.
        This is the metric that actually matters.

Sigma is estimated from R-bar (more reliable than raw stdev):
    sigma_est = R_bar / d2
where d2 is a standard SPC constant based on subgroup size.

Industry capability thresholds:
    Cpk < 1.00  →  Not capable (defects expected)
    Cpk 1.00-1.33 →  Marginally capable
    Cpk >= 1.33 →  Capable (industry standard)
    Cpk >= 1.67 →  Highly capable (Six Sigma)
    Cpk >= 2.00 →  World-class

Author: [Your Name]
Date:   May 2026
"""


def interpret_cpk(cpk: float) -> str:
    """
    Convert a Cpk value into a plain-English assessment.

    Args:
        cpk: Process capability index value

    Returns:
        Human-readable interpretation string
    """
    if cpk >= 2.00:
        return "World-class — virtually no defects expected"
    elif cpk >= 1.67:
        return "Highly capable — Six Sigma quality level"
    elif cpk >= 1.33:
        return "Capable — meets industry-standard threshold"
    elif cpk >= 1.00:
        return "Marginally capable — improvement recommended"
    else:
        return "NOT CAPABLE — process produces defects, correction required"


def calculate_capability(x_bar_bar: float, R_bar: float,
                          d2: float, usl: float, lsl: float) -> dict:
    """
    Calculate Cp and Cpk process capability indices.

    Args:
        x_bar_bar: Grand mean of the process (X-bar chart center line)
        R_bar:     Average subgroup range (R chart center line)
        d2:        SPC constant for sigma estimation from R-bar
        usl:       Upper Specification Limit (engineering requirement)
        lsl:       Lower Specification Limit (engineering requirement)

    Returns:
        Dict containing:
            sigma_est       — Estimated process standard deviation
            Cp              — Process capability (spread only)
            Cpk             — Process capability (spread + centering)
            Cpu             — Upper capability index
            Cpl             — Lower capability index
            interpretation  — Plain-English assessment
    """
    # Estimate sigma from R-bar (preferred over raw stdev in SPC)
    sigma_est = R_bar / d2

    # Cp considers only the process spread
    Cp = (usl - lsl) / (6 * sigma_est)

    # Cpu and Cpl measure capability against each spec limit individually
    Cpu = (usl - x_bar_bar) / (3 * sigma_est)
    Cpl = (x_bar_bar - lsl) / (3 * sigma_est)

    # Cpk is the worse of the two — the binding constraint
    Cpk = min(Cpu, Cpl)

    return {
        'sigma_est':      round(sigma_est, 4),
        'Cp':             round(Cp, 3),
        'Cpu':            round(Cpu, 3),
        'Cpl':            round(Cpl, 3),
        'Cpk':            round(Cpk, 3),
        'interpretation': interpret_cpk(Cpk)
    }


if __name__ == '__main__':
    import pandas as pd
    from spc_engine import calculate_subgroup_stats, calculate_control_limits

    # Load data and calculate basic SPC stats
    df = pd.read_csv('data/process_data.csv', index_col='Subgroup')
    stats = calculate_subgroup_stats(df)
    limits = calculate_control_limits(stats, subgroup_size=5)

    # Engineering specs for our simulated oxide thickness process:
    # Target = 500 Å, with ±10 Å tolerance
    USL = 510.0
    LSL = 490.0

    capability = calculate_capability(
        x_bar_bar=limits['x_bar_bar'],
        R_bar=limits['R_bar'],
        d2=limits['d2'],
        usl=USL,
        lsl=LSL
    )

    print("=== Process Capability Report ===\n")
    print(f"  Process target:        500.0 Å")
    print(f"  Process mean:          {limits['x_bar_bar']:.4f} Å")
    print(f"  Estimated sigma:       {capability['sigma_est']:.4f} Å")
    print(f"  USL (upper spec):      {USL:.1f} Å")
    print(f"  LSL (lower spec):      {LSL:.1f} Å\n")
    print(f"  Cp  (spread only):     {capability['Cp']:.3f}")
    print(f"  Cpu (upper):           {capability['Cpu']:.3f}")
    print(f"  Cpl (lower):           {capability['Cpl']:.3f}")
    print(f"  Cpk (worse of the 2):  {capability['Cpk']:.3f}\n")
    print(f"  Assessment: {capability['interpretation']}")