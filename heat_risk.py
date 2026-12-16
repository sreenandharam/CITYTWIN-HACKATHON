
import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "data" / "heat_points.csv"
OUTPUT_DIR = BASE_DIR / "outputs"


def analyze_heat_risk():

    OUTPUT_DIR.mkdir(exist_ok=True)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}"
        )

    df = pd.read_csv(INPUT_FILE)

    required = [
        "latitude",
        "longitude",
        "lst_c",
        "zone"
    ]

    for col in required:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")

    numeric_cols = ["latitude", "longitude", "lst_c"]

    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = df.dropna(subset=required).copy()

    if df.empty:
        raise ValueError("No valid location data available.")

    if not df["latitude"].between(-90, 90).all():
        raise ValueError("Invalid latitude values.")

    if not df["longitude"].between(-180, 180).all():
        raise ValueError("Invalid longitude values.")

    valid_zones = ["Low", "Moderate", "High", "Very High"]

    if not df["zone"].isin(valid_zones).all():
        raise ValueError("Invalid heat-zone category.")

    # Calculate temperature risk score
    temp_min = 30.9
    temp_max = 44.0

    df["risk_score"] = (
        (df["lst_c"] - temp_min) /
        (temp_max - temp_min)
    ) * 100

    df["risk_score"] = (
        df["risk_score"].clip(0, 100).round(2)
    )

    # Preserve original heat-zone categories
    df["risk_level"] = df["zone"]

    # Explain the risk
    def explain_risk(row):

        if row["zone"] == "Very High":
            return "Very high land surface temperature"

        elif row["zone"] == "High":
            return "High land surface temperature"

        elif row["zone"] == "Moderate":
            return "Moderate land surface temperature"

        else:
            return "Low land surface temperature"

    df["risk_reasons"] = df.apply(explain_risk, axis=1)

    # Rank locations
    df = df.sort_values(
        by="risk_score",
        ascending=False
    ).reset_index(drop=True)

    df["priority_rank"] = range(1, len(df) + 1)

    # Save results
    output_file = OUTPUT_DIR / "heat_risk_results.csv"
    df.to_csv(output_file, index=False)

    return df
