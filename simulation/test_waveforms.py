"""
Test Script for Arterial Waveform Generation
Tests the arterial pressure waveform with various parameters.
"""

import numpy as np
import matplotlib.pyplot as plt
from simulation.waveforms import generate_arterial_waveform, calculate_waveform_stats

def test_normal_parameters():
    """Test with normal physiological parameters."""
    print("=" * 80)
    print("TEST 1: Normal Parameters (SBP=120, DBP=80, HR=72)")
    print("=" * 80)
    
    sbp, dbp, hr = 120, 80, 72
    time, pressure = generate_arterial_waveform(sbp, dbp, hr, duration=5.0)
    
    stats = calculate_waveform_stats(time, pressure, expected_hr=hr)
    
    print(f"\nInput Parameters:")
    print(f"  SBP: {sbp} mmHg")
    print(f"  DBP: {dbp} mmHg")
    print(f"  HR:  {hr} bpm")
    
    print(f"  Peak Pressure:   {stats['peak_pressure']:.1f} mmHg (Expected: ~{sbp})")
    print(f"  Trough Pressure: {stats['trough_pressure']:.1f} mmHg (Expected: ~{dbp})")
    print(f"  Pulse Pressure:  {stats['pulse_pressure']:.1f} mmHg (Expected: {sbp-dbp})")
    print(f"  Mean Pressure:   {stats['mean_pressure']:.1f} mmHg")
    hr_str = f"{stats['heart_rate']:.1f}" if stats['heart_rate'] else "N/A"
    print(f"  Calculated HR:   {hr_str} bpm (Expected: {hr})")
    print(f"  Number of Beats: {stats['num_beats']}")
    
    # Validation
    peak_error = abs(stats['peak_pressure'] - sbp)
    trough_error = abs(stats['trough_pressure'] - dbp)
    hr_error = abs(stats['heart_rate'] - hr) if stats['heart_rate'] else 999
    
    print(f"\nValidation:")
    print(f"  Peak Error:   {peak_error:.1f} mmHg {'PASS' if peak_error < 3 else 'FAIL'}")
    print(f"  Trough Error: {trough_error:.1f} mmHg {'PASS' if trough_error < 3 else 'FAIL'}")
    print(f"  HR Error:     {hr_error:.1f} bpm {'PASS' if hr_error < 2 else 'FAIL'}")
    
    return time, pressure, stats


def test_hypertensive_parameters():
    """Test with hypertensive parameters."""
    print("\n" + "=" * 80)
    print("TEST 2: Hypertensive Parameters (SBP=180, DBP=110, HR=85)")
    print("=" * 80)
    
    sbp, dbp, hr = 180, 110, 85
    time, pressure = generate_arterial_waveform(sbp, dbp, hr, duration=5.0)
    
    stats = calculate_waveform_stats(time, pressure, expected_hr=hr)
    
    print(f"\nWaveform Statistics:")
    print(f"  Peak:  {stats['peak_pressure']:.1f} mmHg (Expected: ~{sbp})")
    print(f"  Trough: {stats['trough_pressure']:.1f} mmHg (Expected: ~{dbp})")
    print(f"  HR:    {stats['heart_rate']:.1f} bpm (Expected: {hr})")
    
    peak_error = abs(stats['peak_pressure'] - sbp)
    trough_error = abs(stats['trough_pressure'] - dbp)
    
    print(f"  Peak Error: {peak_error:.1f} mmHg {'OK' if peak_error < 3 else 'FAIL'}")
    print(f"  Trough Error: {trough_error:.1f} mmHg {'OK' if trough_error < 3 else 'FAIL'}")
    
    return time, pressure


def test_tachycardia():
    """Test with high heart rate."""
    print("\n" + "=" * 80)
    print("TEST 3: Tachycardia (SBP=120, DBP=80, HR=150)")
    print("=" * 80)
    
    sbp, dbp, hr = 120, 80, 150
    time, pressure = generate_arterial_waveform(sbp, dbp, hr, duration=5.0)
    
    stats = calculate_waveform_stats(time, pressure, expected_hr=hr)
    
    print(f"\nWaveform Statistics:")
    print(f"  Number of Beats: {stats['num_beats']} (Expected: ~12-13 in 5s)")
    print(f"  HR: {stats['heart_rate']:.1f} bpm (Expected: {hr})")
    
    return time, pressure


def test_bradycardia():
    """Test with low heart rate."""
    print("\n" + "=" * 80)
    print("TEST 4: Bradycardia (SBP=110, DBP=70, HR=45)")
    print("=" * 80)
    
    sbp, dbp, hr = 110, 70, 45
    time, pressure = generate_arterial_waveform(sbp, dbp, hr, duration=5.0)
    
    stats = calculate_waveform_stats(time, pressure, expected_hr=hr)
    
    print(f"\nWaveform Statistics:")
    print(f"  Number of Beats: {stats['num_beats']} (Expected: ~3-4 in 5s)")
    print(f"  HR: {stats['heart_rate']:.1f} bpm (Expected: {hr})")
    
    return time, pressure


def plot_waveforms():
    """Create visual validation plots."""
    print("\n" + "=" * 80)
    print("CREATING VISUAL VALIDATION PLOTS")
    print("=" * 80)
    
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle('Arterial Pressure Waveform Validation', fontsize=16, fontweight='bold')
    
    # Test 1: Normal
    t1, p1 = generate_arterial_waveform(120, 80, 72, duration=3.0)
    axes[0, 0].plot(t1, p1, 'r-', linewidth=1.5)
    axes[0, 0].axhline(120, color='gray', linestyle='--', alpha=0.5, label='SBP=120')
    axes[0, 0].axhline(80, color='gray', linestyle='--', alpha=0.5, label='DBP=80')
    axes[0, 0].set_title('Normal (120/80, HR=72)')
    axes[0, 0].set_xlabel('Time (s)')
    axes[0, 0].set_ylabel('Pressure (mmHg)')
    axes[0, 0].grid(True, alpha=0.3)
    axes[0, 0].legend()
    axes[0, 0].set_xlim(0, 3)
    
    # Test 2: Hypertensive
    t2, p2 = generate_arterial_waveform(180, 110, 85, duration=3.0)
    axes[0, 1].plot(t2, p2, 'r-', linewidth=1.5)
    axes[0, 1].axhline(180, color='gray', linestyle='--', alpha=0.5, label='SBP=180')
    axes[0, 1].axhline(110, color='gray', linestyle='--', alpha=0.5, label='DBP=110')
    axes[0, 1].set_title('Hypertensive (180/110, HR=85)')
    axes[0, 1].set_xlabel('Time (s)')
    axes[0, 1].set_ylabel('Pressure (mmHg)')
    axes[0, 1].grid(True, alpha=0.3)
    axes[0, 1].legend()
    axes[0, 1].set_xlim(0, 3)
    
    # Test 3: Tachycardia
    t3, p3 = generate_arterial_waveform(120, 80, 150, duration=3.0)
    axes[1, 0].plot(t3, p3, 'r-', linewidth=1.5)
    axes[1, 0].set_title('Tachycardia (120/80, HR=150)')
    axes[1, 0].set_xlabel('Time (s)')
    axes[1, 0].set_ylabel('Pressure (mmHg)')
    axes[1, 0].grid(True, alpha=0.3)
    axes[1, 0].set_xlim(0, 3)
    
    # Test 4: Bradycardia
    t4, p4 = generate_arterial_waveform(110, 70, 45, duration=3.0)
    axes[1, 1].plot(t4, p4, 'r-', linewidth=1.5)
    axes[1, 1].set_title('Bradycardia (110/70, HR=45)')
    axes[1, 1].set_xlabel('Time (s)')
    axes[1, 1].set_ylabel('Pressure (mmHg)')
    axes[1, 1].grid(True, alpha=0.3)
    axes[1, 1].set_xlim(0, 3)
    
    plt.tight_layout()
    plt.savefig('c:/Users/kunal/OneDrive/Desktop/SEM 7/BTP_2/arterialwaveforms_test.png', dpi=150)
    print("\nOK - Plots saved to: arterial_waveforms_test.png")
    plt.show()


if __name__ == "__main__":
    # Run all tests
    test_normal_parameters()
    test_hypertensive_parameters()
    test_tachycardia()
    test_bradycardia()
    
    # Create plots
    plot_waveforms()
    
    print("\n" + "=" * 80)
    print("ALL TESTS COMPLETE")
    print("=" * 80)
