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

---

# CALIBRATION & FIXES PLAN

## Issues Identified (from Critical Review)

### Issue #1: Pulse Pressure Too High (130-195 mmHg)
**Current Behavior**: PP = SV / Compliance → 80mL / 0.7 = 114 mmHg  
**Expected**: PP should be 30-50 mmHg for healthy adults  
**Severity**: 🔴 CRITICAL

### Issue #2: Norepinephrine Decreases SBP
**Current Behavior**: Vasopressor drops SBP from 140→133 mmHg  
**Expected**: Should increase both SBP and DBP  
**Severity**: 🔴 CRITICAL

### Issue #3: Extreme Vasodilator Hypotension
**Current Behavior**: Nitroglycerin causes DBP = 30.8 mmHg, PP = 195 mmHg  
**Expected**: Moderate DBP drop, reasonable PP  
**Severity**: 🔴 CRITICAL (consequence of #1 and #2)

---

## Remediation Plan

### Fix 1: Correct Pulse Pressure Calculation

**Location**: `simulation/physiology.py` → `calculate_pulse_pressure()`

**Current Implementation**:
```python
def calculate_pulse_pressure(stroke_volume: float, compliance: float) -> float:
    if compliance <= 0:
        return 0.0
    return stroke_volume / compliance
```

**Problem Analysis**:
- Compliance is unitless (0.7-1.0) representing relative vessel stiffness
- Stroke volume is in mL (60-80 mL)
- Direct division gives unrealistic values

**Solution Approach**:
- Add a **compliance scaling constant** to convert units properly
- Formula: `PP = SV / (Arterial_Compliance_Constant * compliance_factor)`
- Where `Arterial_Compliance_Constant ≈ 1.5-2.0` to bring PP into 30-50 mmHg range

**Implementation Steps**:
1. In `parameters.py`: Add `ARTERIAL_COMPLIANCE_ML_PER_MMHG = 1.8` constant
2. In `physiology.py`: Update formula to `PP = SV / (ARTERIAL_COMPLIANCE * compliance)`
3. Test with typical values: SV=70mL, compliance=1.0 → PP = 70/1.8 = 39 mmHg ✓

**Validation**:
- Normal case: PP should be 30-50 mmHg
- Elderly/stiff vessels (compliance=0.6): PP should be 50-70 mmHg
- Young/compliant vessels (compliance=1.2): PP should be 25-40 mmHg

---

### Fix 2: Dampen Afterload Effect on Stroke Volume

**Location**: `simulation/generator.py` → stroke volume calculation

**Current Implementation**:
```python
afterload_factor = patient.base_svr / state.current_svr
afterload_factor = max(0.5, min(afterload_factor, 1.5))
sv = base_sv * volume_factor * contractility * afterload_factor
```

**Problem Analysis**:
- When norepinephrine doubles SVR: `afterload_factor = base_svr / (2*base_svr) = 0.5`
- SV is halved, which overcorrects
- The heart has compensatory mechanisms (Starling curve, contractility increase)

**Solution Approach**:
- Use a **dampened relationship** between SVR and SV
- Options:
  1. **Square root**: `afterload_factor = sqrt(base_svr / current_svr)`
  2. **Logarithmic**: `afterload_factor = 1 - 0.3 * log(current_svr / base_svr)`
  3. **Threshold + Linear**: No effect until SVR changes by >20%, then gradual

**Recommended**: Use square root approach (physiologically reasonable)

**Implementation Steps**:
1. Replace: `afterload_factor = patient.base_svr / state.current_svr`
2. With: `afterload_factor = math.sqrt(patient.base_svr / state.current_svr)`
3. If SVR doubles → afterload_factor = 1/√2 ≈ 0.71 (SV reduced by 29% instead of 50%)

**Validation**:
- Baseline: SVR normal → SV normal
- Norepinephrine (2x SVR): SV should decrease by ~20-30% (not 50%)
- Nitroglycerin (0.5x SVR): SV should increase by ~30-40%

---

### Fix 3: Add Compensatory Heart Rate Response

**Location**: `simulation/interventions.py` → `InterventionEngine`

**Current Implementation**:
- HR changes based on beta effect of drugs
- No baroreceptor reflex compensation

**Problem Analysis**:
- When BP drops (vasodilation), body should increase HR to compensate
- When BP rises (vasoconstriction), body should decrease HR
- This is missing → exaggerates BP changes

**Solution Approach** (OPTIONAL - for v2):
- Add simple baroreceptor reflex model
- Formula: `HR_adjustment = -0.5 * (MAP - baseline_MAP)`
- If MAP rises by 20 mmHg → HR drops by 10 bpm

**Implementation Steps** (Future):
1. In `generator.py`: Calculate MAP deviation from baseline
2. Apply HR adjustment: `state.current_hr += baroreflex_adjustment`
3. Clamp HR to physiological bounds (40-180 bpm)

**Priority**: LOW (defer to v2 unless time permits)

---

### Fix 4: Add Contractility Response to Drugs

**Location**: `simulation/interventions.py` → norepinephrine profile

**Current Implementation**:
```python
"norepinephrine": {
    "alpha_effect": 0.2,   # Vasoconstriction
    "beta_effect": 0.1     # Inotropy
}
```

**Problem Analysis**:
- Beta effect of 0.1 is weak
- Norepinephrine has both alpha and beta-1 (inotropic) effects
- Increased contractility can partially offset reduced SV from afterload

**Solution Approach**:
- Increase beta_effect for norepinephrine to 0.2-0.3
- This increases contractility → partially compensates for high afterload

**Implementation Steps**:
1. Update norepinephrine profile: `"beta_effect": 0.25`
2. Test that SBP increases with norepinephrine

**Validation**:
- Norepinephrine should increase both SBP and DBP
- Net effect: MAP should rise by 10-20 mmHg

---

## Testing & Validation Plan

### Step 1: Unit Tests
**File**: Create `simulation/test_fixes.py`
1. Test pulse pressure with various SV and compliance values
2. Test afterload effect on SV (should be dampened, not linear)
3. Test norepinephrine effect on BP (should increase SBP and DBP)

### Step 2: Regression Tests
**File**: Update `simulation/test_integration.py`
1. Re-run baseline stability test → Should still be stable
2. Re-run drug response test → Should show correct direction
3. Check PP values → Should be 30-50 mmHg range

### Step 3: Clinical Scenarios
**File**: Create `simulation/test_clinical_scenarios.py`
1. **Septic Shock**: Low SVR, high CO → MAP should drop
2. **Cardiogenic Shock**: Low CO, high SVR → MAP should drop
3. **Hypertensive Crisis**: High SVR → MAP should be very high
4. **Hemorrhage**: Low volume → MAP and CO should drop

---

## Implementation Order

1. ✅ **Fix 1** (Pulse Pressure) - Highest impact, simplest fix
2. ✅ **Fix 2** (Afterload dampening) - Critical for drug responses
3. ✅ **Fix 4** (Norepinephrine contractility) - Minor tweak
4. ⏸️ **Fix 3** (Baroreceptor reflex) - Defer to v2 (optional)

---

## Success Criteria

After implementing fixes:
- [ ] Pulse pressure: 30-50 mmHg for normal patients
- [ ] Norepinephrine: Increases both SBP and DBP by 10-30 mmHg
- [ ] Nitroglycerin: Decreases MAP, with DBP > 40 mmHg
- [ ] All existing tests still pass
- [ ] Critical review test shows "No suspicious findings"

---

## Directory Structure (Updated)
```
simulation/
├── plan.md              # This file (Architecture + Fix Plan)
├── parameters.py        # Add ARTERIAL_COMPLIANCE constant
├── patient.py           # Patient Profiler
├── physiology.py        # FIX: Pulse pressure calculation
├── interventions.py     # FIX: Norepinephrine beta effect
├── renal.py             # Renal System (no changes)
├── generator.py         # FIX: Afterload dampening
├── test_patient.py      # Module 1 tests
├── test_physiology.py   # Module 2 tests (add PP tests)
├── test_interventions.py # Module 3 tests
├── test_integration.py  # Integration tests (update expectations)
├── test_fixes.py        # NEW: Tests for specific fixes
├── test_clinical_scenarios.py # NEW: Clinical validation
└── critical_review.py   # Stress testing script
```
