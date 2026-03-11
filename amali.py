import streamlit as st
import pandas as pd
import numpy as np
import folium
from streamlit_folium import folium_static
from pyproj import Transformer

# 1. Page Configuration
st.set_page_config(page_title="Sistem Survey Lot PUO", layout="wide", page_icon="🏗️")

# 2. Access Control
def check_password():
    if "password_correct" not in st.session_state:
        st.session_state["password_correct"] = False
    
    if not st.session_state["password_correct"]:
        st.title("🏗️ SISTEM SURVEY LOT - LOG MASUK")
        user = st.text_input("Username")
        pw = st.text_input("Password", type="password")
        users = {"REUVINA": "puo123", "admin": "survey2026", "lecturer": "civil2026"}
        
        if st.button("Masuk"):
            if user in users and pw == users[user]:
                st.session_state["password_correct"] = True
                st.rerun()
            else:
                st.error("Username atau Password salah!")
        return False
    return True

if check_password():
    st.title("📍 SISTEM SURVEY LOT")
    st.markdown("### Politeknik Ungku Omar - Jabatan Kejuruteraan Awam")
    
    with st.sidebar:
        st.info("👤 *Surveyor:* REUVINA A/P SANTHANASAMY")
        if st.button("Log Keluar"):
            st.session_state["password_correct"] = False
            st.rerun()

    # 3. Calculation Functions
    def calc_area(x, y):
        # Shoelace Formula for Area
        return 0.5 * np.abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))

    def calc_perimeter(x, y):
        # Pythagorean theorem: sqrt(dx^2 + dy^2)
        dx = np.diff(np.append(x, x[0]))
        dy = np.diff(np.append(y, y[0]))
        return np.sum(np.sqrt(dx**2 + dy**2))

    try:
        # 4. Load Data
        df = pd.read_csv("point.csv")
        
        area = calc_area(df['E'].values, df['N'].values)
        perimeter = calc_perimeter(df['E'].values, df['N'].values)

        # Dashboard Metrics
        c1, c2, c3 = st.columns(3)
        c1.metric("Jumlah Stesen", len(df))
        c2.metric("Perimeter Keseluruhan", f"{perimeter:.3f} m")
        c3.metric("Luas Lot", f"{area:.3f} m²")

        st.divider()

        tab1, tab2 = st.tabs(["📊 Jadual & Analisis", "🌍 Peta Satelit"])

        with tab1:
            st.subheader("Data Koordinat Cassini (Perak)")
            st.dataframe(df, use_container_width=True)

        with tab2:
            st.subheader("Visualisasi Imej Satelit (Google Satellite)")
            # Transform Cassini Perak (EPSG:3129) to WGS84 (EPSG:4326)
            transformer = Transformer.from_crs("EPSG:3129", "EPSG:4326", always_xy=True)
            lon, lat = transformer.transform(df['E'].values, df['N'].values)
            
            # Create Map
            m = folium.Map(location=[lat.mean(), lon.mean()], zoom_start=19, 
                          tiles='https://mt1.google.com/vt/lyrs=s&x={x}&y={y}&z={z}', 
                          attr='Google Satellite')

            # Draw Boundary Polygon
            pts = list(zip(lat, lon))
            folium.Polygon(locations=pts, color="yellow", weight=3, fill=True, fill_opacity=0.3).add_to(m)

            # Add Markers
            for i in range(len(df)):
                folium.Marker([lat[i], lon[i]], popup=f"STN {df['STN'].iloc[i]}").add_to(m)

            folium_static(m, width=1000)

    except Exception as e:
        st.error(f"Sila pastikan fail 'point.csv' wujud dalam folder. Ralat: {e}")