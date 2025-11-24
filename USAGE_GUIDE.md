# Usage Guide - Physiological Simulation Engine

## Quick Start

This guide shows how to use the complete simulation engine to generate realistic cardiovascular vital signs.

## Basic Usage

### 1. Create a Patient Profile

```python
from simulation.patient import PatientProfiler

# Create a standard healthy adult
patient = PatientProfiler.create_profile(
    age=35,
    gender="Male",
    height=175,  # cm
    weight=75,   # kg
    history_high_bp=False,
    history_heart_disease=False
)

print(f"Patient baseline: {patient.base_map} mmHg MAP, {patient.base_co} L/min CO")
```

### 2. Create and Run Simulation

```python
from simulation.generator import create_simulation_generator

# Create generator with 1-minute time steps
sim = create_simulation_generator(patient, dt=1.0)

# Run baseline simulation for 10 minutes
for i in range(10):
    if i == 0:
        output = next(sim)  # First call
    else:
        output = sim.send({})  # Baseline, no interventions
    
    print(f"T={output.time}min: BP={output.sbp}/{output.dbp} mmHg, "
          f"HR={output.hr} bpm, Urine={output.urine_output:.1f}mL")
```

### 3. Apply Drug Interventions

```python
# Administer norepinephrine (vasopressor)
for i in range(5):
    output = sim.send({
        'drugs': {'norepinephrine': 0.5}  # 50% of max effect
    })
    print(f"With Norepi: BP={output.sbp}/{output.dbp} mmHg")

# Stop drug and observe recovery
for i in range(5):
    output = sim.send({})  # No drugs
    print(f"Recovery: BP={output.sbp}/{output.dbp} mmHg")
```

### 4. Volume Resuscitation

```python
# IV fluid bolus
for i in range(10):
    output = sim.send({
        'interventions': {'fluids': 500}  # 500 mL/min
    })
    print(f"Volume: {output.blood_volume:.2f}L, BP={output.sbp}/{output.dbp} mmHg")
```

---

## Complete Clinical Scenarios

### Scenario 1: Septic Shock Patient

```python
# Elderly patient with sepsis (vasodilation)
patient = PatientProfiler.create_profile(
    age=70,
    gender="Female",
    height=160,
    weight=55,
    history_high_bp=True,
    history_heart_disease=False
)

sim = create_simulation_generator(patient, dt=1.0)

print("=== Septic Shock Scenario ===")

# Initial hypotension (simulated with vasodilator)
print("\n1. Presentation (vasodilated state):")
for i in range(3):
    output = sim.send({'drugs': {'nitroglycerin': 0.7}})  # Severe vasodilation
    print(f"  T={output.time}min: BP={output.sbp}/{output.dbp} mmHg, MAP={output.map} mmHg")

# Fluid resuscitation
print("\n2. Fluid resuscitation (30 min):")
for i in range(30):
    output = sim.send({
        'drugs': {'nitroglycerin': 0.7},
        'interventions': {'fluids': 200}  # 200 mL/min
    })
    if i % 10 == 0:
        print(f"  T={output.time}min: BP={output.sbp}/{output.dbp} mmHg, Vol={output.blood_volume}L")

# Add vasopressor
print("\n3. Adding norepinephrine:")
for i in range(10):
    output = sim.send({
        'drugs': {'nitroglycerin': 0.7, 'norepinephrine': 0.6}
    })
    if i % 3 == 0:
        print(f"  T={output.time}min: BP={output.sbp}/{output.dbp} mmHg")
```

### Scenario 2: Hypertensive Crisis

```python
# Middle-aged patient with severe hypertension
patient = PatientProfiler.create_profile(
    age=55,
    gender="Male",
    height=180,
    weight=95,
    history_high_bp=True,
    history_heart_disease=False
)

sim = create_simulation_generator(patient, dt=1.0)

print("=== Hypertensive Crisis ===")

# Baseline (already elevated)
output = next(sim)
print(f"\nBaseline: BP={output.sbp}/{output.dbp} mmHg")

# Treat with vasodilator
print("\nTreating with nitroglycerin:")
for i in range(15):
    output = sim.send({'drugs': {'nitroglycerin': 0.4}})
    if i % 5 == 0:
        print(f"  T={output.time}min: BP={output.sbp}/{output.dbp} mmHg")
```

### Scenario 3: Heart Failure Monitoring

```python
patient = PatientProfiler.create_profile(
    age=68,
    gender="Male",
    height=175,
    weight=80,
    history_high_bp=False,
    history_heart_disease=True  # Reduced cardiac function
)

sim = create_simulation_generator(patient, dt=1.0)

print("=== Heart Failure Patient ===")
print("\nBaseline (reduced CO):")
output = next(sim)
print(f"  CO={output.co} L/min, BP={output.sbp}/{output.dbp} mmHg")
print(f"  Urine={output.urine_output:.1f} mL/min")

# Administer inotrope (dobutamine)
print("\nAdding dobutamine (inotrope):")
for i in range(10):
    output = sim.send({'drugs': {'dobutamine': 0.7}})
    if i % 3 == 0:
        print(f"  T={output.time}min: CO={output.co} L/min, BP={output.sbp}/{output.dbp} mmHg")
```

---

## Available Drugs

### Vasopressors (Increase BP)
- **Norepinephrine**: `{'norepinephrine': 0.0-1.0}`
  - Alpha effect (vasoconstriction): Strong
  - Beta effect (inotropy): Moderate
  - Use: Septic shock, severe hypotension

### Inotropes (Increase Contractility)
- **Dobutamine**: `{'dobutamine': 0.0-1.0}`
  - Alpha effect: Slight vasodilation
  - Beta effect (inotropy): Strong
  - Use: Heart failure, low cardiac output

### Vasodilators (Decrease BP)
- **Nitroglycerin**: `{'nitroglycerin': 0.0-1.0}`
  - Alpha effect (vasodilation): Strong
  - Beta effect: None
  - Use: Hypertensive crisis, angina

---

## Output Parameters

Each simulation step yields:

```python
SimulationOutput(
    time: float,           # Minutes since start
    hr: float,             # Heart rate (bpm)
    sbp: float,            # Systolic BP (mmHg)
    dbp: float,            # Diastolic BP (mmHg)
    map: float,            # Mean arterial pressure (mmHg)
    co: float,             # Cardiac output (L/min)
    urine_output: float,   # Urine output this step (mL)
    blood_volume: float    # Total blood volume (L)
)
```

---

## Best Practices

### 1. Always Prime the Generator
```python
sim = create_simulation_generator(patient, dt=1.0)
output = next(sim)  # First call to initialize
# Then use sim.send({...}) for subsequent steps
```

### 2. Use Appropriate Drug Intensities
- Start low (0.2-0.4) for moderate effects
- Use high doses (0.6-0.8) for severe cases
- Maximum effect at 1.0

### 3. Monitor Urine Output
```python
if output.urine_output < 0.5:
    print("Warning: Oliguria - MAP may be too low")
```

### 4. Track Volume Status
```python
volume_change = output.blood_volume - patient.blood_volume
if volume_change > 2.0:
    print("Warning: Fluid overload risk")
```

---

## Advanced: Custom Drug Combinations

```python
# Combining vasopressor with inotrope
output = sim.send({
    'drugs': {
        'norepinephrine': 0.4,  # Moderate vasoconstriction
        'dobutamine': 0.5       # Moderate inotropy
    },
    'interventions': {
        'fluids': 100  # Maintenance fluids
    }
})
```

---

## Troubleshooting

### Issue: BP not changing with drugs
**Solution**: Check drug intensity (0.0-1.0 range)

### Issue: Extreme values
**Solution**: Verify patient profile inputs are reasonable

### Issue: Generator error on first call
**Solution**: Use `next(sim)` for first call, then `sim.send({})`

---

## Next Steps

1. **Export Data**: Save outputs to CSV for analysis
2. **Visualization**: Plot BP/HR trends over time
3. **Machine Learning**: Use outputs as training data
4. **Parameter Tuning**: Adjust drug library for specific populations
