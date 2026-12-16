
def validate_percentage(value, name):

    if not 0 <= value <= 100:
        raise ValueError(
            f"{name} must be between 0 and 100"
        )


def simulate_cooling(baseline, proposed):

    # ==================================
    # EXISTING CONDITIONS
    # ==================================

    total_area = baseline["study_area_ha"]
    green_before = baseline["green_cover_pct"]

    roof_area = baseline["eligible_roof_area_ha"]
    roof_before = baseline["treated_roof_pct"]

    corridor_length = baseline["eligible_corridor_km"]
    shade_before = baseline["shaded_corridor_km"]

    # ==================================
    # PROPOSED CONDITIONS
    # ==================================

    green_after = proposed["green_cover_pct"]
    roof_after = proposed["treated_roof_pct"]
    shade_after = proposed["shaded_corridor_km"]

    # ==================================
    # VALIDATION
    # ==================================

    validate_percentage(green_before, "Existing green cover")
    validate_percentage(green_after, "Proposed green cover")

    validate_percentage(roof_before, "Existing roof coverage")
    validate_percentage(roof_after, "Proposed roof coverage")

    if total_area <= 0:
        raise ValueError("Study area must be greater than zero")

    if roof_area < 0:
        raise ValueError("Eligible roof area cannot be negative")

    if corridor_length < 0:
        raise ValueError("Corridor length cannot be negative")

    if not 0 <= shade_before <= corridor_length:
        raise ValueError("Existing shaded length is invalid")

    if not 0 <= shade_after <= corridor_length:
        raise ValueError("Proposed shaded length is invalid")

    if green_after < green_before:
        raise ValueError("Proposed green cover cannot be lower than existing cover")

    if roof_after < roof_before:
        raise ValueError("Proposed roof coverage cannot be lower than existing coverage")

    if shade_after < shade_before:
        raise ValueError("Proposed shaded length cannot be lower than existing length")

    # ==================================
    # TREE PLANTATION IMPACT
    # ==================================

    green_area_before = total_area * green_before / 100

    green_area_after = total_area * green_after / 100

    additional_green_area = (
        green_area_after - green_area_before
    )

    # ==================================
    # COOL ROOF IMPACT
    # ==================================

    roof_treated_before = roof_area * roof_before / 100

    roof_treated_after = roof_area * roof_after / 100

    additional_roof_area = (
        roof_treated_after - roof_treated_before
    )

    # ==================================
    # SHADED CORRIDOR IMPACT
    # ==================================

    shade_pct_before = (
        shade_before / corridor_length * 100
        if corridor_length > 0 else 0
    )

    shade_pct_after = (
        shade_after / corridor_length * 100
        if corridor_length > 0 else 0
    )

    additional_shade = shade_after - shade_before
    # ==================================
    # ESTIMATED COOLING IMPACT
    # ==================================

    tree_cooling = additional_green_area * 0.05

    roof_cooling = additional_roof_area * 0.03

    corridor_cooling = additional_shade * 0.02

    total_estimated_cooling = (
        tree_cooling +
        roof_cooling +
        corridor_cooling
    )

    # ==================================
    # RETURN SIMULATION RESULTS
    # ==================================


    return {

        "tree_plantation": {
            "green_cover_before": green_before,
            "green_cover_after": green_after,
            "green_area_before_ha": green_area_before,
            "green_area_after_ha": green_area_after,
            "additional_green_area_ha": additional_green_area
        },

        "cool_roofs": {
            "roof_coverage_before": roof_before,
            "roof_coverage_after": roof_after,
            "roof_treated_before_ha": roof_treated_before,
            "roof_treated_after_ha": roof_treated_after,
            "additional_treated_roof_area_ha": additional_roof_area
        },

        "shaded_corridors": {
            "shaded_length_before_km": shade_before,
            "shaded_length_after_km": shade_after,
            "coverage_before_pct": shade_pct_before,
            "coverage_after_pct": shade_pct_after,
            "additional_shaded_length_km": additional_shade
        },

        "estimated_cooling": {
            "tree_cooling_c": tree_cooling,
            "roof_cooling_c": roof_cooling,
            "corridor_cooling_c": corridor_cooling,
            "total_estimated_cooling_c": total_estimated_cooling
        }

    }
    