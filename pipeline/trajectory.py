"""
pipeline/trajectory.py
Predictive Oil Spill Drift & Trajectory Forecasting Engine.
Uses real-time meteorological/marine vectors (Open-Meteo) and Lagrangian
advection-diffusion mechanics to forecast 6h, 12h, and 24h spill movement.
"""

import requests
import math
import numpy as np
import geopandas as gpd
from shapely.affinity import translate, scale
from shapely.geometry import Point

def fetch_live_metocean_vectors(lat: float, lon: float):
    """
    Fetches real-time wind speed/direction and ocean current velocity for any
    coastal coordinate using the free, open-access Open-Meteo APIs.
    """
    wind_speed_ms = 3.5     # Fallback default (m/s)
    wind_dir_deg = 225.0    # Fallback prevailing SW wind in Niger Delta
    current_speed_ms = 0.4  # Fallback estuarine tidal drift (m/s)
    current_dir_deg = 45.0  # Fallback inward tidal flow

    try:
        # 1. Fetch live atmospheric wind data
        weather_url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}&current=wind_speed_10m,wind_direction_10m&wind_speed_unit=ms"
        )
        w_resp = requests.get(weather_url, timeout=5).json()
        if "current" in w_resp:
            wind_speed_ms = float(w_resp["current"]["wind_speed_10m"])
            wind_dir_deg = float(w_resp["current"]["wind_direction_10m"])

        # 2. Fetch live marine ocean current data
        marine_url = (
            f"https://marine-api.open-meteo.com/v1/marine?"
            f"latitude={lat}&longitude={lon}&current=ocean_current_velocity,ocean_current_direction"
        )
        m_resp = requests.get(marine_url, timeout=5).json()
        if "current" in m_resp and m_resp["current"].get("ocean_current_velocity") is not None:
            current_speed_ms = float(m_resp["current"]["ocean_current_velocity"])
            current_dir_deg = float(m_resp["current"]["ocean_current_direction"])
            
    except Exception as e:
        print(f"Metocean live fetch fallback triggered: {e}")

    return {
        "wind_speed_ms": round(wind_speed_ms, 2),
        "wind_dir_deg": round(wind_dir_deg, 1),
        "current_speed_ms": round(current_speed_ms, 2),
        "current_dir_deg": round(current_dir_deg, 1),
        "source": "Open-Meteo Live Atmospheric & Marine Feed"
    }

def compute_drift_displacement(metocean: dict, hours: int):
    """
    Calculates net East-West (dx) and North-South (dy) displacement in meters
    using standard marine oil spill transport physics:
    V_oil = V_current + (0.03 * V_wind)
    Note: Meteorological wind direction is 'coming from', so drift vector is +180 deg.
    """
    # Wind drift factor (standard 3% rule in oceanography)
    wind_drift_speed = 0.03 * metocean["wind_speed_ms"]
    wind_toward_rad = math.radians((metocean["wind_dir_deg"] + 180) % 360)
    
    # Ocean current direction (already 'going toward' in oceanographic convention)
    current_speed = metocean["current_speed_ms"]
    current_toward_rad = math.radians(metocean["current_dir_deg"])
    
    # Velocity components (East = sin, North = cos)
    vx_wind = wind_drift_speed * math.sin(wind_toward_rad)
    vy_wind = wind_drift_speed * math.cos(wind_toward_rad)
    
    vx_curr = current_speed * math.sin(current_toward_rad)
    vy_curr = current_speed * math.cos(current_toward_rad)
    
    total_vx = vx_wind + vx_curr
    total_vy = vy_wind + vy_curr
    
    seconds = hours * 3600
    dx_meters = total_vx * seconds
    dy_meters = total_vy * seconds
    
    net_speed_kmh = math.hypot(total_vx, total_vy) * 3.6
    net_bearing_deg = (math.degrees(math.atan2(total_vx, total_vy)) + 360) % 360
    
    return dx_meters, dy_meters, round(net_speed_kmh, 2), round(net_bearing_deg, 1)

def forecast_spill_trajectories(spill_gdf: gpd.GeoDataFrame, horizons: list = [6, 12, 24]):
    """
    Projects the detected spill polygon forward across multiple time horizons,
    accounting for both advection (drift) and turbulent diffusion (slick spreading).
    """
    centroid = spill_gdf.geometry.iloc[0].centroid
    metocean = fetch_live_metocean_vectors(centroid.y, centroid.x)
    
    # Project to metric UTM Zone 32N (EPSG:32632) for exact meter displacement
    spill_utm = spill_gdf.to_crs(epsg=32632)
    base_poly = spill_utm.geometry.iloc[0]
    
    forecasts = []
    
    for hr in horizons:
        dx, dy, speed_kmh, bearing = compute_drift_displacement(metocean, hr)
        
        # Turbulent diffusion spreading factor (~8% radial expansion per 6 hours)
        spread_factor = 1.0 + (0.08 * (hr / 6.0))
        
        # Scale outward from centroid (diffusion) then shift by dx, dy (advection)
        spread_poly = scale(base_poly, xfact=spread_factor, yfact=spread_factor, origin='center')
        drifted_poly = translate(spread_poly, xoff=dx, yoff=dy)
        
        forecast_gdf = gpd.GeoDataFrame(
            {"horizon_hours": [hr], "drift_speed_kmh": [speed_kmh], "bearing_deg": [bearing]},
            geometry=[drifted_poly],
            crs="EPSG:32632"
        ).to_crs(epsg=4326)
        
        forecasts.append({
            "horizon_hours": hr,
            "gdf": forecast_gdf,
            "area_sq_km": round(drifted_poly.area / 1_000_000, 3),
            "drift_speed_kmh": speed_kmh,
            "bearing_deg": bearing
        })
        
    return forecasts, metocean

if __name__ == "__main__":
    from exposure import create_sample_spill_polygon
    spill = create_sample_spill_polygon()
    trajectories, weather = forecast_spill_trajectories(spill)
    print("Live Metocean Conditions:", weather)
    for t in trajectories:
        print(f"T+{t['horizon_hours']}h -> Area: {t['area_sq_km']} km² | Drift: {t['drift_speed_kmh']} km/h @ {t['bearing_deg']}°")