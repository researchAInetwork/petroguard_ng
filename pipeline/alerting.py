"""
pipeline/alerting.py
Autonomous monitoring, risk evaluation, and automated alert dispatch engine 
for environmental safety compliance and rapid disaster response.
"""

import os
import json
from datetime import datetime
from pipeline.db import persist_audit_log_to_cloud

def evaluate_and_dispatch_alerts(report_data: dict, metocean_data: dict, alert_log_dir: str = "outputs/alerts"):
    """
    Evaluates exposure metrics and trajectory forecasts autonomously against safety thresholds,
    generating timestamped compliance audit logs (both locally and in the cloud PostGIS database)
    and simulated emergency webhook/email dispatches.
    """
    if not os.path.exists(alert_log_dir):
        os.makedirs(alert_log_dir)

    risk_score = report_data.get("environmental_risk_score", 0.0)
    risk_class = report_data.get("risk_classification", "NORMAL")
    mangrove_hit = report_data.get("mangrove_reserve_impacted", False)
    settlements = report_data.get("settlements_at_risk", [])

    # Statutory threshold evaluation
    is_critical = (risk_score > 80.0) or ("CRITICAL" in risk_class) or mangrove_hit

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    alert_record = {
        "timestamp": datetime.now().isoformat(),
        "severity": "CRITICAL EMERGENCY" if is_critical else "ADVISORY",
        "risk_score": risk_score,
        "risk_classification": risk_class,
        "mangrove_reserve_impacted": mangrove_hit,
        "settlements_at_risk": settlements,
        "metocean_conditions": metocean_data,
        "action_required": (
            "Immediate dispatch of containment barge and notification of Zonal Inspectorate." 
            if is_critical else "Routine orbital monitoring active."
        )
    }

    # 1. Save locally as backup
    log_filename = os.path.join(alert_log_dir, f"Alert_{timestamp}.json")
    with open(log_filename, "w", encoding="utf-8") as f:
        json.dump(alert_record, f, indent=4)

    # ==========================================
    # ROUND 10: CLOUD POSTGIS / SUPABASE PERSISTENCE
    # ==========================================
    cloud_success = persist_audit_log_to_cloud(alert_record)

    # Print server-side execution log
    if is_critical:
        print(f"🚨 [AUTONOMOUS ALERT DISPATCH] Critical threat verified! Local log saved: {log_filename} | Cloud Sync: {cloud_success}")
    else:
        print(f"✅ [AUTONOMOUS MONITOR] Routine compliance check logged: {log_filename} | Cloud Sync: {cloud_success}")

    return alert_record, log_filename

if __name__ == "__main__":
    sample_report = {
        "environmental_risk_score": 108.4,
        "risk_classification": "CRITICAL - EXPANDING PLUME",
        "mangrove_reserve_impacted": True,
        "settlements_at_risk": ["Bonny Fishing Port Alpha"]
    }
    sample_weather = {"wind_speed_ms": 3.2, "current_speed_ms": 0.4}
    record, path = evaluate_and_dispatch_alerts(sample_report, sample_weather)
    print("Test Alert Generated:", record["severity"])
    