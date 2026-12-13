from __future__ import annotations

import folium
import pandas as pd
from streamlit_folium import st_folium


SYNTHETIC_LOCATIONS = pd.DataFrame(
    [
        {"complaint_id": "C101", "city": "Synthetic Bengaluru", "latitude": 12.9716, "longitude": 77.5946},
        {"complaint_id": "C102", "city": "Synthetic Hyderabad", "latitude": 17.3850, "longitude": 78.4867},
        {"complaint_id": "C103", "city": "Synthetic Chennai", "latitude": 13.0827, "longitude": 80.2707},
    ]
)


def render_map() -> None:
    fmap = folium.Map(location=[15.2, 78.2], zoom_start=5, tiles="CartoDB positron")
    for row in SYNTHETIC_LOCATIONS.to_dict("records"):
        folium.CircleMarker(
            location=[row["latitude"], row["longitude"]],
            radius=9,
            color="#f59e0b",
            fill=True,
            fill_opacity=0.85,
            popup=f'{row["complaint_id"]} — {row["city"]}',
            tooltip=row["city"],
        ).add_to(fmap)
    st_folium(fmap, height=430, use_container_width=True, returned_objects=[])
