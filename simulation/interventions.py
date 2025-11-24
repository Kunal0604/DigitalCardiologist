"""
Drug & Intervention Interface
Translates external factors (drugs, interventions) into physiological multipliers.
"""

from dataclasses import dataclass, field
from typing import Dict, List

@dataclass
class PhysiologicalMultipliers:
    """
    Multipliers applied to baseline physiological parameters.
    Default is 1.0 (no change).
    """
    vasodilation_factor: float = 1.0    # >1 means dilation (lower resistance), <1 means constriction
    contractility_factor: float = 1.0   # >1 means stronger heart beat
    hr_factor: float = 1.0              # >1 means tachycardia, <1 means bradycardia
    volume_change_rate: float = 0.0     # mL/min (e.g., IV fluids or hemorrhage)

class InterventionEngine:
    """
    Calculates the net effect of multiple active interventions.
    """
    
    def __init__(self):
        # Dictionary defining drug effects per unit concentration/dose
        # This is a simplified model. In reality, dose-response curves are sigmoid.
        # Here we use linear approximations or simple lookups for now.
        self.drug_library = {
            "norepinephrine": {
                "type": "vasopressor",
                "alpha_effect": 0.2,  # Constriction (reduces radius factor -> increases resistance)
                "beta_effect": 0.25    # Inotropy (INCREASED from 0.1 to compensate for increased afterload)
            },
            "dobutamine": {
                "type": "inotrope",
                "alpha_effect": -0.05, # Slight vasodilation
                "beta_effect": 0.4     # Strong inotropy
            },
            "nitroglycerin": {
                "type": "vasodilator",
                "alpha_effect": -0.3, # Strong dilation
                "beta_effect": 0.0
            }
        }

    def calculate_multipliers(self, active_drugs: Dict[str, float], other_interventions: Dict[str, float] = None) -> PhysiologicalMultipliers:
        """
        active_drugs: Dict[drug_name, intensity_0_to_1]
        other_interventions: e.g., {'fluids': 100} (mL/min)
        """
        if other_interventions is None:
            other_interventions = {}

        # Start with baseline
        net_radius_change = 0.0
        net_contractility_change = 0.0
        net_hr_change = 0.0
        
        # Sum effects of all drugs
        for drug, intensity in active_drugs.items():
            if drug in self.drug_library:
                profile = self.drug_library[drug]
                
                # Alpha effect: Positive means constriction (Radius decreases)
                # We model radius_factor = 1 / (1 + alpha * intensity) for constriction
                # Or radius_factor = 1 + abs(alpha) * intensity for dilation
                
                eff_alpha = profile["alpha_effect"] * intensity
                # Simplified additive model for "constriction score"
                # We'll convert this to a radius multiplier at the end
                net_radius_change -= eff_alpha # Negative alpha (dilation) adds to radius
                
                eff_beta = profile["beta_effect"] * intensity
                net_contractility_change += eff_beta
                
                # Simple HR effect (often linked to beta)
                net_hr_change += (eff_beta * 0.5) 

        # Convert net changes to multipliers
        
        # Radius: 
        # If net_radius_change is negative (constriction), factor < 1
        # If positive (dilation), factor > 1
        # Use exponential to prevent negative radius: factor = exp(change)
        # change = -0.2 (constriction) -> exp(-0.2) ~= 0.81
        import math
        radius_factor = math.exp(net_radius_change)
        
        # Contractility: Base 1.0 + change
        contractility_factor = 1.0 + net_contractility_change
        
        # HR: Base 1.0 + change
        hr_factor = 1.0 + net_hr_change
        
        # Fluids
        volume_rate = other_interventions.get('fluids', 0.0) # mL/min
        
        return PhysiologicalMultipliers(
            vasodilation_factor=round(radius_factor, 3),
            contractility_factor=round(contractility_factor, 3),
            hr_factor=round(hr_factor, 3),
            volume_change_rate=volume_rate
        )
