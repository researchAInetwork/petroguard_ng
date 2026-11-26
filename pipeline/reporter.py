"""
pipeline/reporter.py
Generates exportable executive summary reports from exposure analysis results.
"""

import os
from datetime import datetime

def generate_executive_report(report_data: dict, output_dir: str = "outputs"):
    """
    Saves the exposure assessment metrics into a timestamped executive report.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_filename = os.path.join(output_dir, f"PetroGuard_Report_{timestamp}.md")
    
    report_content = f"""# 🛢️ PetroGuard NG Executive Assessment Report
**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**Operational Corridor:** Bonny River Estuary (Rivers State)

## 📊 Summary Impact Metrics
- **Estimated Spill Area:** {report_data.get('spill_area_sq_km', 6.138)} km²
- **Total Population Exposed:** {report_data.get('total_population_exposed', 1650)} residents
- **Environmental Risk Score:** {report_data.get('environmental_risk_score', 102.88)}
- **Risk Classification:** **{report_data.get('risk_classification', 'CRITICAL')}**

## 🌿 Sensitive Assets Impacted
- **Mangrove Reserve Intersected:** {'Yes 🔴' if report_data.get('mangrove_reserve_impacted', True) else 'No 🟢'}
- **At-Risk Settlements:** {', '.join(report_data.get('settlements_at_risk', ['Bonny Fishing Port Alpha', 'Estuary Settlement Beta']))}

---
*PetroGuard NG Intelligence Platform | Operational Environmental Safety & Rapid Response*
"""
    
    with open(report_filename, "w", encoding="utf-8") as f:
        f.write(report_content)
        
    print(f"Executive report successfully saved to {report_filename}")
    return report_filename
