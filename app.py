import streamlit as st
import requests
from geopy.geocoders import Nominatim
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="Route Optimizer", layout="wide")

st.title("🚗 Simple Route Optimizer")
st.write("Enter two locations to find the shortest driving distance and route.")

# 1. User Inputs
col1, col2 = st.columns(2)
with col1:
    start_point = st.text_input("Current Location", "Eiffel Tower, Paris")
with col2:
    end_point = st.text_input("Destination", "Louvre Museum, Paris")

if st.button("Find Shortest Route"):
    geolocator = Nominatim(user_agent="my_route_app")
    
    # Convert addresses to Lat/Lon
    loc1 = geolocator.geocode(start_point)
    loc2 = geolocator.geocode(end_point)

    if loc1 and loc2:
        # 2. Call the OSRM API for road-based routing
        # OSRM format: [longitude,latitude]
        url = f"http://router.project-osrm.org/route/v1/driving/{loc1.longitude},{loc1.latitude};{loc2.longitude},{loc2.latitude}?overview=full&geometries=geojson"
        
        response = requests.get(url).json()
        
        if response.get("routes"):
            # Get distance (converted from meters to km) and coordinates for the line
            route_data = response["routes"][0]
            distance_km = route_data["distance"] / 1000
            geometry = route_data["geometry"]["coordinates"]
            
            # Flip coordinates from [Lon, Lat] to [Lat, Lon] for Folium map
            route_points = [(lat, lon) for lon, lat in geometry]

            st.success(f"✅ Shortest road distance: {distance_km:.2f} km")

            # 3. Display the Map
            m = folium.Map(location=[loc1.latitude, loc1.longitude], zoom_start=13)
            folium.Marker([loc1.latitude, loc1.longitude], tooltip="Start", icon=folium.Icon(color='green')).add_to(m)
            folium.Marker([loc2.latitude, loc2.longitude], tooltip="End", icon=folium.Icon(color='red')).add_to(m)
            folium.PolyLine(route_points, color="blue", weight=5, opacity=0.7).add_to(m)
            
            st_folium(m, width=1000, height=500)
        else:
            st.error("Could not find a driving route between these points.")
    else:
        st.error("Could not find the addresses. Try being more specific (add city/country).")