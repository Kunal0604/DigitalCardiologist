"""
Temporal Analysis - Check parameter evolution over time
Runs simulation with 1-second time steps for 2 minutes with NO interventions
"""

from simulation.patient import PatientProfiler
from simulation.generator import create_simulation_generator

def analyze_temporal_dynamics():
    print("=" * 80)
    print("TEMPORAL DYNAMICS ANALYSIS - 2 Minutes, 1-Second Time Steps")
    print("=" * 80)
    
    # Create a standard patient
    patient = PatientProfiler.create_profile(
        age=40, gender="Male", height=175, weight=75,
        history_high_bp=False, history_heart_disease=False
    )
    
    print(f"\nPatient: 40M, {patient.blood_volume:.2f}L blood volume")
    print(f"Baseline: MAP={patient.base_map} mmHg, CO={patient.base_co} L/min")
    print(f"Expected: ~0.8 mL/min urine = ~0.8 mL/min volume loss")
    print("\n" + "-" * 80)
    
    # Use 1-second time steps (dt=1/60 minutes)
    dt_seconds = 1.0
    dt_minutes = dt_seconds / 60.0  # Convert to minutes
    
    sim = create_simulation_generator(patient, dt=dt_minutes)
    
    # Store results
    results = []
    
    # Run for 120 seconds (2 minutes)
    total_seconds = 120
    
    print("\nCollecting data (120 seconds)...")
    for i in range(total_seconds + 1):  # 0 to 120 seconds
        if i == 0:
            output = next(sim)
        else:
            output = sim.send({})  # No interventions
        
        results.append({
            'time_sec': i,
            'sbp': output.sbp,
            'dbp': output.dbp,
            'map': output.map,
            'hr': output.hr,
            'co': output.co,
            'blood_vol': output.blood_volume,
            'urine': output.urine_output
        })
    
    # Analysis
    print("\n" + "=" * 80)
    print("RESULTS - Key Timepoints")
    print("=" * 80)
    
    # Show every 15 seconds
    print(f"\n{'Time':>6s} | {'SBP':>6s} | {'DBP':>6s} | {'MAP':>6s} | {'HR':>6s} | "
          f"{'CO':>6s} | {'Vol':>6s} | {'Urine':>8s}")
    print("-" * 80)
    
    for i in [0, 15, 30, 45, 60, 75, 90, 105, 120]:
        r = results[i]
        print(f"{r['time_sec']:5d}s | {r['sbp']:6.2f} | {r['dbp']:6.2f} | {r['map']:6.2f} | "
              f"{r['hr']:6.1f} | {r['co']:6.2f} | {r['blood_vol']:6.3f} | {r['urine']:8.4f}")
    
    # Calculate changes
    initial = results[0]
    final = results[-1]
    
    print("\n" + "=" * 80)
    print("CHANGE ANALYSIS (0s -> 120s)")
    print("=" * 80)
    
    changes = {
        'SBP': final['sbp'] - initial['sbp'],
        'DBP': final['dbp'] - initial['dbp'],
        'MAP': final['map'] - initial['map'],
        'HR': final['hr'] - initial['hr'],
        'CO': final['co'] - initial['co'],
        'Blood Volume': (final['blood_vol'] - initial['blood_vol']) * 1000,  # Convert to mL
    }
    
    print(f"\nSystolic BP:     {initial['sbp']:.2f} -> {final['sbp']:.2f} mmHg "
          f"(Change: {changes['SBP']:+.2f} mmHg)")
    print(f"Diastolic BP:    {initial['dbp']:.2f} -> {final['dbp']:.2f} mmHg "
          f"(Change: {changes['DBP']:+.2f} mmHg)")
    print(f"MAP:             {initial['map']:.2f} -> {final['map']:.2f} mmHg "
          f"(Change: {changes['MAP']:+.2f} mmHg)")
    print(f"Heart Rate:      {initial['hr']:.1f} -> {final['hr']:.1f} bpm "
          f"(Change: {changes['HR']:+.1f} bpm)")
    print(f"Cardiac Output:  {initial['co']:.3f} -> {final['co']:.3f} L/min "
          f"(Change: {changes['CO']:+.3f} L/min)")
    print(f"Blood Volume:    {initial['blood_vol']:.3f} -> {final['blood_vol']:.3f} L "
          f"(Change: {changes['Blood Volume']:+.1f} mL)")
    
    # Calculate total urine output
    total_urine = sum(r['urine'] for r in results[1:])  # Skip initial
    print(f"\nTotal Urine Output: {total_urine:.2f} mL over 120 seconds")
    print(f"Average Urine Rate: {total_urine/2:.2f} mL/min")
    
    # Physiological assessment
    print("\n" + "=" * 80)
    print("PHYSIOLOGICAL ASSESSMENT")
    print("=" * 80)
    
    assessments = []
    
    # 1. BP stability
    bp_drift = abs(changes['MAP'])
    if bp_drift < 1.0:
        assessments.append(("BP Stability", "EXCELLENT", f"MAP drift {bp_drift:.2f} mmHg in 2 min"))
    elif bp_drift < 5.0:
        assessments.append(("BP Stability", "GOOD", f"MAP drift {bp_drift:.2f} mmHg in 2 min"))
    else:
        assessments.append(("BP Stability", "SUSPICIOUS", f"MAP drift {bp_drift:.2f} mmHg - too much!"))
    
    # 2. Volume loss
    vol_loss_ml = -changes['Blood Volume']
    expected_loss = total_urine
    vol_error = abs(vol_loss_ml - expected_loss)
    
    if vol_error < 5.0:
        assessments.append(("Volume Balance", "CORRECT", 
                          f"Lost {vol_loss_ml:.1f}mL, urine {total_urine:.1f}mL"))
    else:
        assessments.append(("Volume Balance", "ERROR", 
                          f"Lost {vol_loss_ml:.1f}mL but urine was {total_urine:.1f}mL!"))
    
    # 3. HR stability
    hr_change = abs(changes['HR'])
    if hr_change < 0.1:
        assessments.append(("HR Stability", "PERFECT", f"No HR change"))
    elif hr_change < 1.0:
        assessments.append(("HR Stability", "GOOD", f"HR changed {hr_change:.1f} bpm"))
    else:
        assessments.append(("HR Stability", "SUSPICIOUS", f"HR changed {hr_change:.1f} bpm"))
    
    # 4. CO stability
    co_change = abs(changes['CO'])
    co_change_percent = (co_change / initial['co']) * 100
    
    if co_change_percent < 1.0:
        assessments.append(("CO Stability", "EXCELLENT", f"{co_change_percent:.2f}% change"))
    elif co_change_percent < 5.0:
        assessments.append(("CO Stability", "ACCEPTABLE", f"{co_change_percent:.2f}% change"))
    else:
        assessments.append(("CO Stability", "SUSPICIOUS", f"{co_change_percent:.2f}% change - too much!"))
    
    # 5. Urine output rate
    avg_urine_per_min = total_urine / 2
    if 0.5 <= avg_urine_per_min <= 1.5:
        assessments.append(("Urine Output", "NORMAL", f"{avg_urine_per_min:.2f} mL/min"))
    elif avg_urine_per_min < 0.5:
        assessments.append(("Urine Output", "OLIGURIA", f"{avg_urine_per_min:.2f} mL/min - low"))
    else:
        assessments.append(("Urine Output", "HIGH", f"{avg_urine_per_min:.2f} mL/min - elevated"))
    
    # Print assessments
    print(f"\n{'Parameter':<20s} | {'Status':<12s} | {'Details':<40s}")
    print("-" * 80)
    for param, status, detail in assessments:
        status_marker = "OK" if status in ["EXCELLENT", "GOOD", "PERFECT", "CORRECT", "NORMAL", "ACCEPTABLE"] else "!!"
        print(f"{param:<20s} | [{status_marker}] {status:<9s} | {detail:<40s}")
    
    # Overall verdict
    print("\n" + "=" * 80)
    print("OVERALL VERDICT")
    print("=" * 80)
    
    issues = [a for a in assessments if a[1] in ["SUSPICIOUS", "ERROR"]]
    
    if not issues:
        print("\n>>> PASS: All parameters behaving physiologically over 2-minute baseline")
        print(">>> System is stable with realistic urine-driven volume loss")
    else:
        print(f"\n>>> WARNING: {len(issues)} issue(s) detected:")
        for param, status, detail in issues:
            print(f"    - {param}: {detail}")
    
    print("\n" + "=" * 80)
    
    return results, assessments


if __name__ == "__main__":
    results, assessments = analyze_temporal_dynamics()
    
    print("\n\nWould you like to see detailed second-by-second data? (This will be long)")
    response = input("Enter 'yes' to see all 121 data points: ").strip().lower()
    
    if response == 'yes':
        print("\n" + "=" * 80)
        print("SECOND-BY-SECOND DATA")
        print("=" * 80)
        print(f"\n{'Time':>6s} | {'SBP':>6s} | {'DBP':>6s} | {'HR':>6s} | {'CO':>6s} | {'Vol':>7s} | {'Urine':>7s}")
        print("-" * 80)
        for r in results:
            print(f"{r['time_sec']:5d}s | {r['sbp']:6.2f} | {r['dbp']:6.2f} | "
                  f"{r['hr']:6.1f} | {r['co']:6.2f} | {r['blood_vol']:7.4f} | {r['urine']:7.5f}")
