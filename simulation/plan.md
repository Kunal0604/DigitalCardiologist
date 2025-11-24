# Physiological Simulation Engine Plan

## Goal
Design a modular, efficient generator-based simulation for human hemodynamics, capable of handling static patient history and dynamic inputs (like drug effects on vessel radius).

## Architecture Overview

The system is divided into independent modules that feed into a central Generator Factory.

### 1. Module: Patient Profiler (Static State)
**Responsibility**: Initialize the baseline physiological state based on static demographics and history.
**Inputs**:
- Height, Weight, Age, Gender
- History: High BP (Binary), Heart Disease (Binary)
- Primary Parameters: e.g., Diabetic (Binary)

**Outputs**:
- Body Surface Area (BSA)
- Baseline Cardiac Output (CO)
- Baseline Systemic Vascular Resistance (SVR)
- Total Blood Volume (TBV)
- Baseline Heart Rate (HR)
- Arterial Compliance

**Logic**:
- Use anthropometric formulas (e.g., Du Bois) for BSA.
- Scale CO and Blood Volume by BSA.
- Adjust Baseline SVR and Compliance based on "High BP" history (stiffer vessels).

### 2. Module: Hemodynamic Physics Engine (The Core)
**Responsibility**: Calculate instantaneous pressure and flow based on current state and physical parameters.
**Key Equations**:
- $R = 8 \eta L / (\pi r^4)$ (Resistance is inversely proportional to radius^4)
- $MAP = CO \times SVR + CVP$
- $Pulse Pressure \propto SV / Compliance$
- $SV = f(Preload, Afterload, Contractility)$ (Frank-Starling curve approximation)

### 3. Module: Drug & Intervention Interface (Dynamic Inputs)
**Responsibility**: Translate external factors into physiological multipliers.
**Inputs**:
- Drug concentrations or direct effect parameters (e.g., "Norepinephrine effect level 0-1")
- Physical modifiers: `radius_factor` (vasoconstriction/dilation)

**Outputs**:
- Multipliers for: $r$ (radius), $HR$ (chronotropy), $Contractility$ (inotropy).

### 4. Module: Renal & Excretory System
**Responsibility**: Calculate fluid loss to close the loop (Volume regulation).
**Logic**:
- Urine Output = $f(MAP - Threshold)$
- If MAP < 60 mmHg, Urine Output $\approx 0$.
- Output feeds back into Blood Volume for the next step.

### 5. The Generator Factory (Integration)
**Function**: `create_simulation_generator(patient_profile)`
**Returns**: A Python Generator object.

**Generator Workflow (Yield Loop)**:
1.  **Receive Input**: `(time_step, dynamic_modifiers)`
    *   `dynamic_modifiers` example: `{'radius_change': -0.1, 'contractility_boost': 0.2}`
2.  **Apply Modifiers**: Update current $R$, $HR$, $Contractility$.
3.  **Calculate Hemodynamics**: Solve for $BP$, $CO$, $Pressures$.
4.  **Calculate Renal**: Determine Urine Output.
5.  **Update State**: $Volume_{new} = Volume_{old} - UrineOutput \times dt$.
6.  **Yield**: `{HR, SBP, DBP, MAP, UrineOutput, ...}`

## Implementation Steps

1.  **Define Data Structures**: Create dataclasses for `PatientState` and `SimulationResult`.
2.  **Implement Profiler**: Write logic to convert H/W/History into baseline numbers.
3.  **Implement Physics**: Write the math functions for BP/Flow.
4.  **Build Generator**: Assemble the `while True:` loop yielding results.

## Directory Structure
```
simulation/
├── plan.md
├── __init__.py
├── parameters.py       # Constants and anthropometric formulas
├── physiology.py       # Physics equations (Ohm's law for fluids, etc.)
├── patient.py          # PatientProfile class and factory
└── generator.py        # The main create_simulation_generator function
```
