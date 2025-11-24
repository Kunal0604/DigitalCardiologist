"""
Hemodynamic Physics Engine
Contains the core mathematical models for the cardiovascular system.
"""

import math

def calculate_resistance(radius: float, length: float = 1.0, viscosity: float = 1.0) -> float:
    """
    Calculates vascular resistance using Poiseuille's Law.
    R = 8 * eta * L / (pi * r^4)
    
    Note: We use simplified units where baseline R is derived from MAP/CO.
    This function is primarily used to calculate RELATIVE changes.
    Resistance_factor = (radius_baseline / radius_current)^4
    """
    if radius <= 0:
        return float('inf')
    return 1.0 / (radius ** 4)

def calculate_map(co: float, svr: float, cvp: float = 0.0) -> float:
    """
    Calculates Mean Arterial Pressure (mmHg).
    MAP = (CO * SVR) + CVP
    """
    return (co * svr) + cvp

def calculate_pulse_pressure(stroke_volume: float, compliance: float) -> float:
    """
    Calculates Pulse Pressure (mmHg).
    PP = SV / (Arterial_Compliance_Constant * Compliance_Factor)
    
    Args:
        stroke_volume: Stroke volume in mL (typically 60-80)
        compliance: Relative compliance factor (0.5-1.5, where 1.0 is normal)
    
    Returns:
        Pulse pressure in mmHg (typically 30-50)
    """
    from . import parameters
    
    if compliance <= 0:
        compliance = 0.1  # Prevent division by zero
    
    # Use scaling constant to convert SV (mL) to PP (mmHg)
    pp = stroke_volume / (parameters.ARTERIAL_COMPLIANCE_ML_PER_MMHG * compliance)
    return pp

def calculate_stroke_volume(preload: float, contractility: float, afterload: float) -> float:
    """
    Estimates Stroke Volume based on Frank-Starling principles.
    SV increases with Preload (Volume) and Contractility.
    SV decreases with Afterload (SVR/MAP).
    
    Simplified Model:
    SV = BaseSV * (Preload_Factor * Contractility_Factor) / (Afterload_Factor^0.5)
    """
    # Avoid division by zero
    if afterload < 0.1:
        afterload = 0.1
        
    return (preload * contractility) / (afterload ** 0.1) # Weak afterload dependence in healthy heart

def decompose_pressure(map_val: float, pulse_pressure: float) -> tuple[float, float]:
    """
    Decomposes MAP and PP into Systolic and Diastolic BP.
    MAP ~ DBP + 1/3 PP  =>  DBP = MAP - 1/3 PP
    SBP = DBP + PP
    """
    dbp = map_val - (pulse_pressure / 3.0)
    sbp = dbp + pulse_pressure
    return round(sbp, 1), round(dbp, 1)
