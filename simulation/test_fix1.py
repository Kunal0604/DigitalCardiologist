"""
Quick test for Fix 1: Pulse Pressure
"""
from simulation import physiology

print("=== Testing Fix 1: Pulse Pressure ===\n")

# Test various SV and compliance combinations
test_cases = [
    (70, 1.0, "Normal adult"),
    (80, 1.0, "Athletic adult"),
    (60, 0.7, "Elderly (stiff vessels)"),
    (75, 1.2, "Young (compliant vessels)"),
]

print("Expected: PP should be 30-50 mmHg for normal, up to 70 for elderly\n")

for sv, compliance, description in test_cases:
    pp = physiology.calculate_pulse_pressure(sv, compliance)
    status = "OK" if 25 < pp < 80 else "SUSPICIOUS"
    print(f"{description:25s}: SV={sv}mL, Compliance={compliance} -> PP={pp:.1f} mmHg {status}")

print("\n>>> Fix 1 Status:", "PASS" if all(25 < physiology.calculate_pulse_pressure(sv, c) < 80 for sv, c, _ in test_cases) else "FAIL")
