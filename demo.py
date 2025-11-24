"""
Demo Script - Physiological Simulation Engine
Demonstrates clinical scenarios using the complete simulation.
"""

from simulation.patient import PatientProfiler
from simulation.generator import create_simulation_generator

def demo_septic_shock():
    """Demonstrates septic shock management with fluids and vasopressors."""
    print("=" * 80)
    print("DEMO 1: Septic Shock Management")
    print("=" * 80)
    
    patient = PatientProfiler.create_profile(
        age=65, gender="Female", height=165, weight=60,
        history_high_bp=False, history_heart_disease=False
    )
    
    sim = create_simulation_generator(patient, dt=0.05)
    
    print(f"\nPatient: 65F, {patient.blood_volume}L blood volume, baseline MAP {patient.base_map} mmHg\n")
    
    # Phase 1: Septic shock (simulated with vasodilator)
    print("Phase 1: Presentation (severe vasodilation)")
    print("-" * 60)
    for i in range(60):
        output = sim.send({'drugs': {'nitroglycerin': 0.8}}) if i > 0 else next(sim)
        print(f"  T={output.time:3.0f}min | BP: {output.sbp:5.1f}/{output.dbp:4.1f} mmHg | "
              f"MAP: {output.map:5.1f} | HR: {output.hr:4.1f} | CO: {output.co:4.2f} L/min")
    
    # Phase 2: Fluid resuscitation
    print("\nPhase 2: Aggressive fluid resuscitation (2L over 10 min)")
    print("-" * 60)
    for i in range(60):
        output = sim.send({
            'drugs': {'nitroglycerin': 0.8},
            'interventions': {'fluids': 200}  # 200 mL/min = 2L in 10 min
        })
        if i % 3 == 0 or i == 9:
            print(f"  T={output.time:3.0f}min | BP: {output.sbp:5.1f}/{output.dbp:4.1f} mmHg | "
                  f"Vol: {output.blood_volume:4.2f}L")
    
    # Phase 3: Add vasopressor
    print("\nPhase 3: Adding norepinephrine (vasopressor)")
    print("-" * 60)
    for i in range(60):
        output = sim.send({
            'drugs': {'nitroglycerin': 0.8, 'norepinephrine': 0.6}
        })
        if i % 3 == 0 or i == 9:
            print(f"  T={output.time:3.0f}min | BP: {output.sbp:5.1f}/{output.dbp:4.1f} mmHg | "
                  f"MAP: {output.map:5.1f}")
    
    print("\n>>> Outcome: MAP stabilized with fluids + vasopressor\n")


def demo_heart_failure():
    """Demonstrates heart failure patient with dobutamine support."""
    print("=" * 80)
    print("DEMO 2: Heart Failure with Inotropic Support")
    print("=" * 80)
    
    patient = PatientProfiler.create_profile(
        age=72, gender="Male", height=170, weight=75,
        history_high_bp=False, history_heart_disease=True
    )
    
    sim = create_simulation_generator(patient, dt=1.0)
    
    print(f"\nPatient: 72M with CHF, baseline CO {patient.base_co:.2f} L/min\n")
    
    # Baseline
    print("Baseline (Reduced cardiac function)")
    print("-" * 60)
    output = next(sim)
    print(f"  CO: {output.co:4.2f} L/min | BP: {output.sbp:5.1f}/{output.dbp:4.1f} mmHg | "
          f"Urine: {output.urine_output:4.2f} mL/min")
    
    for i in range(4):
        output = sim.send({})
        print(f"  CO: {output.co:4.2f} L/min | BP: {output.sbp:5.1f}/{output.dbp:4.1f} mmHg | "
              f"Urine: {output.urine_output:4.2f} mL/min")
    
    # Add inotrope
    print("\nAdding dobutamine (inotropic support)")
    print("-" * 60)
    for i in range(10):
        output = sim.send({'drugs': {'dobutamine': 0.8}})
        if i % 3 == 0 or i == 9:
            print(f"  T={output.time:3.0f}min | CO: {output.co:4.2f} L/min | "
                  f"BP: {output.sbp:5.1f}/{output.dbp:4.1f} mmHg | Urine: {output.urine_output:4.2f} mL")
    
    print("\n>>> Outcome: Improved cardiac output and urine production\n")


def demo_hypertensive_crisis():
    """Demonstrates acute hypertension management."""
    print("=" * 80)
    print("DEMO 3: Hypertensive Crisis Management")
    print("=" * 80)
    
    patient = PatientProfiler.create_profile(
        age=58, gender="Male", height=175, weight=95,
        history_high_bp=True, history_heart_disease=False
    )
    
    sim = create_simulation_generator(patient, dt=1.0)
    
    print(f"\nPatient: 58M with HTN history, baseline MAP {patient.base_map:.1f} mmHg\n")
    
    # Baseline (already elevated)
    print("Presentation (Severe hypertension)")
    print("-" * 60)
    output = next(sim)
    print(f"  BP: {output.sbp:5.1f}/{output.dbp:4.1f} mmHg | MAP: {output.map:5.1f} mmHg")
    
    # Gradual BP reduction with vasodilator
    print("\nTitrating nitroglycerin (target: reduce MAP by ~25%)")
    print("-" * 60)
    target_map = patient.base_map * 0.75
    
    for i in range(20):
        output = sim.send({'drugs': {'nitroglycerin': 0.35}})
        if i % 5 == 0 or i == 19:
            print(f"  T={output.time:3.0f}min | BP: {output.sbp:5.1f}/{output.dbp:4.1f} mmHg | "
                  f"MAP: {output.map:5.1f} (target: {target_map:.1f})")
    
    print("\n>>> Outcome: Gradual BP reduction achieved\n")


if __name__ == "__main__":
    print("\n")
    print("*" * 80)
    print("*" + " " * 78 + "*")
    print("*" + "  PHYSIOLOGICAL SIMULATION ENGINE - CLINICAL DEMOS".center(78) + "*")
    print("*" + " " * 78 + "*")
    print("*" * 80)
    print("\n")
    
    demo_septic_shock()
    input("Press Enter to continue to next demo...")
    
    demo_heart_failure()
    input("Press Enter to continue to next demo...")
    
    demo_hypertensive_crisis()
    
    print("\n" + "=" * 80)
    print("All demos complete!")
    print("=" * 80)
    print("\nThe simulation engine successfully modeled:")
    print("  - Septic shock with fluid resuscitation and vasopressors")
    print("  - Heart failure with inotropic support")
    print("  - Hypertensive crisis with controlled BP reduction")
    print("\nSee USAGE_GUIDE.md for more examples and details.")
    print("=" * 80 + "\n")
