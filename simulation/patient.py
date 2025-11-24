from dataclasses import dataclass
from typing import Optional
from . import parameters

@dataclass
class PatientState:
    """
    Represents the baseline physiological state of a patient.
    This is the 'static' starting point before simulation dynamics.
    """
    # Demographics
    age: int
    gender: str
    height: float
    weight: float
    
    # Derived Anthropometrics
    bsa: float              # Body Surface Area (m^2)
    blood_volume: float     # Total Blood Volume (L)
    
    # Baseline Hemodynamics
    base_hr: float          # Heart Rate (bpm)
    base_map: float         # Mean Arterial Pressure (mmHg)
    base_co: float          # Cardiac Output (L/min)
    base_svr: float         # Systemic Vascular Resistance (mmHg*min/L)
    compliance: float       # Arterial Compliance (mL/mmHg) - simplified representation

class PatientProfiler:
    """
    Factory class to create a PatientState from history and demographics.
    """
    
    @staticmethod
    def create_profile(
        age: int,
        gender: str,
        height: float, # cm
        weight: float, # kg
        history_high_bp: bool = False,
        history_heart_disease: bool = False
    ) -> PatientState:
        
        # 1. Calculate Anthropometrics
        bsa = parameters.calculate_bsa(height, weight)
        tbv = parameters.calculate_blood_volume(height, weight, gender)
        
        # 2. Determine Baseline Cardiac Output (CO)
        # Cardiac Index (CI) is typically 2.5 - 4.0 L/min/m2. We'll use 3.0 as standard.
        cardiac_index = 3.0
        if history_heart_disease:
            cardiac_index *= 0.85 # Reduced function
            
        base_co = cardiac_index * bsa
        
        # 3. Determine Baseline SVR
        # Start with standard resistance scaled inversely to body size (roughly)
        # Actually, SVR is usually calculated from MAP / CO.
        # Let's set a target MAP first.
        
        target_map = parameters.STD_MAP
        if history_high_bp:
            target_map = 110.0 # Approx 145/90
            
        # Adjust MAP for age (slight increase)
        if age > 40:
            target_map += (age - 40) * 0.2
            
        # Calculate SVR required to maintain this MAP at the baseline CO
        # MAP = CO * SVR  => SVR = MAP / CO
        base_svr = target_map / base_co
        
        # 4. Heart Rate
        # Resting HR slightly higher for women, lower for fit/young.
        base_hr = parameters.STD_HR
        if gender.lower() in ['female', 'f']:
            base_hr += 5
            
        # 5. Compliance
        # Simplified unitless factor or mL/mmHg. 
        # Lower compliance = higher pulse pressure.
        base_compliance = 1.0
        if history_high_bp:
            base_compliance *= parameters.HTN_COMPLIANCE_FACTOR
        if age > 50:
            base_compliance *= (1 - (age - 50) * 0.01) # Decrease 1% per year
            
        return PatientState(
            age=age,
            gender=gender,
            height=height,
            weight=weight,
            bsa=round(bsa, 2),
            blood_volume=round(tbv, 2),
            base_hr=round(base_hr, 1),
            base_map=round(target_map, 1),
            base_co=round(base_co, 2),
            base_svr=round(base_svr, 2),
            compliance=round(base_compliance, 2)
        )
