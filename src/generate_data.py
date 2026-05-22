"""
generate_data.py
----------------
Generates synthetic semiconductor process measurement data
for testing the SPC dashboard.

Simulates oxide thickness measurements in angstroms (Å) on
wafers, with intentional out-of-control events injected so
we can verify violation detection later.

Author: [Your Name]
Date:   May 2026
"""

import numpy as np
import pandas as pd


def generate_oxide_thickness_data(
    n_subgroups: int = 50,
    subgroup_size: int = 5,
    target_thickness: float = 500.0,
    process_std: float = 2.5,
    seed: int = 42
) -> pd.DataFrame:
    """
    Generate simulated oxide thickness measurements.

    Args:
        n_subgroups:      Number of subgroups (time periods) to generate
        subgroup_size:    Number of wafer measurements per subgroup
        target_thickness: Process target value in angstroms
        process_std:      Process standard deviation
        seed:             Random seed for reproducibility

    Returns:
        DataFrame where each row is a subgroup and each column is
        a wafer sample within that subgroup.
    """
    np.random.seed(seed)

    # Normal random variation around the target
    data = np.random.normal(
        loc=target_thickness,
        scale=process_std,
        size=(n_subgroups, subgroup_size)
    )

    # Inject out-of-control events for testing violation detection
    data[20] += 8   # Sudden upward shift at subgroup 20
    data[35] += 6   # Second anomaly at subgroup 35

    # Build DataFrame with descriptive column names
    columns = [f'Wafer_{i+1}' for i in range(subgroup_size)]
    df = pd.DataFrame(data, columns=columns)
    df.index.name = 'Subgroup'

    return df


if __name__ == '__main__':
    # Generate the data
    df = generate_oxide_thickness_data()

    # Save to CSV for later use
    output_path = 'data/process_data.csv'
    df.to_csv(output_path)

    # Print summary so we can verify it looks right
    print(f"Generated {len(df)} subgroups of {df.shape[1]} samples each")
    print(f"Saved to: {output_path}\n")
    print("First 5 subgroups:")
    print(df.head())
    print("\nLast 5 subgroups:")
    print(df.tail())
    print(f"\nOverall mean: {df.values.mean():.2f} Å")
    print(f"Overall std:  {df.values.std():.2f} Å")