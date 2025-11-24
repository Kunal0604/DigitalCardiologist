"""
Test Script for ECG Waveform Generation
Tests the ECG waveform with various heart rates.
"""

import numpy as np
import matplotlib.pyplot as plt
from simulation.waveforms import generate_ecg_waveform

def test_ecg_generation():
    print("=" * 80)
    print("TESTING ECG WAVEFORM GENERATION")
    print("=" * 80)
    
    # Test cases
    scenarios = [
        (60, "Normal Sinus Rhythm (60 bpm)"),
        (100, "Sinus Tachycardia (100 bpm)"),
        (45, "Sinus Bradycardia (45 bpm)"),
        (150, "Supraventricular Tachycardia (150 bpm)")
    ]
    
    fig, axes = plt.subplots(4, 1, figsize=(12, 12), sharex=True)
    fig.suptitle('ECG Waveform Validation (Lead II)', fontsize=16, fontweight='bold')
    
    for idx, (hr, label) in enumerate(scenarios):
        print(f"\nGenerating {label}...")
        
        # Generate 3 seconds of ECG
        time, voltage = generate_ecg_waveform(hr, duration=3.0)
        
        # Validate signal
        max_v = np.max(voltage)
        min_v = np.min(voltage)
        print(f"  Max Voltage: {max_v:.2f} mV (Expected ~1.0)")
        print(f"  Min Voltage: {min_v:.2f} mV (Expected ~-0.2)")
        
        # Check beat count
        expected_beats = (hr / 60.0) * 3.0
        # Rough peak counting (R-waves are > 0.5)
        r_peaks = np.sum((voltage > 0.6) & (np.roll(voltage, 1) <= 0.6))
        print(f"  Detected R-waves: {r_peaks} (Expected ~{expected_beats:.1f})")
        
        status = "PASS" if abs(r_peaks - expected_beats) <= 1 else "FAIL"
        print(f"  Status: {status}")
        
        # Plot
        axes[idx].plot(time, voltage, 'g-', linewidth=1.0)
        axes[idx].set_title(label)
        axes[idx].set_ylabel('Voltage (mV)')
        axes[idx].grid(True, alpha=0.3)
        
        # Add P-QRS-T labels for the first beat of normal rhythm
        if idx == 0:
            axes[idx].text(0.15, 0.25, 'P', color='blue', fontweight='bold')
            axes[idx].text(0.25, 1.1, 'R', color='blue', fontweight='bold')
            axes[idx].text(0.45, 0.4, 'T', color='blue', fontweight='bold')
    
    axes[-1].set_xlabel('Time (s)')
    plt.tight_layout()
    plt.savefig('c:/Users/kunal/OneDrive/Desktop/SEM 7/BTP_2/ecg_waveforms_test.png', dpi=150)
    print("\nOK - Plots saved to: ecg_waveforms_test.png")
    plt.show()

if __name__ == "__main__":
    test_ecg_generation()
