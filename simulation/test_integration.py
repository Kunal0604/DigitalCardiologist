"""
Integration Test for Complete Simulation
Tests the full generator with patient, physics, drugs, and renal modules.
"""

from simulation.patient import PatientProfiler
from simulation.generator import create_simulation_generator

def test_simulation():
    print("=== Full Simulation Integration Test ===\n")
    
    # Create a patient
    patient = PatientProfiler.create_profile(
        age=50,
        gender="Male",
        height=175,
        weight=80,
        history_high_bp=True,
        history_heart_disease=False
    )
    
    print(f"Patient Profile:")
    print(f"  Age: {patient.age}, Gender: {patient.gender}")
    print(f"  BSA: {patient.bsa} m2, Blood Vol: {patient.blood_volume} L")
    print(f"  Baseline MAP: {patient.base_map} mmHg, CO: {patient.base_co} L/min\n")
    
    # Create simulation generator
    sim = create_simulation_generator(patient, dt=1.0)
    
    print("--- Scenario 1: Baseline (No interventions) ---")
    # Get first output with baseline
    output = next(sim)
    # Get first output with baseline
    output = next(sim)
    print(f"T={output.time}min: BP={output.sbp}/{output.dbp} mmHg, HR={output.hr} bpm, "
          f"CO={output.co} L/min, Urine={output.urine_output} mL")
    for i in range(4):
        output = sim.send({})
        print(f"T={output.time}min: BP={output.sbp}/{output.dbp} mmHg, HR={output.hr} bpm, "
              f"CO={output.co} L/min, Urine={output.urine_output} mL")
    
    print("\n--- Scenario 2: Norepinephrine (Vasopressor) ---")
    for i in range(5):
        output = sim.send({'drugs': {'norepinephrine': 0.6}})
        print(f"T={output.time}min: BP={output.sbp}/{output.dbp} mmHg, HR={output.hr} bpm, "
              f"CO={output.co} L/min")
    
    print("\n--- Scenario 3: Nitroglycerin (Vasodilator) ---")
    for i in range(5):
        output = sim.send({'drugs': {'nitroglycerin': 0.5}})
        print(f"T={output.time}min: BP={output.sbp}/{output.dbp} mmHg, HR={output.hr} bpm")
    
    print("\n--- Scenario 4: IV Fluids (Volume Expansion) ---")
    for i in range(5):
        output = sim.send({'interventions': {'fluids': 500}})  # 500 mL/min
        print(f"T={output.time}min: BP={output.sbp}/{output.dbp} mmHg, "
              f"Blood Vol={output.blood_volume} L, Urine={output.urine_output} mL")
    
    print("\n=== Test Complete ===")

if __name__ == "__main__":
    test_simulation()
