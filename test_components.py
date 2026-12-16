
import streamlit as st
import pandas as pd
import folium
import plotly.express as px

from folium.plugins import HeatMap
from streamlit_folium import st_folium


def create_heatmap(df):

    # --------------------------------------------------
    # DATA VALIDATION
    # --------------------------------------------------

    st.subheader("Urban Heat Intelligence")

    required_columns = [
        "latitude",
        "longitude",
        "lst_c",
        "zone"
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        st.error(
            "Missing columns: " + ", ".join(missing)
        )
        return

    data = df.copy()

    for col in ["latitude", "longitude", "lst_c"]:
        data[col] = pd.to_numeric(
            data[col],
            errors="coerce"
        )

    data = data.dropna(
        subset=[
            "latitude",
            "longitude",
            "lst_c",
            "zone"
        ]
    )

    if data.empty:
        st.warning("No valid heat data available.")
        return

    data["zone"] = data["zone"].astype(str).str.strip()

    # --------------------------------------------------
    # HEAT ZONE COLOURS
    # --------------------------------------------------

    zone_colors = {
        "Low": "green",
        "Moderate": "orange",
        "High": "red",
        "Very High": "darkred"
    }

    zone_order = [
        "Low",
        "Moderate",
        "High",
        "Very High"
    ]

    available_zones = [
        zone for zone in zone_order
        if zone in data["zone"].unique()
    ]

    # --------------------------------------------------
    # SIDEBAR FILTERS
    # --------------------------------------------------

    st.sidebar.markdown("---")
    st.sidebar.subheader("Heat Map Settings")

    show_heatmap = st.sidebar.checkbox(
        "Show Heat Intensity",
        value=True,
        key="show_heat_intensity"
    )

    show_markers = st.sidebar.checkbox(
        "Show Location Markers",
        value=True,
        key="show_heat_markers"
    )

    selected_zones = st.sidebar.multiselect(
        "Select Heat Zones",
        options=available_zones,
        default=available_zones,
        key="selected_heat_zones"
    )

    # Filter the dataset

    filtered = data[
        data["zone"].isin(selected_zones)
    ].copy()

    # --------------------------------------------------
    # FILTER SUMMARY
    # --------------------------------------------------

    st.markdown("### Selected Heat Zones")

    if not selected_zones:
        st.warning(
            "Select at least one heat zone from the sidebar."
        )
        return

    selected_text = " | ".join(selected_zones)

    st.caption(
        f"Currently displaying: {selected_text}"
    )

    # --------------------------------------------------
    # TEMPERATURE OVERVIEW
    # --------------------------------------------------

    st.markdown("### Temperature Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Average LST",
        f"{filtered['lst_c'].mean():.2f} °C"
    )

    col2.metric(
        "Maximum LST",
        f"{filtered['lst_c'].max():.2f} °C"
    )

    col3.metric(
        "Minimum LST",
        f"{filtered['lst_c'].min():.2f} °C"
    )

    col4.metric(
        "Locations Shown",
        len(filtered)
    )

    # --------------------------------------------------
    # INTERACTIVE MAP
    # --------------------------------------------------

    st.markdown("### Kengeri Urban Heat Map")

    center_lat = filtered["latitude"].mean()
    center_lon = filtered["longitude"].mean()

    heat_map = folium.Map(
        location=[
            center_lat,
            center_lon
        ],
        zoom_start=14,
        tiles="OpenStreetMap"
    )

    # Heat intensity layer

    if show_heatmap:

        HeatMap(
            filtered[
                ["latitude", "longitude", "lst_c"]
            ].values.tolist(),
            radius=25,
            blur=18,
            min_opacity=0.35
        ).add_to(heat_map)

    # Location markers with zone-specific colours

    if show_markers:

        for _, row in filtered.iterrows():

            zone = row["zone"]

            color = zone_colors.get(
                zone,
                "blue"
            )

            folium.CircleMarker(
                location=[
                    row["latitude"],
                    row["longitude"]
                ],
                radius=7,
                color=color,
                fill=True,
                fill_color=color,
                fill_opacity=0.9,
                weight=2,
                popup=folium.Popup(
                    f"""
                    <b>Heat Zone:</b> {zone}<br>
                    <b>Temperature:</b> {row['lst_c']} °C
                    """,
                    max_width=250
                ),
                tooltip=f"{zone} - {row['lst_c']} °C"
            ).add_to(heat_map)

    st_folium(
        heat_map,
        width=None,
        height=550,
        use_container_width=True,
        returned_objects=[]
    )

    # Map legend

    st.markdown("**Heat Zone Colour Guide**")

    legend_cols = st.columns(4)

    legend_items = [
        ("Low", "#008000"),
        ("Moderate", "#FFA500"),
        ("High", "#FF0000"),
        ("Very High", "#8B0000")
    ]

    for col, (name, color) in zip(
        legend_cols,
        legend_items
    ):

        with col:

            st.markdown(
                f"""
                <div style="
                    background:white;
                    border:1px solid #E1ECE5;
                    border-radius:10px;
                    padding:12px;
                    text-align:center;
                    color:#173B2D;
                ">
                    <span style="
                        display:inline-block;
                        width:12px;
                        height:12px;
                        background:{color};
                        border-radius:50%;
                    "></span>
                    <b>{name}</b>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.caption(
        "The heat intensity layer is a relative visualisation "
        "of the supplied temperature values, not a calibrated "
        "satellite temperature surface."
    )

    # --------------------------------------------------
    # HEAT ZONE DISTRIBUTION GRAPH
    # --------------------------------------------------

    st.markdown("### Heat Zone Distribution")

    zone_counts = (
        filtered["zone"]
        .value_counts()
        .reindex(zone_order, fill_value=0)
        .reset_index()
    )

    zone_counts.columns = [
        "Heat Zone",
        "Number of Locations"
    ]

    zone_counts = zone_counts[
        zone_counts["Number of Locations"] > 0
    ]

    fig = px.bar(
        zone_counts,
        x="Heat Zone",
        y="Number of Locations",
        color="Heat Zone",
        color_discrete_map=zone_colors,
        title="Locations by Heat Zone",
        category_orders={
            "Heat Zone": zone_order
        }
    )

    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font_color="#173B2D",
        showlegend=False
    )

    st.plotly_chart(
        fig,
        width="stretch"
    )

    # --------------------------------------------------
    # TEMPERATURE DISTRIBUTION GRAPH
    # --------------------------------------------------

    st.markdown("### Temperature Distribution")

    temp_fig = px.histogram(
        filtered,
        x="lst_c",
        color="zone",
        color_discrete_map=zone_colors,
        nbins=15,
        title="Land Surface Temperature Distribution",
        labels={
            "lst_c": "Land Surface Temperature (°C)",
            "count": "Number of Locations"
        }
    )

    temp_fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        font_color="#173B2D"
    )

    st.plotly_chart(
        temp_fig,
        width="stretch"
    )

    # --------------------------------------------------
    # HIGH-RISK ANALYSIS
    # --------------------------------------------------

    st.markdown("### High-Risk Area Analysis")

    high_risk = filtered[
        filtered["zone"].isin(
            ["High", "Very High"]
        )
    ]

    total_locations = len(filtered)
    high_risk_count = len(high_risk)

    risk_percentage = (
        high_risk_count / total_locations
    ) * 100 if total_locations else 0

    risk_col1, risk_col2 = st.columns(2)

    risk_col1.metric(
        "High-Risk Locations",
        high_risk_count
    )

    risk_col2.metric(
        "High-Risk Percentage",
        f"{risk_percentage:.1f}%"
    )

    # --------------------------------------------------
    # COOLING RECOMMENDATIONS
    # --------------------------------------------------

    st.markdown("### Cooling Recommendations")

    recommendations = {
        "Low": (
            "Maintain existing vegetation and protect "
            "current green spaces."
        ),

        "Moderate": (
            "Increase tree cover and introduce more "
            "shaded public spaces."
        ),

        "High": (
            "Prioritise tree planting, green spaces "
            "and cool-roof solutions."
        ),

        "Very High": (
            "Prioritise dense vegetation, shaded walkways "
            "and reflective roofs in these areas."
        )
    }

    for zone in zone_order:

        if zone in selected_zones:

            count = len(
                filtered[filtered["zone"] == zone]
            )

            if count > 0:

                st.info(
                    f"**{zone} Zone ({count} locations):** "
                    f"{recommendations[zone]}"
                )

    # --------------------------------------------------
    # FILTERED LOCATION DATA
    # --------------------------------------------------

    st.markdown("### Location Data")

    st.dataframe(
        filtered,
        width="stretch",
        hide_index=True
    )

    # --------------------------------------------------
    # DOWNLOAD FILTERED DATA
    # --------------------------------------------------

    csv_data = filtered.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="Download Filtered Heat Data",
        data=csv_data,
        file_name="kengeri_heat_data.csv",
        mime="text/csv"
    )

    st.caption(
        "Verify the dataset source and measurement method "
        "before interpreting values as real-world observations."
    )
