from simulation import physiology

def test_physics():
    print("--- Physics Module Tests ---")
    
    # 1. Resistance (Poiseuille)
    # Halving radius should increase resistance by 16x (2^4)
    r_base = 1.0
    r_constrict = 0.5
    res_base = physiology.calculate_resistance(r_base)
    res_constrict = physiology.calculate_resistance(r_constrict)
    print(f"Resistance Base (r=1): {res_base}")
    print(f"Resistance Constricted (r=0.5): {res_constrict}")
    print(f"Factor Increase: {res_constrict/res_base} (Expected 16.0)")
    print("")

    # 2. MAP Calculation
    # CO=5, SVR=20, CVP=0 -> MAP=100
    map_val = physiology.calculate_map(5.0, 20.0, 0.0)
    print(f"MAP (CO=5, SVR=20): {map_val} mmHg (Expected 100.0)")
    
    # 3. Pulse Pressure & BP Decomposition
    # MAP=100, SV=80, Compliance=2.0 -> PP=40
    # DBP = 100 - 40/3 = 86.7
    # SBP = 86.7 + 40 = 126.7
    pp = physiology.calculate_pulse_pressure(80, 2.0)
    sbp, dbp = physiology.decompose_pressure(100.0, pp)
    print(f"BP Decomposition (MAP=100, PP={pp}): {sbp}/{dbp} mmHg")
    print(f"Expected approx 126.7/86.7")
    print("")

    # 4. Stroke Volume (Frank-Starling)
    # Base case
    sv_base = physiology.calculate_stroke_volume(100, 1.0, 1.0)
    # Increased Preload -> Increased SV
    sv_preload = physiology.calculate_stroke_volume(120, 1.0, 1.0)
    # Increased Afterload -> Decreased SV (slightly)
    sv_afterload = physiology.calculate_stroke_volume(100, 1.0, 1.5)
    
    print(f"SV Base: {sv_base:.2f}")
    print(f"SV High Preload: {sv_preload:.2f} (Should be higher)")
    print(f"SV High Afterload: {sv_afterload:.2f} (Should be slightly lower)")
    print("")

    # --- Stress Cases ---
    print("--- Stress Cases ---")
    
    # Case 5: Cardiac Arrest (CO = 0)
    map_arrest = physiology.calculate_map(0.0, 20.0, 5.0) # CVP might rise
    print(f"Cardiac Arrest (CO=0): MAP={map_arrest} mmHg (Should be CVP)")

    # Case 6: Hypertensive Crisis (Extreme SVR)
    # SVR 40 (double normal), CO normal
    map_crisis = physiology.calculate_map(5.0, 40.0, 2.0)
    print(f"Hypertensive Crisis (SVR=40): MAP={map_crisis} mmHg")

    # Case 7: Septic Shock (Extreme Vasodilation)
    # SVR 5 (very low), CO high (compensatory 8.0)
    map_shock = physiology.calculate_map(8.0, 5.0, 2.0)
    print(f"Septic Shock (SVR=5, CO=8): MAP={map_shock} mmHg")

    # Case 8: Massive Hemorrhage (Zero Preload)
    sv_empty = physiology.calculate_stroke_volume(0.0, 1.0, 1.0)
    print(f"Massive Hemorrhage (Preload=0): SV={sv_empty} mL")

    # Case 9: Infinite Resistance (Blocked Artery)
    res_block = physiology.calculate_resistance(0.0)
    print(f"Blocked Artery (r=0): R={res_block}")

if __name__ == "__main__":
    test_physics()
