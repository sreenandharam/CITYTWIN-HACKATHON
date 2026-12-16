from pathlib import Path
from folium.plugins import HeatMap
import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
from pathlib import Path
from city_map import render_intervention_map
from cooling_simulator import simulate_cooling
from heat_risk import analyze_heat_risk


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="CityTwin | Urban Heat Intelligence",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================================================
# IMAGE URLS
# ==================================================

CITY_IMAGE = "https://images.unsplash.com/photo-1519501025264-65ba15a82390?w=1800"
GREEN_IMAGE = "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=900"
TREES_IMAGE = "https://images.unsplash.com/photo-1470252649378-9c29740c9fa8?w=900"
CITY_PARK = "https://images.unsplash.com/photo-1511497584788-876760111969?w=900"
BUILDINGS_IMAGE = "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=900"

# ==================================================
# CUSTOM GREEN THEME
# ==================================================

st.markdown("""
<style>

.stApp {
    background: #F5F8F5;
}

[data-testid="stSidebar"] {
    background-color: #143D2B;
}

[data-testid="stSidebar"] * {
    color: white;
}

.hero {
    background:
    linear-gradient(rgba(12,45,30,0.70), rgba(12,45,30,0.78)),
    url("https://images.unsplash.com/photo-1519501025264-65ba15a82390?w=1800");

    background-size: cover;
    background-position: center;
    padding: 85px 55px;
    border-radius: 20px;
    color: white;
    margin-bottom: 30px;
}

.hero h1 {
    font-size: 54px;
    color: white;
    font-weight: 800;
}

.hero h3 {
    color: #B9E5C7;
    font-size: 23px;
}

.hero p {
    font-size: 18px;
    color: white;
    max-width: 750px;
    line-height: 1.7;
}

.section-title {
    color: #174D35;
    font-size: 30px;
    font-weight: 750;
}

.subtitle {
    color: #678070;
    font-size: 16px;
}

.info-card {
    background: white;
    padding: 24px;
    border-radius: 15px;
    border-top: 4px solid #31965E;
    min-height: 155px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.05);
}

.info-card h3 {
    color: #174D35;
}

.info-card p {
    color: #65776C;
}

.feature-card {
    background: white;
    border-radius: 15px;
    padding: 15px;
    box-shadow: 0 4px 15px rgba(0,0,0,0.06);
    min-height: 240px;
}

.feature-card h3 {
    color: #174D35;
    font-size: 19px;
}

.feature-card p {
    color: #65776C;
}

.step-card {
    background: #E8F2E9;
    border-radius: 14px;
    padding: 22px;
    min-height: 150px;
}

.step-card h3 {
    color: #236343;
}

.bottom-banner {
    background: linear-gradient(110deg,#174B35,#34885A);
    padding: 35px;
    border-radius: 17px;
    color: white;
    text-align: center;
}

.bottom-banner h2 {
    color: white;
}

h1, h2, h3 {
    color: #174D35;
}

.stButton button {
    background: #26794D;
    color: white;
    border-radius: 9px;
    border: none;
    padding: 10px 25px;
    font-weight: 600;
}

.stButton button:hover {
    background: #174B35;
    color: white;
}

</style>
""", unsafe_allow_html=True)

# ==================================================
# DATA LOADING
# ==================================================

DATA_DIR = Path("data")

def load_data(filename):
    path = DATA_DIR / filename
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()

areas = load_data("areas.csv")
heat = load_data("heat_points.csv")

# ==================================================
# SESSION NAVIGATION
# ==================================================

if "page" not in st.session_state:
    st.session_state.page = "Home"

# ==================================================
# SIDEBAR
# ==================================================

st.sidebar.title("CityTwin")
st.sidebar.caption("URBAN HEAT INTELLIGENCE PLATFORM")

pages = [
    "Home",
    "Dashboard",
    "Heat Map",
    "Environmental Analysis",
    "Cooling Simulator",
    "Intervention Map",
    "Recommendations",
    "About Us"
]

selected_page = st.sidebar.radio(
    "NAVIGATION",
    pages,
    index=pages.index(st.session_state.page)
)

st.session_state.page = selected_page

st.sidebar.markdown("---")
st.sidebar.markdown("### Study Area")
st.sidebar.write("Kengeri, Bengaluru")
st.sidebar.markdown("---")
st.sidebar.caption("Smart City Environmental Intelligence")

# ==================================================
# WELCOME PAGE
# ==================================================

if st.session_state.page == "Home":

    st.markdown("""
    <div class="hero">
        <h3>URBAN HEAT INTELLIGENCE PLATFORM</h3>
        <h1>CityTwin</h1>
        <h3>Making Cities Cooler, One Neighbourhood at a Time.</h3>
        <p>
        Explore urban heat patterns, understand environmental
        conditions and discover how green infrastructure can
        transform our cities into cooler and more sustainable spaces.
        </p>
    </div>
    """, unsafe_allow_html=True)

    left, right = st.columns([1.2, 1])

    with left:
        st.markdown("## Discover a Smarter Way to Understand Cities")
        st.write("""
        CityTwin is an urban environmental intelligence platform
        that uses geographical data and interactive visualizations
        to explore urban heat conditions.

        Our platform helps users identify high-temperature regions,
        understand environmental factors and explore possible
        cooling strategies.
        """)

        if st.button("Explore CityTwin Dashboard", use_container_width=True):
            st.session_state.page = "Dashboard"
            st.rerun()

    with right:
        st.image(CITY_PARK, use_container_width=True)

    st.markdown("---")
    st.markdown('<p class="section-title">Explore Our Platform</p>',
                unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)

    with c1:
        st.image(BUILDINGS_IMAGE, use_container_width=True)
        st.markdown("### Urban Heat Mapping")
        st.write("Explore the distribution of heat across different city regions.")

    with c2:
        st.image(GREEN_IMAGE, use_container_width=True)
        st.markdown("### Environmental Analysis")
        st.write("Understand vegetation, built-up areas and environmental conditions.")

    with c3:
        st.image(TREES_IMAGE, use_container_width=True)
        st.markdown("### Sustainable Cooling")
        st.write("Explore green solutions for creating cooler urban spaces.")

# ==================================================
# MAIN DASHBOARD
# ==================================================

elif st.session_state.page == "Dashboard":

    st.markdown('<p class="section-title">CityTwin Dashboard</p>',
                unsafe_allow_html=True)

    st.markdown(
        '<p class="subtitle">Urban Heat Intelligence | Kengeri, Bengaluru</p>',
        unsafe_allow_html=True
    )

    st.markdown("---")

    st.markdown("## Project Overview")

    st.write("""
    CityTwin provides a digital perspective of urban environmental
    conditions. It combines geographical information, heat analysis
    and environmental data to help users understand how urban
    development influences local temperatures.

    The platform transforms datasets into interactive maps,
    visual insights and possible cooling strategies.
    """)

    a, b, c = st.columns(3)

    with a:
        st.image(CITY_IMAGE, use_container_width=True)
        st.markdown("### Urban Environment")
        st.write("Understand the relationship between urban spaces and heat.")

    with b:
        st.image(BUILDINGS_IMAGE, use_container_width=True)
        st.markdown("### Heat Intelligence")
        st.write("Identify and compare different heat-risk regions.")

    with c:
        st.image(GREEN_IMAGE, use_container_width=True)
        st.markdown("### Green Infrastructure")
        st.write("Explore nature-based cooling possibilities.")

    st.markdown("---")
    st.markdown("## Key Features")

    f1, f2 = st.columns(2)

    with f1:
        st.markdown("""
        <div class="info-card">
        <h3>Interactive Heat Maps</h3>
        <p>Visualize high, moderate and low heat regions through geographical data.</p>
        </div>
        """, unsafe_allow_html=True)

    with f2:
        st.markdown("""
        <div class="info-card">
        <h3>Environmental Analysis</h3>
        <p>Explore vegetation, built-up areas and environmental indicators.</p>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    f3, f4 = st.columns(2)

    with f3:
        st.markdown("""
        <div class="info-card">
        <h3>Cooling Simulator</h3>
        <p>Explore the potential impact of trees, green spaces and cool roofs.</p>
        </div>
        """, unsafe_allow_html=True)

    with f4:
        st.markdown("""
        <div class="info-card">
        <h3>Smart Recommendations</h3>
        <p>Identify possible interventions for heat-affected urban regions.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("## How CityTwin Works")

    s1, s2, s3, s4 = st.columns(4)

    steps = [
        ("01", "Data Collection", "Environmental and geographical datasets are collected."),
        ("02", "Data Processing", "Information is organized and analyzed."),
        ("03", "Visualization", "Maps and graphs reveal environmental patterns."),
        ("04", "Smart Insights", "Users explore cooling strategies and recommendations.")
    ]

    for col, step in zip([s1, s2, s3, s4], steps):
        with col:
            st.markdown(f"""
            <div class="step-card">
            <h3>{step[0]}</h3>
            <b>{step[1]}</b>
            <p>{step[2]}</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("## Study Area Data")

    if not areas.empty:
        st.dataframe(areas, use_container_width=True)
    else:
        st.info("Study area dataset will appear here when available.")

    st.markdown("""
    <div class="bottom-banner">
    <h2>Building Cooler and Greener Cities</h2>
    <p>Understanding today's urban environment to create a better tomorrow.</p>
    </div>
    """, unsafe_allow_html=True)


# ==================================================
# HEAT MAP - MEMBER 1 INTEGRATION
# ==================================================

elif st.session_state.page == "Heat Map":

    st.markdown("## Urban Heat Intelligence")
    st.write("Explore temperature patterns and identify heat-risk zones across Kengeri, Bengaluru.")

    if heat.empty:
        st.error("heat_points.csv was not found inside the data folder.")

    else:
        required_columns = ["latitude", "longitude", "lst_c", "zone"]
        missing_columns = [
            col for col in required_columns if col not in heat.columns
        ]

        if missing_columns:
            st.error(
                "Missing required columns in heat_points.csv: "
                + ", ".join(missing_columns)
            )

        else:
            heat_data = heat.copy()

            heat_data["latitude"] = pd.to_numeric(
                heat_data["latitude"], errors="coerce"
            )
            heat_data["longitude"] = pd.to_numeric(
                heat_data["longitude"], errors="coerce"
            )
            heat_data["lst_c"] = pd.to_numeric(
                heat_data["lst_c"], errors="coerce"
            )

            heat_data["zone"] = (
                heat_data["zone"].astype(str).str.strip().str.title()
            )

            heat_data = heat_data.dropna(
                subset=["latitude", "longitude", "lst_c", "zone"]
            )

            valid_zones = ["Low", "Moderate", "High", "Very High"]

            heat_data = heat_data[
                heat_data["zone"].isin(valid_zones)
            ]

            if heat_data.empty:
                st.warning("No valid heat-point records were found.")
            else:
                zone_colors = {
                    "Low": "#2ecc71",
                    "Moderate": "#3498db",
                    "High": "#f39c12",
                    "Very High": "#e74c3c"
                }

                st.markdown("### Select Heat Zones")

                selected_zones = st.multiselect(
                    "Choose the zones to display on the map",
                    options=valid_zones,
                    default=valid_zones
                )

                filtered_heat = heat_data[
                    heat_data["zone"].isin(selected_zones)
                ].copy()

                st.markdown("---")
                st.markdown("### Temperature Overview")

                avg_temp = (
                    filtered_heat["lst_c"].mean()
                    if not filtered_heat.empty else 0
                )
                max_temp = (
                    filtered_heat["lst_c"].max()
                    if not filtered_heat.empty else 0
                )
                min_temp = (
                    filtered_heat["lst_c"].min()
                    if not filtered_heat.empty else 0
                )

                m1, m2, m3, m4 = st.columns(4)

                m1.metric(
                    "Average LST",
                    f"{avg_temp:.2f} °C" if not filtered_heat.empty else "N/A"
                )
                m2.metric(
                    "Maximum LST",
                    f"{max_temp:.2f} °C" if not filtered_heat.empty else "N/A"
                )
                m3.metric(
                    "Minimum LST",
                    f"{min_temp:.2f} °C" if not filtered_heat.empty else "N/A"
                )
                m4.metric("Visible Locations", len(filtered_heat))

                st.markdown("---")
                st.markdown("### Interactive Urban Heat Map")

                if not filtered_heat.empty:

                    center = [
                        filtered_heat["latitude"].mean(),
                        filtered_heat["longitude"].mean()
                    ]

                    heat_map = folium.Map(
                        location=center,
                        zoom_start=13,
                        tiles="OpenStreetMap"
                    )

                    heat_layer_data = filtered_heat[
                        ["latitude", "longitude", "lst_c"]
                    ].values.tolist()

                    HeatMap(
                        heat_layer_data,
                        radius=20,
                        blur=15,
                        min_opacity=0.35,
                        max_zoom=18
                    ).add_to(heat_map)

                    marker_group = folium.FeatureGroup(
                        name="Heat Zone Markers"
                    )

                    for _, row in filtered_heat.iterrows():

                        zone = row["zone"]
                        color = zone_colors.get(zone, "#777777")

                        folium.CircleMarker(
                            location=[
                                row["latitude"],
                                row["longitude"]
                            ],
                            radius=7,
                            color=color,
                            weight=2,
                            fill=True,
                            fill_color=color,
                            fill_opacity=0.85,
                            popup=folium.Popup(
                                f"""
                                <b>Heat Zone:</b> {zone}<br>
                                <b>Land Surface Temperature:</b>
                                {row['lst_c']:.2f} °C<br>
                                <b>Latitude:</b> {row['latitude']}<br>
                                <b>Longitude:</b> {row['longitude']}
                                """,
                                max_width=250
                            ),
                            tooltip=f"{zone} | {row['lst_c']:.2f} °C"
                        ).add_to(marker_group)

                    marker_group.add_to(heat_map)

                    folium.LayerControl().add_to(heat_map)

                    st_folium(
                        heat_map,
                        width=None,
                        height=580,
                        key="citytwin_heat_map"
                    )

                else:
                    st.info("Select at least one heat zone to display the map.")

                st.markdown("---")
                st.markdown("### Heat Zone Distribution")

                zone_counts = (
                    heat_data["zone"]
                    .value_counts()
                    .reindex(valid_zones, fill_value=0)
                )

                chart_col, risk_col = st.columns([1.4, 1])

                with chart_col:
                    st.bar_chart(
                        zone_counts,
                        color="#31965E"
                    )

                with risk_col:
                    st.markdown("#### Heat Risk Analysis")

                    total_locations = len(heat_data)

                    high_risk = len(
                        heat_data[
                            heat_data["zone"].isin(["High", "Very High"])
                        ]
                    )

                    risk_percentage = (
                        high_risk / total_locations * 100
                        if total_locations > 0 else 0
                    )

                    st.metric("High-Risk Locations", high_risk)
                    st.metric(
                        "High-Risk Percentage",
                        f"{risk_percentage:.1f}%"
                    )

                    st.progress(int(risk_percentage))

                st.markdown("---")
                st.markdown("### Zone-wise Cooling Recommendations")

                recommendations = {
                    "Low": "Maintain existing greenery and protect current vegetation.",
                    "Moderate": "Increase roadside trees and develop small green spaces.",
                    "High": "Prioritize tree plantation, shaded walkways and cool roofs.",
                    "Very High": "Give priority to cooling interventions, dense vegetation and heat-risk monitoring."
                }

                for zone in selected_zones:
                    count = len(
                        filtered_heat[filtered_heat["zone"] == zone]
                    )

                    if count > 0:
                        st.markdown(
                            f"**{zone} Zone ({count} locations)**"
                        )
                        st.write(recommendations[zone])

                st.markdown("---")
                st.markdown("### Heat Point Dataset")

                st.dataframe(
                    filtered_heat,
                    use_container_width=True
                )

                csv_data = filtered_heat.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    label="Download Filtered Heat Data",
                    data=csv_data,
                    file_name="citytwin_filtered_heat_data.csv",
                    mime="text/csv"
                )

                st.caption(
                    "Heat-zone categories and temperature values are "
                    "displayed from the supplied dataset. Verify the "
                    "dataset's measurement source before treating them "
                    "as actual satellite observations."
                )


# ==================================================
# ENVIRONMENTAL ANALYSIS
# ==================================================


elif st.session_state.page == "Environmental Analysis":

    st.markdown("## Environmental Heat Risk Analysis")

    st.write(
        "Analyze urban heat conditions, identify high-risk locations "
        "and prioritize areas for cooling interventions."
    )

    try:
        df = analyze_heat_risk()

        # Summary metrics
        st.markdown("### Heat Risk Overview")

        total_locations = len(df)
        average_temperature = df["lst_c"].mean()
        average_risk = df["risk_score"].mean()
        high_risk_locations = df["risk_level"].isin(
            ["High", "Very High"]
        ).sum()

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("Total Locations", total_locations)
        c2.metric(
            "Average Temperature",
            f"{average_temperature:.2f} °C"
        )
        c3.metric(
            "Average Risk Score",
            f"{average_risk:.2f}/100"
        )
        c4.metric("High-Risk Locations", int(high_risk_locations))

        st.markdown("---")

        # Risk distribution
        st.markdown("### Heat Risk Distribution")

        risk_order = ["Low", "Moderate", "High", "Very High"]

        risk_counts = (
            df["risk_level"]
            .value_counts()
            .reindex(risk_order, fill_value=0)
        )

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("#### Locations by Risk Level")
            st.bar_chart(risk_counts)

        with col2:
            st.markdown("#### Temperature by Risk Level")

            temperature_summary = (
                df.groupby("risk_level")["lst_c"]
                .mean()
                .reindex(risk_order)
                .dropna()
            )

            st.bar_chart(temperature_summary)

        st.markdown("---")

        # Risk score analysis
        st.markdown("### Location Risk Scores")

        st.line_chart(
            df[["risk_score"]].reset_index(drop=True)
        )

        # Highest-risk locations
        st.markdown("### Priority Locations")

        st.dataframe(
            df[
                [
                    "latitude",
                    "longitude",
                    "lst_c",
                    "risk_level",
                    "risk_score",
                    "risk_reasons",
                    "priority_rank"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

        # Download results
        st.download_button(
            label="Download Heat Risk Results",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="heat_risk_results.csv",
            mime="text/csv"
        )

        st.success("Environmental heat risk analysis completed.")

    except Exception as error:
        st.error(f"Unable to load heat risk analysis: {error}")

# ==================================================
# RECOMMENDATIONS
# ==================================================

# ==================================================
# COOLING SIMULATOR - MEMBER 3 INTEGRATION
# ==================================================

elif st.session_state.page == "Cooling Simulator":

    st.markdown("## Urban Cooling Simulator")

    st.write("""
    Explore how tree plantation, cool roofs and shaded corridors
    can contribute to creating cooler urban spaces.
    """)

    st.info(
        "The starting values are sample baseline data for demonstration. "
        "Replace them with verified study-area measurements when available."
    )

    baseline = {
        "study_area_ha": 100.0,
        "green_cover_pct": 20.0,
        "eligible_roof_area_ha": 30.0,
        "treated_roof_pct": 10.0,
        "eligible_corridor_km": 10.0,
        "shaded_corridor_km": 2.0
    }

    st.markdown("### Adjust Proposed Interventions")

    green_after = st.slider(
        "Target Green Cover (%)",
        min_value=20,
        max_value=100,
        value=35
    )

    roof_after = st.slider(
        "Target Treated Roof Area (%)",
        min_value=10,
        max_value=100,
        value=40
    )

    corridor_after = st.slider(
        "Target Shaded Corridor Length (km)",
        min_value=2.0,
        max_value=10.0,
        value=6.0,
        step=0.5
    )

    proposed = {
        "green_cover_pct": green_after,
        "treated_roof_pct": roof_after,
        "shaded_corridor_km": corridor_after
    }

    if st.button("Run Cooling Simulation", type="primary"):

        try:
            result = simulate_cooling(baseline, proposed)

            st.success("Cooling simulation completed successfully!")

            tree = result["tree_plantation"]
            roofs = result["cool_roofs"]
            corridors = result["shaded_corridors"]
            cooling = result["estimated_cooling"]

            st.markdown("### Simulation Results")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Additional Green Area",
                f"{tree['additional_green_area_ha']:.2f} ha"
            )

            col2.metric(
                "Additional Treated Roof Area",
                f"{roofs['additional_treated_roof_area_ha']:.2f} ha"
            )

            col3.metric(
                "Additional Shaded Corridor",
                f"{corridors['additional_shaded_length_km']:.2f} km"
            )

            st.markdown("---")
            st.markdown("### Detailed Simulation Results")

            with st.expander("Tree Plantation"):
                st.json(tree)

            with st.expander("Cool Roofs"):
                st.json(roofs)

            with st.expander("Shaded Corridors"):
                st.json(corridors)

            st.markdown("---")
            st.markdown("### Estimated Cooling Impact")

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "Tree Cooling",
                f"{cooling['tree_cooling_c']:.2f} °C"
            )

            c2.metric(
                "Roof Cooling",
                f"{cooling['roof_cooling_c']:.2f} °C"
            )

            c3.metric(
                "Corridor Cooling",
                f"{cooling['corridor_cooling_c']:.2f} °C"
            )

            c4.metric(
                "Total Estimated Cooling",
                f"{cooling['total_estimated_cooling_c']:.2f} °C"
            )

            st.caption(
                "These are illustrative model estimates based on selected "
                "coefficients, not scientifically validated temperature "
                "reductions."
            )

        except (ValueError, KeyError, TypeError) as error:
            st.error(f"Simulation error: {error}")
# ==================================================
# RECOMMENDATIONS
# ==================================================

# ==================================================
# RECOMMENDATIONS
# ==================================================

elif st.session_state.page == "Recommendations":

    st.markdown("## Urban Cooling Recommendations")

    st.write("""
    CityTwin identifies heat-prone locations and suggests
    practical interventions to improve urban environmental conditions.
    """)

    st.markdown("---")

    # Recommendation overview
    st.markdown("### Recommended Cooling Strategies")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### Tree Plantation")
        st.image(
            "https://images.unsplash.com/photo-1448375240586-882707db888b",
            use_container_width=True
        )
        st.write("""
        Increase green cover in locations with high land surface
        temperatures. Trees provide shade and support urban cooling.
        """)
        st.success("Priority: High")

    with col2:
        st.markdown("### Cool Roofs")
        st.image(
            "https://images.unsplash.com/photo-1511818966892-d7d671e672a2",
            use_container_width=True
        )
        st.write("""
        Apply reflective roofing materials to reduce heat absorption
        by buildings and improve thermal comfort.
        """)
        st.warning("Priority: Medium")

    with col3:
        st.markdown("### Shaded Corridors")
        st.image(
            "https://images.unsplash.com/photo-1473448912268-2022ce9509d8",
            use_container_width=True
        )
        st.write("""
        Create shaded pedestrian routes using trees and other
        shading structures to reduce direct heat exposure.
        """)
        st.success("Priority: High")

    st.markdown("---")

    # Dynamic recommendations from Member 2
    st.markdown("### Location-Based Recommendations")

    try:

        risk_df = analyze_heat_risk()

        high_risk = risk_df[
            risk_df["risk_level"] == "Very High"
        ]

        high = risk_df[
            risk_df["risk_level"] == "High"
        ]

        moderate = risk_df[
            risk_df["risk_level"] == "Moderate"
        ]

        low = risk_df[
            risk_df["risk_level"] == "Low"
        ]

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Very High Risk", len(high_risk))
        col2.metric("High Risk", len(high))
        col3.metric("Moderate Risk", len(moderate))
        col4.metric("Low Risk", len(low))

        st.markdown("#### Very High Risk Locations")

        if not high_risk.empty:

            st.error(
                "Immediate attention recommended for these locations."
            )

            st.dataframe(
                high_risk[
                    [
                        "latitude",
                        "longitude",
                        "lst_c",
                        "risk_score",
                        "priority_rank"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

            st.markdown("""
            **Suggested actions:**
            - Prioritize tree plantation where suitable.
            - Identify buildings suitable for cool-roof interventions.
            - Introduce shaded pedestrian spaces.
            """)

        else:
            st.info("No Very High Risk locations were identified.")

        st.markdown("#### High Risk Locations")

        if not high.empty:

            st.dataframe(
                high[
                    [
                        "latitude",
                        "longitude",
                        "lst_c",
                        "risk_score",
                        "priority_rank"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )

            st.markdown("""
            **Suggested actions:**
            - Increase vegetation cover.
            - Assess roof surfaces for reflective treatments.
            - Improve shade along frequently used pedestrian routes.
            """)

        else:
            st.info("No High Risk locations were identified.")

        st.markdown("#### Moderate Risk Locations")

        if not moderate.empty:

            st.write("""
            **Suggested actions:**
            - Maintain existing trees and green spaces.
            - Monitor land surface temperature.
            - Introduce preventive shading measures.
            """)

        else:
            st.info("No Moderate Risk locations were identified.")

        st.markdown("#### Low Risk Locations")

        if not low.empty:

            st.write("""
            **Suggested actions:**
            - Preserve existing green cover.
            - Protect natural cooling areas.
            - Continue periodic temperature monitoring.
            """)

        else:
            st.info("No Low Risk locations were identified.")

    except Exception as error:

        st.warning(
            "Location-based recommendations could not be loaded. "
            f"Please check the heat-risk dataset. Details: {error}"
        )

    st.markdown("---")

    # Implementation roadmap
    st.markdown("### Suggested Implementation Roadmap")

    roadmap = [
        {
            "Stage": "Stage 1",
            "Action": "Identify high-risk locations",
            "Priority": "Immediate"
        },
        {
            "Stage": "Stage 2",
            "Action": "Plan tree plantation and cool roofs",
            "Priority": "High"
        },
        {
            "Stage": "Stage 3",
            "Action": "Develop shaded pedestrian corridors",
            "Priority": "Medium"
        },
        {
            "Stage": "Stage 4",
            "Action": "Monitor environmental improvements",
            "Priority": "Continuous"
        }
    ]

    st.dataframe(
        pd.DataFrame(roadmap),
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")

    st.markdown("### Expected Benefits")

    b1, b2, b3 = st.columns(3)

    b1.metric("Urban Green Cover", "Increase")
    b2.metric("Heat Exposure", "Reduction Goal")
    b3.metric("Urban Comfort", "Improvement Goal")

    st.caption(
        "Recommendations are planning suggestions based on the available "
        "heat-risk categories. Actual environmental outcomes require "
        "implementation and field measurements."
    )


# ==================================================
# INTERVENTION MAP - MEMBER 3 INTEGRATION
# ==================================================

elif st.session_state.page == "Intervention Map":

    st.markdown("## CityTwin Intervention Planning Map")

    st.write("""
    Plan urban cooling interventions by selecting locations
    for tree plantation, cool roofs and shaded corridors.
    """)

    render_intervention_map()


# ==================================================
# ABOUT US
# ==================================================

# ==================================================
# ABOUT US
# ==================================================

elif st.session_state.page == "About Us":

    st.markdown("## About CityTwin")
    st.markdown(
        "### Understanding urban heat. Planning cooler cities."
    )

    st.image(
        "https://mediahub.wavin.com/transform/645ab0ef-f7a7-4bd2-bee5-6b8f01cec84f/Climate-resilient-city?io=transform%3Afill%2Cwidth%3A3840",
        caption="Sustainable urban architecture with green rooftops",
        use_container_width=True
    )

    st.markdown("---")

    st.markdown("### The idea behind CityTwin")

    st.write("""
    CityTwin is an urban heat intelligence and planning platform designed
    to help understand how heat affects different locations within a city.

    By combining heat data, geographical visualisation, risk analysis and
    cooling simulations, the platform helps identify areas that need
    attention and explore possible urban cooling strategies.

    Our goal is to turn environmental data into meaningful information
    that can support better and more sustainable urban planning.
    """)

    st.markdown("---")

    st.markdown("### The urban challenge")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.image(
            "https://images.unsplash.com/photo-1519501025264-65ba15a82390?w=900",
            use_container_width=True
        )

    with col2:
        st.markdown("#### Why urban heat matters")
        st.write("""
        - Dense buildings and roads can increase heat absorption.
        - Limited green spaces reduce natural cooling.
        - Some neighbourhoods experience greater heat exposure.
        - Identifying high-risk locations is important for planning
          effective cooling interventions.
        """)

    st.markdown("---")

    st.markdown("### What CityTwin brings together")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.image(
            "https://images.unsplash.com/photo-1470252649378-9c29740c9fa8?w=700",
            use_container_width=True
        )
        st.markdown("#### Heat Intelligence")
        st.write(
            "Visualises heat distribution and identifies low, moderate, "
            "high and very high heat-risk zones."
        )

    with col2:
        st.image(
            "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=700",
            use_container_width=True
        )
        st.markdown("#### Risk Analysis")
        st.write(
            "Processes temperature information, calculates risk scores "
            "and highlights priority locations."
        )

    with col3:
        st.image(
            "https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=700",
            use_container_width=True
        )
        st.markdown("#### Cooling Strategies")
        st.write(
            "Explores tree plantation, cool roofs and shaded corridors "
            "through intervention planning and simulation."
        )

    st.markdown("---")

    st.markdown("### How our team built CityTwin")

    team_data = pd.DataFrame({
        "Team Member": [
            "Member 1",
            "Member 2",
            "Member 3",
            "Member 4"
        ],
        "Responsibility": [
            "Heatmap visualisation and heat-zone identification",
            "Heat-risk analysis, scoring and priority identification",
            "Cooling simulation, intervention mapping and database",
            "Main dashboard development and system integration"
        ]
    })

    st.table(team_data)

    st.markdown("---")

    st.markdown("### Technology behind the platform")

    tech_col1, tech_col2 = st.columns(2)

    with tech_col1:
        st.markdown("#### Development")
        st.write("""
        - Python
        - Streamlit
        - Pandas
        - Plotly
        """)

    with tech_col2:
        st.markdown("#### Mapping and Data")
        st.write("""
        - Folium
        - Streamlit-Folium
        - SQLite
        - CSV datasets
        """)

    st.markdown("---")

    st.markdown("### Our vision")

    st.image(
        "https://images.unsplash.com/photo-1511497584788-876760111969?w=1400",
        use_container_width=True
    )

    st.markdown("#### Building cooler and more sustainable urban spaces")

    st.write("""
    CityTwin aims to demonstrate how data-driven tools can support
    environmental awareness and smarter urban planning.

    By identifying heat-prone locations and exploring practical cooling
    interventions, the platform provides a foundation for creating
    greener, healthier and more climate-resilient cities.
    """)

    st.success(
        "CityTwin — Turning urban heat data into smarter planning decisions."
    )


# ==================================================
# FOOTER
# ==================================================

st.markdown("---")

st.markdown("""
<div style="text-align:center; padding:15px; color:#557363;">
<b>CityTwin</b><br>
Urban Heat Intelligence Platform<br>
Making Cities Cooler, One Neighbourhood at a Time.
</div>
""", unsafe_allow_html=True)
