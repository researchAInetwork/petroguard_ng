"""
pipeline/exposure.py
Calculates environmental vulnerability, mangrove exposure, and proximity
to local settlements for detected oil spill zones using GeoPandas.
"""

import geopandas as gpd
from shapely.geometry import Polygon, Point
import pandas as pd

def create_sample_spill_polygon():
    """Creates a sample polygon representing a detected oil spill in a coastal estuary."""
    # Coordinates representing a simulated spill patch near an estuary
    poly_coords = [
        (7.080, 4.480), (7.100, 4.480), (7.105, 4.500), (7.075, 4.500), (7.080, 4.480)
    ]
    spill_poly = Polygon(poly_coords)
    return gpd.GeoDataFrame({"id": [1], "geometry": [spill_poly]}, crs="EPSG:4326")

def load_mock_environmental_assets():
    """
    Creates mock geospatial layers for sensitive assets:
    - Mangrove reserves
    - Local fishing settlements / communities
    - Water intakes
    """
    # Mangrove polygon nearby
    mangrove_poly = Polygon([
        (7.070, 4.470), (7.110, 4.470), (7.110, 4.485), (7.070, 4.485), (7.070, 4.470)
    ])
    
    # Settlement points nearby
    settlements = [
        {"name": "Bonny Fishing Port Alpha", "population": 450, "geometry": Point(7.065, 4.490)},
        {"name": "Estuary Settlement Beta", "population": 1200, "geometry": Point(7.115, 4.495)}
    ]
    
    mangroves_gdf = gpd.GeoDataFrame({"asset_type": ["Mangrove Reserve"], "geometry": [mangrove_poly]}, crs="EPSG:4326")
    settlements_gdf = gpd.GeoDataFrame(settlements, crs="EPSG:4326")
    
    return mangroves_gdf, settlements_gdf

def run_exposure_analysis(spill_gdf):
    """
    Performs spatial overlays (intersections and buffer distances) to compute
    risk scores and impact metrics.
    """
    print("Running spatial exposure and vulnerability analysis...")
    mangroves, settlements = load_mock_environmental_assets()
    
    # Project to a metric CRS (e.g., UTM zone 32N for southern Nigeria) for accurate area calculation in square kilometers
    spill_proj = spill_gdf.to_crs("EPSG:32632")
    spill_area_sqkm = spill_proj.geometry.area.sum() / 1_000_000
    
    # Check intersection with mangroves
    mangrove_intersect = gpd.overlay(spill_gdf, mangroves, how='intersection')
    mangrove_impacted = not mangrove_intersect.empty
    
    # Check affected settlements within proximity (e.g., 2km buffer)
    spill_buffer = spill_gdf.to_crs("EPSG:32632").buffer(2000).to_crs("EPSG:4326")
    buffer_gdf = gpd.GeoDataFrame(geometry=spill_buffer, crs="EPSG:4326")
    
    affected_settlements = gpd.sjoin(settlements, buffer_gdf, how="inner", predicate="within")
    total_population_at_risk = affected_settlements['population'].sum() if not affected_settlements.empty else 0
    
    # Calculate Risk Score (Simple heuristic combining area, population, and ecological sensitivity)
    risk_score = round((spill_area_sqkm * 10) + (total_population_at_risk / 100) + (25 if mangrove_impacted else 0), 2)
    risk_level = "CRITICAL" if risk_score > 40 else "MODERATE" if risk_score > 20 else "LOW"
    
    report = {
        "spill_area_sq_km": round(float(spill_area_sqkm), 3),
        "mangrove_reserve_impacted": mangrove_impacted,
        "settlements_at_risk": list(affected_settlements['name']) if not affected_settlements.empty else [],
        "total_population_exposed": int(total_population_at_risk),
        "environmental_risk_score": float(risk_score),
        "risk_classification": risk_level
    }
    
    return report

if __name__ == "__main__":
    sample_spill = create_sample_spill_polygon()
    result = run_exposure_analysis(sample_spill)
    print("Exposure Analysis Report:")
    for key, value in result.items():
        print(f"  - {key}: {value}")
    print("Round 3 module test completed successfully.")
