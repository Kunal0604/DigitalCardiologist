"""
Generator Factory - The Main Simulation Engine
Integrates all modules into a unified generator function.
"""

from dataclasses import dataclass
from typing import Dict, Generator, List, Optional
from .patient import PatientState, PatientProfiler
from .physiology import calculate_map, calculate_pulse_pressure, calculate_stroke_volume, decompose_pressure
from .interventions import InterventionEngine, PhysiologicalMultipliers
from .renal import calculate_urine_output
from .variability import VariabilityEngine

@dataclass
class SimulationState:
    """Current dynamic state of the simulation."""
    time: float  # minutes
    blood_volume: float  # L
    current_hr: float  # bpm
    current_svr: float  # resistance units
    current_contractility: float  # contractility factor

@dataclass
class SimulationOutput:
    """Output at each time step."""
    time: float  # minutes
    hr: float  # bpm
    sbp: float  # mmHg
    dbp: float  # mmHg
    map: float  # mmHg
    co: float  # L/min
    urine_output: float  # mL (cumulative or per step)
    blood_volume: float  # L
    
    # Optional Waveform Data
    arterial_waveform_time: Optional[List[float]] = None
    arterial_waveform_pressure: Optional[List[float]] = None
    ecg_waveform_time: Optional[List[float]] = None
    ecg_waveform_voltage: Optional[List[float]] = None

def create_simulation_generator(
    patient: PatientState,
    dt: float = 1.0  # Time step in minutes
) -> Generator[SimulationOutput, Dict, None]:
    """
    Creates a generator that simulates cardiovascular dynamics over time.
    
    Args:
        patient: Patient profile with baseline values
        dt: Time step (minutes)
    
    Yields:
        SimulationOutput at each time step
    
    Receives (via send()):
        Dict with dynamic modifiers:
        {
            'drugs': {'norepinephrine': 0.5, ...},
            'interventions': {'fluids': 100},  # mL/min
            'get_waveforms': True  # Request waveform data
        }
    """
    
    # Initialize state
    state = SimulationState(
        time=0.0,
        blood_volume=patient.blood_volume,
        current_hr=patient.base_hr,
        current_svr=patient.base_svr,
        current_contractility=1.0
    )
    
    intervention_engine = InterventionEngine()
    variability_engine = VariabilityEngine()
    
    # Start with baseline inputs to produce first output
    inputs = {}
    
    while True:
        # 1. Apply interventions to get multipliers
        multipliers: PhysiologicalMultipliers = intervention_engine.calculate_multipliers(
            inputs.get('drugs', {}),
            inputs.get('interventions', {})
        )
        
        # 2. Update physiological parameters
        # HR
        # Apply variability
        variability = variability_engine.get_variability(dt)
        
        state.current_hr = (patient.base_hr * multipliers.hr_factor) + variability.hr_offset
        
        # SVR (affected by vasodilation/constriction)
        # Resistance scales as 1/r^4, so if radius_factor = 0.8 (constriction), R increases
        # R_new = R_base / (radius_factor^4)
        radius_factor = multipliers.vasodilation_factor
        svr_multiplier = 1.0 / (radius_factor ** 4)
        
        # Apply variability to SVR
        svr_multiplier *= variability.svr_multiplier
        
        state.current_svr = patient.base_svr * svr_multiplier
        
        # Contractility
        state.current_contractility = multipliers.contractility_factor
        
        # 3. Calculate hemodynamics
        # Stroke Volume (Frank-Starling)
        # Use a more direct approach: Base SV scaled by compliance and contractility
        # Typical SV = 60-80 mL, use patient CO to derive baseline SV
        base_sv = (patient.base_co / patient.base_hr) * 1000  # mL
        
        # Adjust SV based on:
        # - Volume (preload): More volume = more SV (up to a limit)
        volume_factor = state.blood_volume / patient.blood_volume
        volume_factor = min(volume_factor, 1.3)  # Cap at 130%
        
        # - Contractility: Direct multiplier
        # - Afterload: Higher resistance = lower SV (DAMPENED with sqrt)
        # Using sqrt to prevent over-correction: if SVR doubles, SV drops by ~29% (not 50%)
        import math
        afterload_factor = math.sqrt(patient.base_svr / state.current_svr)
        afterload_factor = max(0.5, min(afterload_factor, 1.5))  # Clamp
        
        sv = base_sv * volume_factor * state.current_contractility * afterload_factor
        
        # Cardiac Output
        co = (sv / 1000) * state.current_hr  # Convert sv to L, multiply by HR
        
        # Mean Arterial Pressure
        map_val = calculate_map(co, state.current_svr, cvp=2.0)
        
        # Pulse Pressure
        compliance_adjusted = patient.compliance
        pp = calculate_pulse_pressure(sv, compliance_adjusted)
        
        # Systolic and Diastolic BP
        sbp, dbp = decompose_pressure(map_val, pp)
        
        # 4. Renal function (Urine output)
        urine_ml = calculate_urine_output(map_val, dt)
        
        # 5. Volume regulation
        # Fluids in - Urine out
        fluid_in = multipliers.volume_change_rate * dt  # mL
        state.blood_volume += (fluid_in - urine_ml) / 1000  # Convert to L
        
        # Clamp blood volume to prevent negative
        if state.blood_volume < 1.0:
            state.blood_volume = 1.0
        
        # 6. Advance time
        state.time += dt
        
        # 7. Generate waveforms if requested
        waveform_data = {}
        if inputs.get('get_waveforms', False):
            from .waveforms import generate_arterial_waveform, generate_ecg_waveform
            
            # Generate 1 second of waveforms
            duration = 1.0
            
            # Arterial
            t_art, p_art = generate_arterial_waveform(
                sbp=sbp, dbp=dbp, hr=state.current_hr, duration=duration
            )
            
            # ECG
            t_ecg, v_ecg = generate_ecg_waveform(
                hr=state.current_hr, duration=duration
            )
            
            waveform_data = {
                'arterial_waveform_time': t_art.tolist(),
                'arterial_waveform_pressure': p_art.tolist(),
                'ecg_waveform_time': t_ecg.tolist(),
                'ecg_waveform_voltage': v_ecg.tolist()
            }
        
        # 8. Create and yield output
        output = SimulationOutput(
            time=state.time,
            hr=round(state.current_hr, 1),
            sbp=round(sbp, 1),
            dbp=round(dbp, 1),
            map=round(map_val, 1),
            co=round(co, 2),
            urine_output=round(urine_ml, 2),
            blood_volume=round(state.blood_volume, 2),
            **waveform_data
        )
        
        # Receive next inputs (or None if first call)
        inputs = yield output
        if inputs is None:
            inputs = {}
