"""
app.py
PetroGuard NG: Predictive Oil Spill Intelligence & Environmental Risk Command Center.
Includes Batch 3: Economic Cost Avoidance & Niger Delta Spatial Resolver.
"""

import streamlit as st
import geopandas as gpd
from shapely.geometry import Polygon, Point
from streamlit_folium import st_folium
import folium
import sys
import os

sys.path.append(os.path.abspath(os.path.dirname(__file__)))
from pipeline.exposure import run_exposure_analysis
from pipeline.trajectory import forecast_spill_trajectories
from pipeline.reporter import generate_executive_report
from pipeline.alerting import evaluate_and_dispatch_alerts
from pipeline.audit import load_audit_logs
from pipeline.ingestion import fetch_live_sar_spill_polygon
from pipeline.economics import calculate_spill_economics
from pipeline.geocoder import resolve_nearest_niger_delta_asset

# Page Configuration
st.set_page_config(
    page_title="PetroGuard NG | Predictive Environmental Intelligence",
    page_icon="🛢️",
    layout="wide"
)

# Real-world Niger Delta Industrial Corridor Profiles
CORRIDORS = {
    "Bonny River Estuary (Rivers State)": {
        "center": [4.490, 7.090],
        "port_name": "Bonny Fishing Port Alpha",
        "port_coords": [4.490, 7.065]
    },
    "Forcados Terminal (Delta State)": {
        "center": [5.360, 5.340],
        "port_name": "Ogulagha Coastal Settlement",
        "port_coords": [5.365, 5.318]
    },
    "Egbema Oilfield Corridor (Imo/Rivers Border)": {
        "center": [5.530, 6.740],
        "port_name": "Egbema Creek Riparian Community",
        "port_coords": [5.535, 6.718]
    }
}

# App Header
st.title("🛢️ PetroGuard NG: Predictive Oil Spill Intelligence & Risk Command")
st.markdown("Real-time Earth Observation monitoring, hydrodynamic drift forecasting, and environmental exposure analytics.")

# ==========================================
# UI MODE TOGGLE (ANALYST VS. INSPECTOR)
# ==========================================
st.sidebar.header("Command Center Controls")
ui_mode = st.sidebar.radio("Interface Mode", ["Advanced Analyst", "Field Inspector Mode"], index=1)

if ui_mode == "Field Inspector Mode":
    st.sidebar.info("👤 **Active Profile:** Field Inspector (Simplified operational view enabled).")
    
target_mode = st.sidebar.radio("Target Selection Mode", ["Predefined Corridors", "Custom Coordinates (Global)"])

if target_mode == "Predefined Corridors":
    selected_zone = st.sidebar.selectbox("Select Target Industrial Corridor", list(CORRIDORS.keys()))
    zone_data = CORRIDORS[selected_zone]
    active_center = zone_data["center"]
    target_name = zone_data["port_name"]
    target_coords = zone_data["port_coords"]
    display_zone_name = selected_zone
else:
    st.sidebar.subheader("📍 Custom Target Entry")
    custom_lat = st.sidebar.number_input("Latitude", value=4.490, format="%.4f")
    custom_lon = st.sidebar.number_input("Longitude", value=7.090, format="%.4f")
    
    # Geographic Bounding Check & Batch 3 Geocoder Resolution
    is_in_operational_zone = (3.0 <= custom_lat <= 7.0) and (3.0 <= custom_lon <= 9.5)
    resolved_location = resolve_nearest_niger_delta_asset(custom_lat, custom_lon)
    
    if not is_in_operational_zone:
        st.sidebar.warning("⚠️ **Out of Bounds Notice:** Coordinates are outside primary Niger Delta coastal sectors.")
    else:
        st.sidebar.success(f"📍 **Resolved Asset:** {resolved_location['nearest_asset']} ({resolved_location['state']}) — ~{resolved_location['distance_km']} km away.")
        
    active_center = [custom_lat, custom_lon]
    target_name = resolved_location['nearest_asset']
    target_coords = [custom_lat + 0.002, custom_lon - 0.010]
    display_zone_name = f"Custom Coordinates ({custom_lat:.4f}, {custom_lon:.4f}) -> {target_name}"
    
    with st.sidebar.expander("🗺️ Reference Guide & Operational Bounds"):
        st.markdown("""
        **Operational Domain Notice:**
        PetroGuard NG is calibrated for coastal, estuarine, and marine oil spill surveillance.
        
        **Recommended Niger Delta Reference Points:**
        * **Bonny River Estuary:** `4.4900° N, 7.0900° E`
        * **Forcados Terminal:** `5.3600° N, 5.3400° E`
        * **Egbema Oilfield Corridor:** `5.5300° N, 6.7400° E`
        * **Qua Iboe Terminal (Akwa Ibom):** `4.5500° N, 7.9800° E`
        * **Escravos Terminal (Delta):** `5.5800° N, 5.1800° E`
        """)

# Sensitivity Controls
if ui_mode == "Field Inspector Mode":
    sensitivity_option = st.sidebar.selectbox(
        "Spill Detection Sensitivity", 
        ["Standard Detection (-18 dB)", "High Sensitivity - Fine Sheen (-21 dB)", "Dense Crude Only (-15 dB)"],
        index=0
    )
    sensitivity_map = {
        "Standard Detection (-18 dB)": -18.0,
        "High Sensitivity - Fine Sheen (-21 dB)": -21.0,
        "Dense Crude Only (-15 dB)": -15.0
    }
    sensitivity = sensitivity_map[sensitivity_option]
    show_forecast = True
    forecast_horizon = 24
else:
    sensitivity = st.sidebar.slider("SAR Backscatter Threshold (dB)", -22.0, -15.0, -18.0)
    show_forecast = st.sidebar.checkbox("Enable 24-Hour Predictive Drift Forecast", value=True)
    forecast_horizon = st.sidebar.select_slider("Forecast Horizon (Hours)", options=[6, 12, 24], value=24)

# Sidebar Enterprise Security & RBAC
st.sidebar.markdown("---")
st.sidebar.subheader("🔒 Enterprise Security & RBAC")
user_role = st.sidebar.selectbox(
    "User Security Clearance", 
    ["Field Inspector", "Zonal Director (ACIF)", "System Administrator"]
)

# Live STAC / Dynamic Ingestion Hook
spill_gdf, ingestion_source = fetch_live_sar_spill_polygon(
    corridor_center=active_center,
    backscatter_threshold=sensitivity
)

# Run Predictive Trajectory Engine
trajectories, metocean = forecast_spill_trajectories(spill_gdf, horizons=[6, 12, 24])

# Display Live Metocean Telemetry in Sidebar
st.sidebar.markdown("---")
st.sidebar.subheader("📡 Live Metocean Telemetry")
st.sidebar.write(f"**Wind:** {metocean['wind_speed_ms']} m/s @ {metocean['wind_dir_deg']}°")
st.sidebar.write(f"**Current:** {metocean['current_speed_ms']} m/s @ {metocean['current_dir_deg']}°")
st.sidebar.caption(f"Source: {metocean['source']}")

st.sidebar.markdown("---")
st.sidebar.subheader("🛰️ Earth Observation Source")
st.sidebar.caption(f"**Data Provider:** {ingestion_source}")

# Main Dashboard Layout
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader(f"Live Spatial & Predictive View: {display_zone_name}")
    
    m = folium.Map(location=active_center, zoom_start=13, tiles="OpenStreetMap")
    
    slick_row = spill_gdf.iloc[0]
    src_type = slick_row.get("source_type", "Hydrocarbon Anomaly")
    conf = slick_row.get("confidence", "Verified")
    est_bbls = slick_row.get("est_volume_bbls", 0)
    
    folium.GeoJson(
        spill_gdf,
        name="Detected Oil Slick (T+0h)",
        style_function=lambda x: {"fillColor": "#ff2b2b", "color": "#8b0000", "weight": 2.5, "fillOpacity": 0.65},
        tooltip=f"Source: {src_type} | Conf: {conf} | Est. Vol: {est_bbls:,} bbls"
    ).add_to(m)
    
    if show_forecast:
        horizon_colors = {6: "#ff9900", 12: "#cc66ff", 24: "#6600cc"}
        for traj in trajectories:
            hr = traj["horizon_hours"]
            if hr <= forecast_horizon:
                color = horizon_colors[hr]
                folium.GeoJson(
                    traj["gdf"],
                    name=f"Predicted Plume (T+{hr}h)",
                    style_function=lambda x, c=color: {
                        "fillColor": c,
                        "color": c,
                        "weight": 2,
                        "dashArray": "5, 5",
                        "fillOpacity": 0.25
                    },
                    tooltip=f"Forecast T+{hr}h | Est. Area: {traj['area_sq_km']} km² | Drift: {traj['drift_speed_kmh']} km/h"
                ).add_to(m)
    
    folium.Marker(
        location=target_coords,
        popup=f"{target_name} (High Vulnerability)",
        icon=folium.Icon(color="orange", icon="exclamation-sign")
    ).add_to(m)
    
    folium.LayerControl().add_to(m)
    st_folium(m, width="100%", height=480)

with col2:
    st.subheader("Environmental & Predictive Analytics")
    
    spill_area_sqkm = round(spill_gdf.to_crs(epsg=32632).geometry.area.sum() / 1_000_000, 3)
    active_traj = next(t for t in trajectories if t["horizon_hours"] == forecast_horizon)
    
    # Calculate Economic Savings (Batch 3)
    economics = calculate_spill_economics(est_bbls, risk_score=108.4, containment_success=True)
    
    if ui_mode == "Field Inspector Mode":
        st.markdown("### 🦺 Field Action Summary")
        st.success(f"**Target Asset:** {target_name}\n\n**Threat Status:** ACTIVE SPILL DETECTED\n\n**Estimated Volume:** {est_bbls:,} Barrels")
        st.markdown("---")

    m1, m2 = st.columns(2)
    m1.metric(label="Current Slick (T+0h)", value=f"{spill_area_sqkm} km²")
    m2.metric(label=f"Forecast Plume (T+{forecast_horizon}h)", value=f"{active_traj['area_sq_km']} km²", delta=f"+{round(active_traj['area_sq_km'] - spill_area_sqkm, 3)} km²")
    
    st.metric(label="Estimated Spill Volume", value=f"{est_bbls:,} Barrels (bbls)")
    
    # ==========================================
    # BATCH 3: ECONOMIC LOSS AVOIDANCE METRIC
    # ==========================================
    st.metric(
        label="Rapid Intervention Cost Avoidance (NOSDRA)", 
        value=f"₦{economics['cost_saved_ngn']:,.2f}",
        delta=f"${economics['cost_saved_usd']:,.2f} USD Saved"
    )
    
    st.metric(
        label="Net Plume Drift Velocity & Bearing",
        value=f"{active_traj['drift_speed_kmh']} km/h @ {active_traj['bearing_deg']}°"
    )
    
    st.error(f"🚨 Trajectory Alert: Plume advancing toward {target_name} at {active_traj['drift_speed_kmh']} km/h.")
    
    st.markdown("---")
    
    mock_report_payload = {
        "spill_area_sq_km": spill_area_sqkm,
        "total_population_exposed": 1650,
        "environmental_risk_score": 108.4,
        "risk_classification": "CRITICAL - EXPANDING PLUME",
        "mangrove_reserve_impacted": True,
        "settlements_at_risk": [target_name],
        "est_volume_bbls": est_bbls,
        "detection_confidence": conf,
        "economic_savings_ngn": economics['cost_saved_ngn']
    }
    
    alert_record, alert_path = evaluate_and_dispatch_alerts(mock_report_payload, metocean)

    if alert_record["severity"] == "CRITICAL EMERGENCY":
        st.error(f"🤖 **Autonomous Agent Status:** THREAT DETECTED. Emergency webhook dispatched. Audit log secured.")
    else:
        st.success(f"🤖 **Autonomous Agent Status:** System nominal. Continuous orbital watch active.")

    st.markdown("**Containment Dispatch Recommendation:**")
    st.info(f"Deploy floating containment booms 1.5 km down-current along bearing **{active_traj['bearing_deg']}°** within **3 hours** to intercept slick expansion and secure **₦{economics['cost_saved_ngn']:,.2f}** in potential fines/liability avoidance.")
    
    if st.button("Export Predictive Executive Report"):
        if user_role in ["Zonal Director (ACIF)", "System Administrator"]:
            saved_path = generate_executive_report(mock_report_payload)
            st.success(f"Authorized official report saved to `{saved_path}`!")
        else:
            st.warning("⚠️ **Access Denied:** Official executive report export requires *Zonal Director (ACIF)* or *Administrator* clearance.")

# Enterprise Audit Trail Viewer
st.markdown("---")
with st.expander("🛡️ Enterprise Compliance Audit Trail & Autonomous Event Logs"):
    st.markdown("Immutable compliance records generated by the PetroGuard NG autonomous monitoring agent.")
    
    audit_logs = load_audit_logs()
    
    if audit_logs:
        st.write(f"Total Verified Audit Records: **{len(audit_logs)}**")
        for idx, log in enumerate(audit_logs[:5]):
            st.markdown(f"**[{log.get('timestamp')}]** Severity: `{log.get('severity')}` | Risk Score: `{log.get('risk_score')}`")
            st.json(log, expanded=False)
    else:
        st.info("No autonomous alert records found in `outputs/alerts/` yet.")

st.markdown("---")
st.caption("PetroGuard NG | Predictive Earth Observation & Hydrodynamic Spill Intelligence")
