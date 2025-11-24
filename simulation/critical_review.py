"""
Critical Stress Test - Long Duration Simulation
This test runs continuous simulations to identify any suspicious behaviors.
"""

from simulation.patient import PatientProfiler
from simulation.generator import create_simulation_generator

def detailed_stress_test():
    print("=" * 80)
    print("CRITICAL STRESS TEST - MANUAL REVIEW")
    print("=" * 80)
    
    # Test 1: Baseline stability over time
    print("\n[TEST 1] Baseline Stability - 20 minutes, no interventions")
    print("Expected: Vitals should remain stable, slight drift due to urine loss")
    print("-" * 80)
    
    patient = PatientProfiler.create_profile(40, "Male", 175, 75)
    sim = create_simulation_generator(patient, dt=1.0)
    
    outputs = []
    for i in range(20):
        if i == 0:
            output = next(sim)
        else:
            output = sim.send({})
        outputs.append(output)
        if i % 5 == 0:
            print(f"T={output.time:5.1f} | BP={output.sbp:6.1f}/{output.dbp:5.1f} | "
                  f"HR={output.hr:5.1f} | CO={output.co:5.2f} | "
                  f"Vol={output.blood_volume:5.2f}L | Urine={output.urine_output:4.2f}mL")
    
    # Check for drift
    first_sbp = outputs[0].sbp
    last_sbp = outputs[-1].sbp
    drift = abs(last_sbp - first_sbp)
    print(f"\n>>> SBP Drift over 20min: {drift:.1f} mmHg")
    print(f">>> SUSPICIOUS?: {'YES - Too much drift!' if drift > 20 else 'No, acceptable'}")
    
    # Test 2: Drug on, then drug off
    print("\n\n[TEST 2] Drug Response - Norepinephrine ON then OFF")
    print("Expected: BP should rise with drug, return to baseline when stopped")
    print("-" * 80)
    
    patient2 = PatientProfiler.create_profile(50, "Female", 165, 60)
    sim2 = create_simulation_generator(patient2, dt=1.0)
    
    baseline_bp = []
    drug_bp = []
    recovery_bp = []
    
    # Baseline (5 min)
    print("\nBaseline (No drug):")
    for i in range(5):
        if i == 0:
            output = next(sim2)
        else:
            output = sim2.send({})
        baseline_bp.append(output.sbp)
        print(f"T={output.time:5.1f} | BP={output.sbp:6.1f}/{output.dbp:5.1f}")
    
    # Drug on (10 min)
    print("\nDrug ON (Norepinephrine 0.8):")
    for i in range(10):
        output = sim2.send({'drugs': {'norepinephrine': 0.8}})
        drug_bp.append(output.sbp)
        if i % 2 == 0:
            print(f"T={output.time:5.1f} | BP={output.sbp:6.1f}/{output.dbp:5.1f}")
    
    # Drug off (5 min)
    print("\nDrug OFF (Recovery):")
    for i in range(5):
        output = sim2.send({})
        recovery_bp.append(output.sbp)
        print(f"T={output.time:5.1f} | BP={output.sbp:6.1f}/{output.dbp:5.1f}")
    
    avg_baseline = sum(baseline_bp) / len(baseline_bp)
    avg_drug = sum(drug_bp) / len(drug_bp)
    avg_recovery = sum(recovery_bp) / len(recovery_bp)
    
    print(f"\n>>> Baseline avg SBP: {avg_baseline:.1f} mmHg")
    print(f">>> Drug avg SBP: {avg_drug:.1f} mmHg")
    print(f">>> Recovery avg SBP: {avg_recovery:.1f} mmHg")
    print(f">>> Drug effect: {avg_drug - avg_baseline:+.1f} mmHg")
    print(f">>> Recovery vs Baseline: {avg_recovery - avg_baseline:+.1f} mmHg")
    print(f">>> SUSPICIOUS?: {'YES - BP not returning to baseline!' if abs(avg_recovery - avg_baseline) > 10 else 'No, good recovery'}")
    
    # Test 3: Extreme hemorrhage
    print("\n\n[TEST 3] Extreme Volume Loss (Simulated Hemorrhage)")
    print("Expected: BP should drop catastrophically as volume depletes")
    print("-" * 80)
    
    patient3 = PatientProfiler.create_profile(30, "Male", 180, 80)
    sim3 = create_simulation_generator(patient3, dt=1.0)
    
    # Baseline
    output = next(sim3)
    print(f"T={output.time:5.1f} | BP={output.sbp:6.1f}/{output.dbp:5.1f} | Vol={output.blood_volume:5.2f}L | MAP={output.map:6.1f}")
    
    # Massive fluid loss (simulate by just running with high urine output via extreme MAP)
    # Actually, let's manually track what happens over time without fluids
    print("\nNo fluid replacement, only urine loss:")
    for i in range(30):
        output = sim3.send({})
        if i % 5 == 0:
            print(f"T={output.time:5.1f} | BP={output.sbp:6.1f}/{output.dbp:5.1f} | "
                  f"Vol={output.blood_volume:5.2f}L | Urine={output.urine_output:4.2f}mL")
    
    print(f"\n>>> Volume change: {patient3.blood_volume:.2f}L -> {output.blood_volume:.2f}L")
    print(f">>> SUSPICIOUS?: Volume should decrease slowly due to urine")
    
    # Test 4: Pulse Pressure Check
    print("\n\n[TEST 4] Pulse Pressure Consistency")
    print("Expected: PP = SBP - DBP should be reasonable (30-50 mmHg typically)")
    print("-" * 80)
    
    patient4 = PatientProfiler.create_profile(60, "Male", 170, 85, history_high_bp=True)
    sim4 = create_simulation_generator(patient4, dt=1.0)
    
    output = next(sim4)
    pp = output.sbp - output.dbp
    print(f"Baseline: SBP={output.sbp:.1f}, DBP={output.dbp:.1f}, PP={pp:.1f} mmHg")
    print(f">>> SUSPICIOUS?: {'YES - PP too high!' if pp > 150 else 'YES - PP too low!' if pp < 20 else 'No, within range'}")
    
    # With nitroglycerin (vasodilator)
    output = sim4.send({'drugs': {'nitroglycerin': 0.5}})
    pp = output.sbp - output.dbp
    print(f"With Nitro: SBP={output.sbp:.1f}, DBP={output.dbp:.1f}, PP={pp:.1f} mmHg")
    print(f">>> SUSPICIOUS?: {'YES - PP too high!' if pp > 200 else 'No'}")
    
    # Test 5: Cardiac Output Bounds Check
    print("\n\n[TEST 5] Cardiac Output Physiological Bounds")
    print("Expected: CO should be 4-8 L/min for adults at rest")
    print("-" * 80)
    
    test_cases = [
        ("Young athlete", 25, "Male", 185, 75, False, False),
        ("Elderly HF", 75, "Female", 160, 55, False, True),
        ("Obese HTN", 50, "Male", 170, 120, True, False),
    ]
    
    for name, age, gender, h, w, htn, hf in test_cases:
        patient = PatientProfiler.create_profile(age, gender, h, w, htn, hf)
        sim = create_simulation_generator(patient, dt=1.0)
        output = next(sim)
        
        print(f"{name:15s}: CO={output.co:5.2f} L/min, HR={output.hr:5.1f} bpm, MAP={output.map:6.1f} mmHg")
        if output.co < 3 or output.co > 10:
            print(f"                >>> SUSPICIOUS: CO outside typical range!")

if __name__ == "__main__":
    detailed_stress_test()
