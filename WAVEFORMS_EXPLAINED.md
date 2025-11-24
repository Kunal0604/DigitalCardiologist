# Medical Monitor Waveforms - Explanation

## What You See on Hospital Monitors

When you look at a bedside patient monitor in a hospital or ICU, you typically see these **continuous waveforms**:

---

## 1️⃣ ECG/EKG Waveform (Green Line, Usually)

**What it shows**: Electrical activity of the heart  
**Frequency**: Updates with every heartbeat (~60-100 times/minute)  
**Shape**: 
```
     ___
    /   \     <- T wave (ventricular repolarization)
   /     \___
  /          
 / <- QRS complex (ventricular contraction)
/
```

**Components**:
- **P wave**: Atrial contraction
- **QRS complex**: Ventricular contraction (the sharp spike)
- **T wave**: Ventricular relaxation

**What's displayed**: A continuous trace showing each heartbeat
**Derived number**: Heart Rate (HR) in bpm

---

## 2️⃣ Arterial Blood Pressure Waveform (Red Line, Usually)

**What it shows**: Real-time pressure in an artery (from arterial line/A-line)  
**Frequency**: Updates with every heartbeat  
**Shape**:
```
mmHg
120 |    /\    /\    /\     <- Systolic peak
    |   /  \  /  \  /  \
100 |  /    \/    \/    \   <- Dicrotic notch
    | /                  \
 80 |/____________________\_ <- Diastolic trough
    |_______________________
       Time (seconds)
```

**Components**:
- **Systolic peak**: Maximum pressure during ventricular ejection
- **Dicrotic notch**: Aortic valve closure
- **Diastolic trough**: Minimum pressure during ventricular filling

**Derived numbers**: 
- SBP (Systolic Blood Pressure)
- DBP (Diastolic Blood Pressure)  
- MAP (Mean Arterial Pressure)

---

## 3️⃣ SpO2 Plethysmograph (Pulse Ox Waveform)

**What it shows**: Blood volume changes in fingertip with each heartbeat  
**Frequency**: Updates with every heartbeat  
**Shape**: Similar to arterial waveform but smoother
```
  /\  /\  /\  /\
 /  \/  \/  \/  \
```

**Derived numbers**: 
- SpO2 (Oxygen saturation %)
- Pulse Rate

---

## 4️⃣ Respiratory Waveform

**What it shows**: Breathing pattern  
**Frequency**: 12-20 breaths/minute (much slower than heart)  
**Shape**:
```
Inspiration ->  /‾‾‾\    /‾‾‾\
               /     \  /     \
Expiration -> /       \/       \
```

**Derived number**: Respiratory Rate (RR) in breaths/minute

---

## 5️⃣ Capnography (EtCO2)

**What it shows**: CO2 levels in exhaled breath  
**Frequency**: With each breath  
**Shape**: Square wave pattern

---

## 🔄 Relationship to Our Simulation

### What Our Simulation Currently Outputs:

| Parameter | Type | Update Frequency |
|-----------|------|------------------|
| **HR** | Scalar (number) | Every time step |
| **SBP/DBP** | Scalars | Every time step |
| **MAP** | Scalar | Every time step |
| **CO** | Scalar | Every time step |
| **Urine Output** | Scalar | Every time step |

These are the **numerical values** that appear on the monitor.

### What Monitors Show as Waveforms:

The monitors show the **underlying continuous signal** that these numbers are derived from:
- **ECG waveform** → HR is calculated from the QRS complexes
- **Arterial pressure waveform** → SBP/DBP/MAP are calculated from the peaks/troughs
- **Pleth waveform** → SpO2 and pulse rate

---

## 🎯 Why Our Simulation Doesn't Generate Waveforms

Our simulation is a **hemodynamic model** that calculates:
- Average values (MAP, CO)
- Derived pressures (SBP, DBP from pulse pressure)

**We don't model**:
- Cardiac electrical activity (ECG)
- Beat-to-beat pressure waves (arterial waveform)
- Individual heartbeats within a time step

**Why?**
- ECG requires electrophysiology modeling (different domain)
- Arterial waveforms require sub-second time resolution and wave propagation physics
- Our focus is on **hemodynamic trends** for drug effects, not individual heartbeats

---

## 💡 Could We Add Waveform Generation?

**YES!** Here's how:

### Option 1: Synthetic Arterial Waveform

```python
def generate_arterial_waveform(sbp, dbp, hr, duration_sec=10, sampling_rate=125):
    """
    Generate synthetic arterial pressure waveform
    
    Args:
        sbp: Systolic BP (mmHg)
        dbp: Diastolic BP (mmHg)
        hr: Heart rate (bpm)
        duration_sec: Duration in seconds
        sampling_rate: Samples/second (125 Hz is typical)
    
    Returns:
        time_array, pressure_array
    """
    import numpy as np
    
    # Calculate beat period
    beat_period = 60.0 / hr  # seconds per beat
    
    # Time array
    t = np.linspace(0, duration_sec, int(duration_sec * sampling_rate))
    pressure = np.zeros_like(t)
    
    # Generate each heartbeat
    for beat_start in np.arange(0, duration_sec, beat_period):
        # Find samples in this beat
        beat_mask = (t >= beat_start) & (t < beat_start + beat_period)
        beat_time = t[beat_mask] - beat_start
        
        # Normalized time within beat
        t_norm = beat_time / beat_period
        
        # Systolic upstroke (0 to 0.3 of beat)
        systolic_mask = t_norm < 0.3
        pressure[beat_mask & systolic_mask] = dbp + (sbp - dbp) * np.sin(np.pi * t_norm / 0.6)
        
        # Diastolic decay (0.3 to 1.0 of beat)
        diastolic_mask = t_norm >= 0.3
        decay_time = (t_norm - 0.3) / 0.7
        pressure[beat_mask & diastolic_mask] = dbp + (sbp - dbp) * np.exp(-3 * decay_time)
    
    return t, pressure
```

### Option 2: Simple Sine Wave Approximation

```python
def simple_arterial_wave(sbp, dbp, hr, t):
    """Simple pulsatile waveform"""
    import numpy as np
    
    # Heart rate in Hz
    f = hr / 60.0
    
    # Pulse pressure
    pp = sbp - dbp
    
    # Sinusoidal approximation
    pressure = dbp + pp * (0.5 + 0.5 * np.sin(2 * np.pi * f * t))
    
    return pressure
```

---

## 📊 Example: Adding Waveform to Our Simulation

We could extend the generator to output:

```python
@dataclass
class SimulationOutput:
    time: float
    hr: float
    sbp: float
    dbp: float
    map: float
    co: float
    urine_output: float
    blood_volume: float
    
    # NEW: Waveform data (optional)
    arterial_waveform: Optional[np.ndarray] = None  # Pressure vs time
    ecg_waveform: Optional[np.ndarray] = None       # ECG trace
```

---

## 🎬 What Varies in the Waveforms?

### Between Beats (high frequency):
- **ECG**: P-QRS-T pattern repeats
- **Arterial**: Systolic peak → dicrotic notch → diastolic trough
- **Respiratory**: Slow sine wave (12-20/min)

### Over Time (low frequency - what we model):
- **Amplitude changes**: SBP/DBP increase with vasopressors
- **HR changes**: More beats per second with tachycardia
- **Baseline shifts**: MAP increases with volume expansion

**Our simulation captures the LOW FREQUENCY changes** (drugs, fluids, trends)  
**Waveforms show the HIGH FREQUENCY beat-to-beat pattern**

---

## 🏥 Summary

| Monitor Display | What It Shows | Our Simulation Output |
|----------------|---------------|----------------------|
| **ECG trace** | Electrical heartbeats | ❌ No (not modeled) |
| **Arterial waveform** | Pulsatile pressure | ❌ No (could add synthetic) |
| **SpO2 pleth** | Pulse volume | ❌ No |
| **Respiratory** | Breathing | ❌ No |
| **HR number** | Heart rate | ✅ Yes |
| **BP numbers** | SBP/DBP/MAP | ✅ Yes |
| **SpO2 number** | Oxygen sat | ❌ No |

---

## 🚀 Next Steps (If Wanted)

1. **Add arterial waveform synthesis** to visualization
2. **Generate ECG traces** from HR (cosmetic, not physiological)
3. **Create real-time plotting** with moving waveforms
4. **Build monitoring dashboard** that looks like a real patient monitor

Would you like me to implement any of these?
