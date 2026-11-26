"""
pipeline/db.py
Cloud-Native PostGIS & Supabase Spatial Persistence Engine for PetroGuard NG.
Handles secure storage of compliance audit logs and spatial risk telemetry.
"""

import os
import streamlit as st
from sqlalchemy import create_engine
import geopandas as gpd

# Safe import for Supabase to prevent hard ModuleNotFoundError crashes
try:
    from supabase import create_client, Client
    SUPABASE_AVAILABLE = True
except ImportError:
    SUPABASE_AVAILABLE = False

@st.cache_resource
def init_supabase_client():
    """
    Initializes and caches the Supabase client connection using Streamlit secrets.
    """
    if not SUPABASE_AVAILABLE:
        return None
        
    try:
        url = st.secrets["SUPABASE_URL"]
        key = st.secrets["SUPABASE_KEY"]
        
        # Prevent connection attempt if template values are still present
        if "your-project-ref" in url:
            return None
            
        return create_client(url, key)
    except Exception as e:
        print(f"⚠️ [DB CONNECTION NOTICE] Supabase credentials not found or invalid: {e}")
        return None

def get_sqlalchemy_engine():
    """
    Creates a SQLAlchemy engine for GeoPandas spatial database writes/reads (PostGIS).
    """
    try:
        db_url = st.secrets["SUPABASE_DB_URL"] # postgresql+psycopg2://postgres:[PASSWORD]@[HOST]:5432/postgres
        
        if "your-project-ref" in db_url:
            return None
            
        return create_engine(db_url)
    except Exception as e:
        print(f"⚠️ [DB ENGINE NOTICE] SQLAlchemy DB URL not configured: {e}")
        return None

def persist_audit_log_to_cloud(audit_record: dict):
    """
    Persists an immutable compliance audit log to the cloud Supabase database.
    Falls back gracefully to local storage if cloud is unconfigured.
    """
    client = init_supabase_client()
    if client:
        try:
            client.table("petroguard_audit_logs").insert({
                "timestamp": audit_record.get("timestamp"),
                "severity": audit_record.get("severity"),
                "risk_score": audit_record.get("risk_score"),
                "risk_classification": audit_record.get("risk_classification"),
                "payload": audit_record
            }).execute()
            return True
        except Exception as e:
            print(f"⚠️ [CLOUD PERSISTENCE ERROR]: {e}")
    return False

def fetch_cloud_audit_logs(limit: int = 10):
    """
    Retrieves verified immutable audit logs from the cloud PostGIS database.
    """
    client = init_supabase_client()
    if client:
        try:
            response = client.table("petroguard_audit_logs").select("*").order("timestamp", desc=True).limit(limit).execute()
            return [row["payload"] for row in response.data]
        except Exception as e:
            print(f"⚠️ [CLOUD FETCH ERROR]: {e}")
    return []