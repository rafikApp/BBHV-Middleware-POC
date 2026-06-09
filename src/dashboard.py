import streamlit as st
import requests
import time
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="BBHV Monitoring",
    page_icon="🚗",
    layout="wide"
)
st.title("🚗 BBHV - Suivi Flotte Temps Réel")
dashboard_placeholder = st.empty()
print("Dashboard lancé...")
while True:
    try:
        response = requests.get("http://127.0.0.1:8000/vehicule/V-HYDRO-001", timeout=1)
        if response.status_code == 200:
            data = response.json()
            h2_level = data['energie']['niveau_h2']
            lat = data['position']['latitude']
            lon = data['position']['longitude']
            alerte = data['statut_alerte']
            v_id = data['vehicule']
            with dashboard_placeholder.container():
                kpi1, kpi2, kpi3 = st.columns([1, 1.5, 1])
                kpi1.metric(
                    label="💧 Niveau H2",
                    value=f"{h2_level} %",
                    delta="-1 %" if h2_level < 100 else "0 %"
                )
                with kpi2:
                    display_status = "NOMINAL"
                    if "CRITIQUE" in alerte:
                        display_status = "CRITIQUE"
                    elif "ATTENTION" in alerte:
                        display_status = "ATTENTION"
                    st.metric(label="⚠️ Statut Système", value=display_status)
                    if "CRITIQUE" in alerte or "ATTENTION" in alerte:
                        st.error(alerte)
                    else:
                        st.success("Aucune anomalie détectée")
                kpi3.metric(
                    label="🆔 Identifiant",
                    value=v_id,
                    delta=f"MàJ : {datetime.now().strftime('%H:%M:%S')}",
                    delta_color="off"
                )
                st.subheader("📍 Position Géographique")
                map_data = pd.DataFrame({'lat': [lat], 'lon': [lon]})
                st.map(map_data, zoom=13)
        else:
            with dashboard_placeholder.container():
                st.warning(f"L'API répond une erreur : {response.status_code}")
    except Exception as e:
        with dashboard_placeholder.container():
            st.error(f"❌ Impossible de joindre l'API (Est-elle lancée ?)")
            st.write(f"Erreur : {e}")
    time.sleep(1)