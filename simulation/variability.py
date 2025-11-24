"""
Physiological Variability Module
Generates natural fluctuations in heart rate and blood pressure to mimic
autonomic nervous system activity and other biological rhythms.
"""

import numpy as np
from dataclasses import dataclass

@dataclass
class VariabilityOutput:
    hr_offset: float  # Additive offset for Heart Rate (bpm)
    svr_multiplier: float  # Multiplicative factor for SVR

class PinkNoise:
    """
    Generates 1/f noise (pink noise) using the Voss-McCartney algorithm.
    Pink noise is found in many biological systems (heart beat intervals, neural activity).
    """
    def __init__(self, num_rows=16):
        self.num_rows = num_rows
        self.rows = np.random.randn(num_rows)
        self.running_sum = np.sum(self.rows)
        
    def next(self) -> float:
        """Returns next sample of pink noise."""
        # Randomly choose a row to update
        # The probability of updating row k is 1/2^(k+1)
        # We can simulate this by counting trailing zeros of a counter
        # But for simplicity and performance in a step-by-step simulation,
        # we'll just pick a random row with weighted probability
        
        # Simplified approach for real-time step-by-step generation:
        # Update one random row
        row_idx = np.random.randint(0, self.num_rows)
        prev_val = self.rows[row_idx]
        new_val = np.random.randn()
        self.rows[row_idx] = new_val
        self.running_sum = self.running_sum - prev_val + new_val
        
        # Normalize roughly to [-1, 1] range (std dev of sum is sqrt(num_rows))
        return self.running_sum / np.sqrt(self.num_rows) / 3.0

class Oscillator:
    """Generates a sinusoidal oscillation with variable frequency and amplitude."""
    def __init__(self, frequency: float, amplitude: float, phase: float = 0.0):
        self.frequency = frequency  # Hz
        self.amplitude = amplitude
        self.phase = phase
        
    def next(self, dt: float) -> float:
        """
        Advance oscillator by dt seconds and return current value.
        dt: Time step in seconds
        """
        self.phase += 2 * np.pi * self.frequency * dt
        return self.amplitude * np.sin(self.phase)

class VariabilityEngine:
    """
    Orchestrates different sources of variability.
    """
    def __init__(self):
        # 1. Respiratory Sinus Arrhythmia (RSA)
        # High frequency (HF) component: 0.15 - 0.4 Hz (breathing rate)
        # Affects HR primarily (vagal tone)
        self.rsa_oscillator = Oscillator(frequency=0.25, amplitude=2.0)  # +/- 2 bpm
        
        # 2. Mayer Waves
        # Low frequency (LF) component: ~0.1 Hz
        # Related to baroreflex feedback loop
        # Affects both HR and SVR (sympathetic tone)
        self.mayer_oscillator = Oscillator(frequency=0.1, amplitude=1.0)
        
        # 3. 1/f Noise (Background autonomic activity)
        # Very Low Frequency (VLF)
        self.hr_noise = PinkNoise()
        self.svr_noise = PinkNoise()
        
    def get_variability(self, dt_minutes: float) -> VariabilityOutput:
        """
        Calculate variability offsets for the current time step.
        """
        dt_seconds = dt_minutes * 60.0
        
        # --- Heart Rate Variability (HRV) ---
        # RSA (Breathing)
        rsa_val = self.rsa_oscillator.next(dt_seconds)
        
        # Mayer Waves (Baroreflex)
        # 0.1 Hz oscillation
        mayer_val = self.mayer_oscillator.next(dt_seconds)
        
        # Pink Noise (Background)
        noise_val = self.hr_noise.next() * 1.5  # Scale noise
        
        # Combine HR components
        # RSA is dominant in healthy resting state
        hr_offset = rsa_val + mayer_val + noise_val
        
        # --- SVR Variability ---
        # SVR is mostly affected by sympathetic tone (Mayer waves + noise)
        # RSA has minimal effect on SVR directly
        
        # Mayer waves in BP are often phase-shifted relative to HR
        # For simplicity, we use the same oscillator but can scale it
        svr_mayer = mayer_val * 0.02  # +/- 2% change
        
        svr_noise_val = self.svr_noise.next() * 0.01  # +/- 1% noise
        
        # SVR multiplier centered at 1.0
        svr_multiplier = 1.0 + svr_mayer + svr_noise_val
        
        return VariabilityOutput(
            hr_offset=hr_offset,
            svr_multiplier=svr_multiplier
        )
