"""
pipeline/audit.py
Secure Audit Log Reader for Enterprise Compliance and Regulatory Review.
Fetches from Supabase cloud database with local file fallback resilience.
"""

import os
import json
from pipeline.db import fetch_cloud_audit_logs

def load_audit_logs(alert_dir: str = "outputs/alerts"):
    """
    Loads compliance audit logs from Supabase cloud database,
    falling back to local JSON files if offline or unconfigured.
    """
    # 1. Attempt fetching from cloud PostGIS database first
    cloud_logs = fetch_cloud_audit_logs(limit=20)
    if cloud_logs:
        return cloud_logs
        
    # 2. Fallback to local files if cloud is unavailable
    logs = []
    if os.path.exists(alert_dir):
        for filename in os.listdir(alert_dir):
            if filename.endswith(".json"):
                filepath = os.path.join(alert_dir, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        data = json.load(f)
                        logs.append(data)
                except Exception as e:
                    print(f"Error reading audit file {filename}: {e}")
    
    # Sort logs by timestamp descending (newest first)
    logs.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
    return logs
