"""
Physiological Constants and Anthropometric Formulas
"""

# Standard Physiological Ranges (Reference: Guyton & Hall)
STD_MAP = 93.0        # mmHg (approx 120/80)
STD_CO = 5.0          # L/min
STD_SVR = 18.6        # mmHg.min/L (calculated from 93/5)
STD_CVP = 2.0         # mmHg
STD_HR = 72.0         # bpm

# Anthropometric Constants
# Du Bois & Du Bois Formula for BSA
def calculate_bsa(height_cm: float, weight_kg: float) -> float:
    """Calculates Body Surface Area (m^2) using Du Bois formula."""
    return 0.007184 * (height_cm ** 0.725) * (weight_kg ** 0.425)

# Blood Volume Estimate (Nadler's Formula)
def calculate_blood_volume(height_cm: float, weight_kg: float, gender: str) -> float:
    """Estimates Total Blood Volume (L) using Nadler's formula."""
    h_m = height_cm / 100.0
    if gender.lower() in ['male', 'm']:
        # Nadler for Men
        return 0.3669 * (h_m ** 3) + 0.03219 * weight_kg + 0.6041
    else:
        # Nadler for Women
        return 0.3561 * (h_m ** 3) + 0.03308 * weight_kg + 0.1833

# Baseline Adjustments
AGE_SVR_FACTOR = 0.01  # Increase in SVR per year over 20 (approx)
HTN_SVR_FACTOR = 1.3   # 30% higher SVR for history of hypertension
HTN_COMPLIANCE_FACTOR = 0.7 # Reduced arterial compliance

# Arterial Compliance Constant for Pulse Pressure Calculation
# This converts stroke volume (mL) to pulse pressure (mmHg)
# PP = SV / (ARTERIAL_COMPLIANCE_CONSTANT * compliance_factor)
# Typical: SV=70mL, compliance=1.0 → PP = 70/1.8 = 39 mmHg
ARTERIAL_COMPLIANCE_ML_PER_MMHG = 1.8
