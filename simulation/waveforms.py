"""
Waveforms Module - Physiological Waveform Generation
Generates realistic medical monitor waveforms from simulation parameters.
"""

import numpy as np
from typing import Tuple

def generate_arterial_waveform(
    sbp: float,
    dbp: float,
    hr: float,
    duration: float = 5.0,
    sampling_rate: int = 125
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Generate synthetic arterial blood pressure waveform.
    
    This creates a realistic arterial line (A-line) trace showing pulsatile
    blood pressure with systolic peaks, diastolic troughs, and dicrotic notch.
    
    Args:
        sbp: Systolic Blood Pressure (mmHg)
        dbp: Diastolic Blood Pressure (mmHg)
        hr: Heart Rate (beats per minute)
        duration: Duration of waveform in seconds
        sampling_rate: Samples per second (Hz), default 125 Hz (medical standard)
    
    Returns:
        Tuple of (time_array, pressure_array)
        - time_array: Time points in seconds
        - pressure_array: Pressure values in mmHg
    
    Example:
        >>> t, p = generate_arterial_waveform(sbp=120, dbp=80, hr=72, duration=5)
        >>> print(f"Generated {len(p)} samples over {duration}s")
    """
    
    # Calculate cardiac cycle parameters
    beat_period = 60.0 / hr  # seconds per heartbeat
    pulse_pressure = sbp - dbp
    
    # Create time array
    num_samples = int(duration * sampling_rate)
    time = np.linspace(0, duration, num_samples)
    
    # Initialize pressure array
    pressure = np.zeros(num_samples)
    
    # Generate each cardiac cycle
    num_beats = int(duration / beat_period) + 1
    
    for beat_idx in range(num_beats):
        beat_start_time = beat_idx * beat_period
        
        # Find samples within this cardiac cycle
        beat_mask = (time >= beat_start_time) & (time < beat_start_time + beat_period)
        
        if not np.any(beat_mask):
            continue
        
        # Time within this beat (normalized 0 to 1)
        beat_time = time[beat_mask] - beat_start_time
        t_norm = beat_time / beat_period
        
        # === Arterial Waveform Components ===
        
        # 1. Systolic upstroke (0 to 0.3 of cycle)
        # Rapid pressure rise as left ventricle ejects blood
        systolic_duration = 0.3
        systolic_mask_local = t_norm <= systolic_duration
        
        if np.any(systolic_mask_local):
            t_systole = t_norm[systolic_mask_local] / systolic_duration
            # Smooth upstroke using sine function
            # Get global indices for this beat's systolic phase
            beat_indices = np.where(beat_mask)[0]
            systolic_indices = beat_indices[systolic_mask_local]
            pressure[systolic_indices] = (
                dbp + pulse_pressure * np.sin(np.pi / 2 * t_systole)
            )
        
        # 2. Dicrotic notch (at ~35% of cycle)
        # Brief drop when aortic valve closes
        notch_position = 0.35
        notch_width = 0.05
        notch_mask_local = (t_norm > systolic_duration) & (t_norm <= notch_position + notch_width)
        
        if np.any(notch_mask_local):
            t_notch = (t_norm[notch_mask_local] - systolic_duration) / notch_width
            # Small dip for realism
            notch_depth = pulse_pressure * 0.1
            beat_indices = np.where(beat_mask)[0]
            notch_indices = beat_indices[notch_mask_local]
            pressure[notch_indices] = (
                sbp - notch_depth * np.sin(np.pi * t_notch)
            )
        
        # 3. Diastolic decay (from notch to end of cycle)
        # Exponential pressure drop as blood flows to periphery
        diastolic_mask_local = t_norm > (notch_position + notch_width)
        
        if np.any(diastolic_mask_local):
            t_diastole = t_norm[diastolic_mask_local] - (notch_position + notch_width)
            remaining_cycle = 1.0 - (notch_position + notch_width)
            t_diastole_norm = t_diastole / remaining_cycle
            
            # Exponential decay from post-notch pressure to DBP
            decay_rate = 2.5  # Controls steepness
            start_pressure = sbp - pulse_pressure * 0.1  # Post-notch pressure
            beat_indices = np.where(beat_mask)[0]
            diastolic_indices = beat_indices[diastolic_mask_local]
            pressure[diastolic_indices] = (
                dbp + (start_pressure - dbp) * np.exp(-decay_rate * t_diastole_norm)
            )
    
    return time, pressure


def calculate_waveform_stats(time: np.ndarray, pressure: np.ndarray, expected_hr: float = None) -> dict:
    """
    Calculate statistics from arterial waveform for validation.
    
    Args:
        time: Time array
        pressure: Pressure array
        expected_hr: Expected heart rate (used to set minimum peak distance)
    
    Returns:
        Dictionary with peak, trough, mean, and frequency
    """
    # Calculate expected beat period if HR provided
    if expected_hr:
        expected_period = 60.0 / expected_hr  # seconds
        sampling_rate = len(time) / (time[-1] - time[0])
        min_distance = int(expected_period * sampling_rate * 0.7)  # At least 70% of beat period
    else:
        min_distance = len(pressure) // 20
    
    # Simple peak finding: local maxima with minimum distance
    peaks = []
    troughs = []
    
    for i in range(1, len(pressure) - 1):
        # Check if this is a local maximum
        if pressure[i] > pressure[i-1] and pressure[i] > pressure[i+1]:
            if pressure[i] > np.mean(pressure):  # Above average
                # Check distance from last peak
                if not peaks or (i - peaks[-1]) >= min_distance:
                    peaks.append(i)
        
        # Check if this is a local minimum
        elif pressure[i] < pressure[i-1] and pressure[i] < pressure[i+1]:
            if pressure[i] < np.mean(pressure):  # Below average
                if not troughs or (i - troughs[-1]) >= min_distance:
                    troughs.append(i)
    
    if len(peaks) > 0 and len(troughs) > 0:
        avg_peak = np.mean(pressure[peaks])
        avg_trough = np.mean(pressure[troughs])
        
        # Calculate beat frequency
        if len(peaks) > 1:
            peak_times = time[peaks]
            beat_intervals = np.diff(peak_times)
            avg_interval = np.mean(beat_intervals)
            frequency_hz = 1.0 / avg_interval
            hr_calculated = frequency_hz * 60
        else:
            hr_calculated = 0.0
    else:
        avg_peak = np.max(pressure)
        avg_trough = np.min(pressure)
        hr_calculated = 0.0
    
    return {
        'peak_pressure': avg_peak,
        'trough_pressure': avg_trough,
        'mean_pressure': np.mean(pressure),
        'pulse_pressure': avg_peak - avg_trough,
        'heart_rate': hr_calculated,
        'num_beats': len(peaks)
    }


def generate_ecg_waveform(
    hr: float,
    duration: float = 5.0,
    sampling_rate: int = 250,  # Higher sampling rate for ECG (standard is 250-500 Hz)
    noise_level: float = 0.01
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Generate synthetic ECG waveform (Lead II).
    
    Creates a realistic P-QRS-T pattern for each heartbeat.
    
    Args:
        hr: Heart Rate (beats per minute)
        duration: Duration in seconds
        sampling_rate: Samples per second (Hz)
        noise_level: Amplitude of random noise
    
    Returns:
        Tuple of (time_array, voltage_array)
        - time_array: Time points in seconds
        - voltage_array: Voltage in mV (normalized)
    """
    # Create time array
    num_samples = int(duration * sampling_rate)
    time = np.linspace(0, duration, num_samples)
    voltage = np.zeros(num_samples)
    
    # Calculate beat parameters
    beat_period = 60.0 / hr
    num_beats = int(duration / beat_period) + 1
    
    # ECG Component Parameters (relative to beat period)
    # Standard intervals for normal HR (60-100)
    # As HR increases, TP segment shortens most, QT shortens somewhat
    
    # Define component functions (Gaussian pulses)
    def gaussian(x, mu, sig, amp):
        return amp * np.exp(-np.power(x - mu, 2.) / (2 * np.power(sig, 2.)))
    
    for beat_idx in range(num_beats):
        beat_start_time = beat_idx * beat_period
        
        # Find samples within this cardiac cycle
        beat_mask = (time >= beat_start_time) & (time < beat_start_time + beat_period)
        
        if not np.any(beat_mask):
            continue
            
        # Time within this beat
        t_local = time[beat_mask] - beat_start_time
        
        # Scale timing based on HR
        # Normal QT interval is ~0.4s at 60bpm
        # We'll scale components slightly less than linear to mimic physiology
        scale = np.sqrt(60.0 / hr) if hr > 60 else 1.0
        
        # P wave (Atrial depolarization)
        # Small, rounded, ~0.1s before QRS
        p_t = 0.15 * scale
        p_w = 0.02 * scale
        p_a = 0.15
        
        # QRS Complex (Ventricular depolarization)
        # Sharp, tall spike
        q_t = 0.23 * scale
        q_w = 0.005 * scale
        q_a = -0.15
        
        r_t = 0.25 * scale
        r_w = 0.005 * scale
        r_a = 1.0  # Main spike
        
        s_t = 0.27 * scale
        s_w = 0.005 * scale
        s_a = -0.2
        
        # T wave (Ventricular repolarization)
        # Broader, rounded, after QRS
        t_t = 0.45 * scale
        t_w = 0.04 * scale
        t_a = 0.3
        
        # Generate components
        p_wave = gaussian(t_local, p_t, p_w, p_a)
        q_wave = gaussian(t_local, q_t, q_w, q_a)
        r_wave = gaussian(t_local, r_t, r_w, r_a)
        s_wave = gaussian(t_local, s_t, s_w, s_a)
        t_wave = gaussian(t_local, t_t, t_w, t_a)
        
        # Combine
        beat_voltage = p_wave + q_wave + r_wave + s_wave + t_wave
        
        # Assign to main array
        beat_indices = np.where(beat_mask)[0]
        voltage[beat_indices] += beat_voltage
    
    # Add baseline wander and noise
    # Baseline wander (respiratory)
    voltage += 0.05 * np.sin(2 * np.pi * 0.25 * time)
    
    # Random noise (muscle artifact)
    voltage += np.random.normal(0, noise_level, num_samples)
    
    return time, voltage
