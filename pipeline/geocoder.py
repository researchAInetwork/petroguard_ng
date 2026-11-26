"""
pipeline/geocoder.py
Niger Delta Spatial Proximity & Settlement Resolver.
Maps custom coordinates to known regional oil & gas terminals and riparian communities.
"""

import math

# Reference database of key Niger Delta industrial nodes and settlements
NIGER_DELTA_NODES = [
    {"name": "Bonny River Estuary & Terminal", "lat": 4.4900, "lon": 7.0900, "state": "Rivers State"},
    {"name": "Forcados Oil Terminal", "lat": 5.3600, "lon": 5.3400, "state": "Delta State"},
    {"name": "Egbema Oilfield Corridor", "lat": 5.5300, "lon": 6.7400, "state": "Imo/Rivers Border"},
    {"name": "Qua Iboe Terminal (Mobil)", "lat": 4.5500, "lon": 7.9800, "state": "Akwa Ibom State"},
    {"name": "Escravos Tank Farm", "lat": 5.5800, "lon": 5.1800, "state": "Delta State"},
    {"name": "Brass Terminal (Agip)", "lat": 4.3100, "lon": 6.2400, "state": "Bayelsa State"},
    {"name": "Bodo Community Creek", "lat": 4.6200, "lon": 7.3200, "state": "Rivers State"},
    {"name": "Nembe Creek Manifold", "lat": 4.5300, "lon": 6.4100, "state": "Bayelsa State"},
    {"name": "Trans-Amadi Industrial Layout", "lat": 4.8150, "lon": 7.0250, "state": "Rivers State"},
    {"name": "Diobu Waterfront Corridor", "lat": 4.7800, "lon": 6.9900, "state": "Rivers State"}
]

def resolve_nearest_niger_delta_asset(lat: float, lon: float):
    """
    Calculates the Haversine distance to known Niger Delta hubs and returns the closest named asset.
    """
    closest_node = None
    min_distance_km = float('inf')
    
    for node in NIGER_DELTA_NODES:
        # Haversine formula approximation
        dlat = math.radians(node["lat"] - lat)
        dlon = math.radians(node["lon"] - lon)
        a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat)) * math.cos(math.radians(node["lat"])) * math.sin(dlon / 2)**2
        c = 2 * math.asin(math.sqrt(a))
        distance_km = 6371 * c # Earth radius in km
        
        if distance_km < min_distance_km:
            min_distance_km = distance_km
            closest_node = node
            
    return {
        "nearest_asset": closest_node["name"] if closest_node else "Custom Regional Sector",
        "state": closest_node["state"] if closest_node else "Niger Delta Region",
        "distance_km": round(min_distance_km, 2)
    }
    