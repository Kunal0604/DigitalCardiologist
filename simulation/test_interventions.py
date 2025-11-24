from simulation.interventions import InterventionEngine

def test_interventions():
    engine = InterventionEngine()
    print("--- Intervention Module Tests ---")

    # 1. Baseline (No drugs)
    base = engine.calculate_multipliers({}, {})
    print(f"Baseline: Radius={base.vasodilation_factor}, Contractility={base.contractility_factor}, HR={base.hr_factor}")
    
    # 2. Norepinephrine (Vasopressor)
    # Expect constriction (Radius < 1) and increased contractility
    norepi = engine.calculate_multipliers({"norepinephrine": 0.8}) # High dose
    print(f"Norepinephrine (0.8): Radius={norepi.vasodilation_factor} (Should be < 1), Contractility={norepi.contractility_factor}")
    
    # 3. Nitroglycerin (Vasodilator)
    # Expect dilation (Radius > 1)
    nitro = engine.calculate_multipliers({"nitroglycerin": 0.5})
    print(f"Nitroglycerin (0.5): Radius={nitro.vasodilation_factor} (Should be > 1)")
    
    # 4. Dobutamine (Inotrope)
    # Expect strong contractility increase
    dobut = engine.calculate_multipliers({"dobutamine": 1.0})
    print(f"Dobutamine (1.0): Contractility={dobut.contractility_factor} (Should be >> 1)")
    
    # 5. Combined: Norepi + Nitro (Antagonistic on radius)
    # Norepi constricts (-alpha), Nitro dilates (+alpha). 
    combined = engine.calculate_multipliers({"norepinephrine": 0.5, "nitroglycerin": 0.5})
    print(f"Combined (Norepi 0.5 + Nitro 0.5): Radius={combined.vasodilation_factor}")
    
    # 6. Fluids
    fluids = engine.calculate_multipliers({}, {"fluids": 200})
    print(f"Fluids: Volume Rate={fluids.volume_change_rate} mL/min")

if __name__ == "__main__":
    test_interventions()
