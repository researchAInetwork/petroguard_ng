"""
pipeline/economics.py
Economic Loss & Remediation Cost Avoidance Calculator for PetroGuard NG.
Quantifies financial liabilities, statutory fines, and cost savings from rapid containment.
"""

def calculate_spill_economics(est_volume_bbls: int, risk_score: float, containment_success: bool = True):
    """
    Calculates estimated remediation costs, statutory environmental penalties (NOSDRA benchmark),
    and financial savings achieved through rapid intervention and boom deployment.
    """
    # Standard remediation and cleanup cost per barrel in USD (approx. $150/bbl for marsh/mangrove estuarine clean-up)
    cleanup_cost_per_barrel = 150.0
    
    # Statutory regulatory penalty benchmark per barrel for uncontained spills in sensitive environments
    statutory_fine_per_barrel = 250.0
    
    total_potential_cleanup = est_volume_bbls * cleanup_cost_per_barrel
    total_potential_fines = est_volume_bbls * statutory_fine_per_barrel
    total_potential_liability = total_potential_cleanup + total_potential_fines
    
    # If rapid containment is dispatched within the 3-hour window, 75% of environmental spread is mitigated
    mitigation_factor = 0.75 if containment_success else 0.10
    
    cost_saved_usd = total_potential_liability * mitigation_factor
    residual_liability_usd = total_potential_liability - cost_saved_usd
    
    # Conversion to Nigerian Naira (Approximate baseline exchange rate reference: ~1,500 NGN/USD)
    ngn_exchange_rate = 1500.0
    cost_saved_ngn = cost_saved_usd * ngn_exchange_rate
    
    return {
        "total_potential_liability_usd": round(total_potential_liability, 2),
        "cost_saved_usd": round(cost_saved_usd, 2),
        "cost_saved_ngn": round(cost_saved_ngn, 2),
        "residual_liability_usd": round(residual_liability_usd, 2),
        "mitigation_percentage": int(mitigation_factor * 100)
    }
