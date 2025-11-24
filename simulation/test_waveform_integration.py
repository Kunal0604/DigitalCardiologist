"""
Integration Test for Waveforms
Tests that the simulation generator correctly produces waveforms when requested.
"""

from simulation.patient import PatientProfiler
from simulation.generator import create_simulation_generator

def test_waveform_integration():
    print("=" * 80)
    print("TESTING WAVEFORM INTEGRATION")
    print("=" * 80)
    
    # Create patient
    patient = PatientProfiler.create_profile(
        age=40, gender="Male", height=175, weight=75
    )
    
    # Create generator
    sim = create_simulation_generator(patient, dt=1.0)
    
    # Step 1: Normal step (no waveforms)
    print("\nStep 1: Normal step (expecting NO waveforms)")
    output1 = next(sim)
    
    if output1.arterial_waveform_time is None:
        print("  OK - Arterial waveform is None (Correct)")
    else:
        print("  FAIL - Arterial waveform present when not requested!")
        
    if output1.ecg_waveform_time is None:
        print("  OK - ECG waveform is None (Correct)")
    else:
        print("  FAIL - ECG waveform present when not requested!")
        
    # Step 2: Request waveforms
    print("\nStep 2: Requesting waveforms")
    output2 = sim.send({'get_waveforms': True})
    
    if output2.arterial_waveform_time is not None:
        num_samples = len(output2.arterial_waveform_time)
        print(f"  OK - Arterial waveform present: {num_samples} samples")
        print(f"    Range: {min(output2.arterial_waveform_pressure):.1f} - {max(output2.arterial_waveform_pressure):.1f} mmHg")
    else:
        print("  FAIL - Arterial waveform missing!")
        
    if output2.ecg_waveform_time is not None:
        num_samples = len(output2.ecg_waveform_time)
        print(f"  OK - ECG waveform present: {num_samples} samples")
        print(f"    Range: {min(output2.ecg_waveform_voltage):.2f} - {max(output2.ecg_waveform_voltage):.2f} mV")
    else:
        print("  FAIL - ECG waveform missing!")
        
    # Step 3: Normal step again (should be off)
    print("\nStep 3: Normal step again (expecting NO waveforms)")
    output3 = sim.send({})
    
    if output3.arterial_waveform_time is None:
        print("  OK - Arterial waveform is None (Correct)")
    else:
        print("  FAIL - Arterial waveform persisted!")
        
    print("\n" + "=" * 80)
    print("INTEGRATION TEST COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    test_waveform_integration()
