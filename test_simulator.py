
from cooling_simulator import simulate_cooling

# SAMPLE DATA FOR TESTING ONLY

# Existing neighbourhood conditions
baseline = {
    "study_area_ha": 100,
    "green_cover_pct": 20,

    "eligible_roof_area_ha": 30,
    "treated_roof_pct": 10,

    "eligible_corridor_km": 10,
    "shaded_corridor_km": 2
}

# Proposed improvements
proposed = {
    "green_cover_pct": 35,
    "treated_roof_pct": 40,
    "shaded_corridor_km": 6
}

# Run the simulation
result = simulate_cooling(baseline, proposed)

# Display results
print("\n===== CITYTWIN COOLING SIMULATOR =====")

print("\nTREE PLANTATION")
print(result["tree_plantation"])

print("\nCOOL ROOFS")
print(result["cool_roofs"])

print("\nSHADED CORRIDORS")
print(result["shaded_corridors"])
