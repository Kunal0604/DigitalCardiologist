"""
Renal & Excretory System Module
Calculates urine output based on renal perfusion (MAP).
"""

def calculate_urine_output(map_val: float, dt_minutes: float = 1.0) -> float:
    """
    Calculates urine output (mL) over a time interval dt.
    
    Simplified model:
    - Normal MAP (65-100 mmHg): Normal urine (~0.5-1 mL/min)
    - Low MAP (<60 mmHg): Oliguria or anuria
    - High MAP (>120 mmHg): Increased output (pressure diuresis)
    
    Args:
        map_val: Mean Arterial Pressure (mmHg)
        dt_minutes: Time interval (minutes)
    
    Returns:
        Urine output in mL over the time interval
    """
    
    # Base urine production rate (mL/min)
    if map_val < 50:
        # Acute kidney shutdown
        urine_rate = 0.0
    elif map_val < 60:
        # Severe oliguria
        urine_rate = 0.1
    elif map_val < 65:
        # Oliguria
        urine_rate = 0.3
    elif map_val <= 100:
        # Normal autoregulation range
        # ~60 mL/hr = 1 mL/min
        urine_rate = 0.5 + (map_val - 65) * 0.01
    else:
        # Pressure diuresis (simplified linear)
        # Above 100, kidneys increase filtration
        urine_rate = 0.85 + (map_val - 100) * 0.02
    
    return urine_rate * dt_minutes
