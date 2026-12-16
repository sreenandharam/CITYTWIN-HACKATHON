
import streamlit as st
import pandas as pd
import folium
from folium.plugins import HeatMap
from streamlit_folium import st_folium

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CityTwin - Urban Heat Intelligence",
    page_icon="🌍",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .main-title {
        font-size: 42px;
        font-weight: 700;
        margin-bottom: 0px;
    }

    .sub-title {
        font-size: 22px;
        color: #A0AEC0;
        margin-top: 5px;
    }

    .section-gap {
        padding-top: 15px;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">CityTwin</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="sub-title">'
    'Urban Heat Intelligence and Cooling Solutions'
    '</div>',
    unsafe_allow_html=True
)

st.write(
    "Explore Land Surface Temperature (LST) "
    "distribution across the selected Bengaluru study area."
)

st.info(
    "Dataset status: Simulated sample data for prototype testing. "
    "These values are not verified satellite measurements."
)

# --------------------------------------------------
# LOAD DATASET
# --------------------------------------------------

@st.cache_data
def load_data():
    return pd.read_csv("data/heat_points.csv")


try:
    df = load_data()

except FileNotFoundError:
    st.error(
        "Dataset not found. Please check whether "
        "data/heat_points.csv exists."
    )
    st.stop()

# --------------------------------------------------
# DATA VALIDATION
# --------------------------------------------------

required_columns = [
    "latitude",
    "longitude",
    "lst_c",
    "zone"
]

if not all(col in df.columns for col in required_columns):
    st.error("Dataset is missing required columns.")
    st.stop()

if df[required_columns].isnull().any().any():
    st.error("Dataset contains missing values.")
    st.stop()

if df.empty:
    st.error("Dataset is empty.")
    st.stop()

numeric_columns = ["latitude", "longitude", "lst_c"]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

if df[numeric_columns].isnull().any().any():
    st.error("Invalid numeric values found in the dataset.")
    st.stop()

if not df["latitude"].between(-90, 90).all():
    st.error("Invalid latitude values found.")
    st.stop()

if not df["longitude"].between(-180, 180).all():
    st.error("Invalid longitude values found.")
    st.stop()

# --------------------------------------------------
# SIDEBAR SETTINGS
# --------------------------------------------------

st.sidebar.header("Map Settings")

show_heatmap = st.sidebar.checkbox(
    "Show relative heat layer",
    value=True
)

show_markers = st.sidebar.checkbox(
    "Show location points",
    value=True
)

st.sidebar.divider()

st.sidebar.header("Heat Zone Filters")

all_zones = [
    "Low",
    "Moderate",
    "High",
    "Very High"
]

available_zones = [
    zone for zone in all_zones
    if zone in df["zone"].unique()
]

selected_zones = st.sidebar.multiselect(
    "Select Heat Zones",
    options=available_zones,
    default=available_zones
)

filtered_df = df[
    df["zone"].isin(selected_zones)
].copy()

# --------------------------------------------------
# EMPTY FILTER VALIDATION
# --------------------------------------------------

if filtered_df.empty:
    st.warning(
        "No locations match the selected heat zones. "
        "Please select at least one zone."
    )
    st.stop()

# --------------------------------------------------
# TEMPERATURE OVERVIEW
# --------------------------------------------------

st.divider()

st.header("Temperature Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Average LST",
    f"{filtered_df['lst_c'].mean():.1f} °C"
)

col2.metric(
    "Maximum LST",
    f"{filtered_df['lst_c'].max():.1f} °C"
)

col3.metric(
    "Minimum LST",
    f"{filtered_df['lst_c'].min():.1f} °C"
)

col4.metric(
    "Locations Shown",
    f"{len(filtered_df)} / {len(df)}"
)

# --------------------------------------------------
# INTERACTIVE URBAN HEAT MAP
# --------------------------------------------------

st.divider()

st.header("Interactive Urban Heat Map")

st.caption(
    "Explore temperature distribution across the study area. "
    "Click or hover over coloured circles to view location details."
)

center = [
    filtered_df["latitude"].mean(),
    filtered_df["longitude"].mean()
]

m = folium.Map(
    location=center,
    zoom_start=14,
    tiles="OpenStreetMap",
    control_scale=True
)

# HEAT LAYER

if show_heatmap:

    heat_data = filtered_df[
        ["latitude", "longitude", "lst_c"]
    ].values.tolist()

    HeatMap(
        heat_data,
        radius=28,
        blur=22,
        min_opacity=0.45
    ).add_to(m)

# HEAT ZONE COLOURS

zone_colors = {
    "Low": "#2ecc71",
    "Moderate": "#3498db",
    "High": "#f39c12",
    "Very High": "#e74c3c"
}

# LOCATION MARKERS

if show_markers:

    for _, row in filtered_df.iterrows():

        color = zone_colors.get(
            row["zone"],
            "#808080"
        )

        popup_html = f"""
        <div style="width:200px">
            <b>Temperature:</b> {row['lst_c']:.1f} °C<br>
            <b>Heat Zone:</b> {row['zone']}<br>
            <b>Latitude:</b> {row['latitude']:.5f}<br>
            <b>Longitude:</b> {row['longitude']:.5f}
        </div>
        """

        folium.CircleMarker(
            location=[
                row["latitude"],
                row["longitude"]
            ],
            radius=9,
            color="#222222",
            weight=1.5,
            fill=True,
            fill_color=color,
            fill_opacity=0.9,
            popup=folium.Popup(
                popup_html,
                max_width=250
            ),
            tooltip=(
                f"{row['zone']} - "
                f"{row['lst_c']:.1f} °C"
            )
        ).add_to(m)

# DISPLAY MAP

st_folium(
    m,
    width=None,
    height=600,
    use_container_width=True,
    returned_objects=[]
)

st.caption(
    "Note: The heat gradient is a relative visualization "
    "of the supplied temperature points, not a calibrated "
    "satellite temperature surface."
)

# --------------------------------------------------
# HEAT ZONE DISTRIBUTION
# --------------------------------------------------

st.divider()

st.header("Heat Zone Distribution")

zone_summary = (
    filtered_df["zone"]
    .value_counts()
    .reindex(all_zones, fill_value=0)
    .rename_axis("Heat Zone")
    .reset_index(name="Locations")
)

st.bar_chart(
    zone_summary,
    x="Heat Zone",
    y="Locations",
    width="stretch"
)

st.caption(
    "Number of monitored locations in each temperature risk category."
)

# --------------------------------------------------
# HEAT RISK ANALYSIS
# --------------------------------------------------

st.divider()

st.header("Heat Risk Analysis")

total_locations = len(filtered_df)

risk_zones = ["High", "Very High"]

high_risk_count = filtered_df[
    filtered_df["zone"].isin(risk_zones)
].shape[0]

risk_percentage = (
    high_risk_count / total_locations
) * 100

col1, col2 = st.columns(2)

col1.metric(
    "High-Risk Locations",
    high_risk_count
)

col2.metric(
    "High-Risk Location Percentage",
    f"{risk_percentage:.1f}%"
)

st.progress(
    risk_percentage / 100
)

st.caption(
    "High-risk percentage represents the share of monitored "
    "locations classified as High or Very High."
)

# --------------------------------------------------
# COOLING RECOMMENDATIONS
# --------------------------------------------------

st.divider()

st.header("Cooling Recommendations")

recommendations = {
    "Low": (
        "Maintain existing vegetation and protect "
        "current green spaces."
    ),

    "Moderate": (
        "Increase tree plantation and introduce "
        "shaded pedestrian pathways."
    ),

    "High": (
        "Prioritize roadside trees, shaded public areas "
        "and reflective roofing."
    ),

    "Very High": (
        "Prioritize urban greening, cool roofs, "
        "cool pavements and targeted cooling interventions."
    )
}

for zone in all_zones:

    zone_data = filtered_df[
        filtered_df["zone"] == zone
    ]

    if not zone_data.empty:

        with st.expander(
            f"{zone} Heat Zone - "
            f"{len(zone_data)} Locations"
        ):

            st.write(
                recommendations[zone]
            )

            st.write(
                f"Average temperature: "
                f"{zone_data['lst_c'].mean():.1f} °C"
            )

# --------------------------------------------------
# TEMPERATURE DATASET
# --------------------------------------------------

st.divider()

st.header("Temperature Dataset")

st.dataframe(
    filtered_df,
    width="stretch",
    hide_index=True
)

# --------------------------------------------------
# CSV DOWNLOAD
# --------------------------------------------------

csv_bytes = filtered_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download Filtered CSV",
    data=csv_bytes,
    file_name="citytwin_heat_points.csv",
    mime="text/csv",
    width="content"
)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "CityTwin Prototype | Urban Heat Intelligence "
    "| Simulated Dataset | Bengaluru Study Area"
)
