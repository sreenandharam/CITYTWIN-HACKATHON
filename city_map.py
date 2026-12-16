
import streamlit as st
import folium
from streamlit_folium import st_folium

from database.database import (
    initialize_database,
    add_intervention,
    get_interventions,
    delete_intervention
)


def render_intervention_map():

    # -----------------------------------
    # INITIALIZE DATABASE
    # -----------------------------------

    initialize_database()

    # -----------------------------------
    # LOAD SAVED LOCATIONS
    # -----------------------------------

    if not st.session_state.get("locations_loaded", False):

        records = get_interventions()

        st.session_state.tree_sites = []
        st.session_state.roof_sites = []
        st.session_state.corridors = []

        for record in records:

            if record["intervention_type"] == "Tree Plantation":

                st.session_state.tree_sites.append({
                    "id": record["id"],
                    "lat": record["latitude"],
                    "lon": record["longitude"]
                })

            elif record["intervention_type"] == "Cool Roofs":

                st.session_state.roof_sites.append({
                    "id": record["id"],
                    "lat": record["latitude"],
                    "lon": record["longitude"]
                })

            elif record["intervention_type"] == "Shaded Corridor":

                st.session_state.corridors.append({
                    "id": record["id"],
                    "start": {
                        "lat": record["latitude"],
                        "lon": record["longitude"]
                    },
                    "end": {
                        "lat": record["end_latitude"],
                        "lon": record["end_longitude"]
                    }
                })

        st.session_state.corridor_start = None
        st.session_state.map_selection = None
        st.session_state.locations_loaded = True

    # -----------------------------------
    # MAP TITLE AND INTERVENTION
    # -----------------------------------

    st.subheader("📍 Intervention Locations")

    intervention = st.selectbox(
        "Choose an intervention",
        [
            "Tree Plantation",
            "Cool Roof",
            "Shaded Corridor"
        ],
        key="intervention_selector"
    )

    if intervention == "Tree Plantation":
        st.info("Click a map location to add a tree plantation site.")

    elif intervention == "Cool Roof":
        st.info("Click a building location to add a cool roof site.")

    else:
        st.info("Select two locations to create a shaded corridor.")

    # -----------------------------------
    # CREATE BENGALURU MAP
    # -----------------------------------

    city_map = folium.Map(
        location=[12.9716, 77.5946],
        zoom_start=14,
        tiles="OpenStreetMap"
    )

    # -----------------------------------
    # TREE PLANTATION MARKERS
    # -----------------------------------

    tree_layer = folium.FeatureGroup(
        name="🌳 Tree Plantation"
    )

    for i, point in enumerate(st.session_state.tree_sites):

        folium.Marker(
            [point["lat"], point["lon"]],
            tooltip=f"Tree Site {i + 1}",
            popup=f"Tree Site {i + 1}",
            icon=folium.Icon(
                color="green",
                icon="leaf",
                prefix="fa"
            )
        ).add_to(tree_layer)

    tree_layer.add_to(city_map)

    # -----------------------------------
    # COOL ROOF MARKERS
    # -----------------------------------

    roof_layer = folium.FeatureGroup(
        name="🏠 Cool Roofs"
    )

    for i, point in enumerate(st.session_state.roof_sites):

        folium.Marker(
            [point["lat"], point["lon"]],
            tooltip=f"Cool Roof Site {i + 1}",
            popup=f"Cool Roof Site {i + 1}",
            icon=folium.Icon(
                color="orange",
                icon="home",
                prefix="fa"
            )
        ).add_to(roof_layer)

    roof_layer.add_to(city_map)

    # -----------------------------------
    # SHADED CORRIDORS
    # -----------------------------------

    corridor_layer = folium.FeatureGroup(
        name="🚶 Shaded Corridors"
    )

    for i, corridor in enumerate(st.session_state.corridors):

        start = corridor["start"]
        end = corridor["end"]

        folium.PolyLine(
            [
                [start["lat"], start["lon"]],
                [end["lat"], end["lon"]]
            ],
            color="blue",
            weight=6,
            tooltip=f"Shaded Corridor {i + 1}"
        ).add_to(corridor_layer)

        folium.Marker(
            [start["lat"], start["lon"]],
            icon=folium.Icon(color="blue", icon="play"),
            tooltip=f"Corridor {i + 1} Start"
        ).add_to(corridor_layer)

        folium.Marker(
            [end["lat"], end["lon"]],
            icon=folium.Icon(color="darkblue", icon="flag"),
            tooltip=f"Corridor {i + 1} End"
        ).add_to(corridor_layer)

    # Pending corridor start
    if st.session_state.corridor_start is not None:

        start = st.session_state.corridor_start

        folium.Marker(
            [start["lat"], start["lon"]],
            icon=folium.Icon(color="purple", icon="play"),
            tooltip="Pending Corridor Start"
        ).add_to(corridor_layer)

    corridor_layer.add_to(city_map)

    # -----------------------------------
    # CURRENT SELECTED LOCATION
    # -----------------------------------

    if st.session_state.map_selection is not None:

        point = st.session_state.map_selection

        folium.CircleMarker(
            [point["lat"], point["lon"]],
            radius=9,
            color="red",
            fill=True,
            fill_opacity=1
        ).add_to(city_map)

    folium.LayerControl(collapsed=False).add_to(city_map)

    # -----------------------------------
    # DISPLAY MAP
    # -----------------------------------

    st.subheader("🗺️ Select Locations on the Map")

    map_data = st_folium(
        city_map,
        height=550,
        use_container_width=True,
        returned_objects=["last_clicked"],
        key="citytwin_integrated_map"
    )

    if map_data and map_data.get("last_clicked"):

        clicked = map_data["last_clicked"]

        new_point = {
            "lat": float(clicked["lat"]),
            "lon": float(clicked["lng"])
        }

        old_point = st.session_state.map_selection

        if (
            old_point is None
            or abs(old_point["lat"] - new_point["lat"]) > 0.0000001
            or abs(old_point["lon"] - new_point["lon"]) > 0.0000001
        ):
            st.session_state.map_selection = new_point

    # -----------------------------------
    # ADD SELECTED LOCATION
    # -----------------------------------

    if st.session_state.map_selection is not None:

        point = st.session_state.map_selection

        col1, col2 = st.columns(2)

        col1.metric("Selected Latitude", f"{point['lat']:.6f}")
        col2.metric("Selected Longitude", f"{point['lon']:.6f}")

        if st.button(
            "➕ Add Selected Location",
            type="primary",
            use_container_width=True,
            key="add_map_location"
        ):

            try:

                if intervention == "Tree Plantation":

                    sites = st.session_state.tree_sites

                    duplicate = any(
                        abs(p["lat"] - point["lat"]) < 0.00001
                        and abs(p["lon"] - point["lon"]) < 0.00001
                        for p in sites
                    )

                    if duplicate:
                        st.warning("This tree location already exists.")

                    else:

                        record_id = add_intervention(
                            "Tree Plantation",
                            point["lat"],
                            point["lon"]
                        )

                        st.session_state.tree_sites.append({
                            "id": record_id,
                            **point.copy()
                        })

                        st.success("Tree location saved to database!")

                elif intervention == "Cool Roof":

                    sites = st.session_state.roof_sites

                    duplicate = any(
                        abs(p["lat"] - point["lat"]) < 0.00001
                        and abs(p["lon"] - point["lon"]) < 0.00001
                        for p in sites
                    )

                    if duplicate:
                        st.warning("This cool roof location already exists.")

                    else:

                        record_id = add_intervention(
                            "Cool Roofs",
                            point["lat"],
                            point["lon"]
                        )

                        st.session_state.roof_sites.append({
                            "id": record_id,
                            **point.copy()
                        })

                        st.success("Cool roof location saved to database!")

                elif intervention == "Shaded Corridor":

                    if st.session_state.corridor_start is None:

                        st.session_state.corridor_start = point.copy()

                        st.success(
                            "Corridor start selected. "
                            "Now select a different endpoint."
                        )

                    else:

                        start = st.session_state.corridor_start

                        same_point = (
                            abs(start["lat"] - point["lat"]) < 0.00001
                            and abs(start["lon"] - point["lon"]) < 0.00001
                        )

                        if same_point:

                            st.warning("Choose a different endpoint.")

                        else:

                            record_id = add_intervention(
                                "Shaded Corridor",
                                start["lat"],
                                start["lon"],
                                point["lat"],
                                point["lon"]
                            )

                            st.session_state.corridors.append({
                                "id": record_id,
                                "start": start.copy(),
                                "end": point.copy()
                            })

                            st.session_state.corridor_start = None

                            st.success(
                                "Shaded corridor saved to database!"
                            )

            except (ValueError, Exception) as e:

                st.error(f"Could not save location: {e}")

            st.rerun()

    # -----------------------------------
    # SUMMARY
    # -----------------------------------

    st.divider()

    st.subheader("📋 Saved Intervention Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "🌳 Tree Sites",
        len(st.session_state.tree_sites)
    )

    col2.metric(
        "🏠 Cool Roof Sites",
        len(st.session_state.roof_sites)
    )

    col3.metric(
        "🚶 Corridors",
        len(st.session_state.corridors)
    )

    # -----------------------------------
    # DISPLAY SAVED RECORDS
    # -----------------------------------

    with st.expander("View all saved coordinates"):

        st.write("### 🌳 Tree Plantation")

        for i, p in enumerate(st.session_state.tree_sites):

            st.write(
                f"Site {i + 1} | ID: {p['id']} | "
                f"{p['lat']:.6f}, {p['lon']:.6f}"
            )

        st.write("### 🏠 Cool Roofs")

        for i, p in enumerate(st.session_state.roof_sites):

            st.write(
                f"Site {i + 1} | ID: {p['id']} | "
                f"{p['lat']:.6f}, {p['lon']:.6f}"
            )

        st.write("### 🚶 Shaded Corridors")

        for i, c in enumerate(st.session_state.corridors):

            st.write(
                f"Corridor {i + 1} | ID: {c['id']} | "
                f"Start: {c['start']['lat']:.6f}, "
                f"{c['start']['lon']:.6f} | "
                f"End: {c['end']['lat']:.6f}, "
                f"{c['end']['lon']:.6f}"
            )

    # -----------------------------------
    # DELETE INDIVIDUAL LOCATION
    # -----------------------------------

    st.divider()

    st.subheader("🗑️ Manage Saved Locations")

    all_records = get_interventions()

    if all_records:

        record_options = {
            (
                f"ID {r['id']} - {r['intervention_type']} "
                f"({r['latitude']:.5f}, {r['longitude']:.5f})"
            ): r["id"]
            for r in all_records
        }

        selected_record = st.selectbox(
            "Choose a saved location to delete",
            list(record_options.keys()),
            key="delete_record_selector"
        )

        if st.button("Delete Selected Location"):

            record_id = record_options[selected_record]

            if delete_intervention(record_id):

                st.success("Location deleted successfully!")

                st.session_state.locations_loaded = False

                st.rerun()

    else:

        st.info("No saved intervention locations yet.")
if __name__ == "__main__":
    render_intervention_map()